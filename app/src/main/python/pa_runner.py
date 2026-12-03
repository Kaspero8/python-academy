"""
Python Academy — исполнитель пользовательского кода.

Код действительно выполняется интерпретатором CPython (через Chaquopy на Android).
Модуль отвечает за:
  * перехват stdout/stderr и ограничение объёма вывода;
  * подстановку входных данных для input() — заранее заданных или интерактивных
    (через «мост» к интерфейсу: программа ждёт, пока пользователь введёт строку);
  * потоковую передачу вывода в интерфейс во время работы программы;
  * ограничение времени выполнения и кнопку «Стоп» (через sys.settrace).
    Долгие операции внутри C-кода (например, sum(range(10**11))) settrace не прерывает:
    на Android код выполняется в отдельном процессе, который приложение завершает
    принудительно, если программа не остановилась сама;
  * ограничение изменения файлов рабочей папкой-песочницей (open, os, shutil, pathlib);
  * запрет опасных модулей (subprocess, ctypes, ...);
  * понятные объяснения ошибок на русском языке;
  * проверку решений по тестовым случаям.

Функции run() и check() возвращают JSON-строку, которую разбирает Kotlin-слой.
Модуль не зависит от Android и тестируется обычным Python 3 (см. tools/content/validate.py).
"""

import ast
import builtins
import io
import json
import os
import sys
import threading
import time
import traceback

MAX_OUTPUT_CHARS = 60_000
DEFAULT_TIMEOUT = 5.0
BLOCKED_MODULES = {
    "subprocess", "ctypes", "multiprocessing", "signal", "pty", "socketserver_unsafe",
    "_posixsubprocess", "resource", "java", "com.chaquo",
    # Низкоуровневые модули, через которые можно обойти песочницу файлов.
    "posix", "nt", "_io", "_ctypes", "_posixshmem", "mmap",
}

_stop_flags = {}
_stop_lock = threading.Lock()
_sandbox_dir = None


class StopExecution(BaseException):
    """Выполнение остановлено пользователем."""


class ExecutionTimeout(BaseException):
    """Превышено время выполнения."""


class OutputLimitExceeded(BaseException):
    """Программа вывела слишком много текста."""


class InputExhausted(EOFError):
    pass


def set_sandbox(path):
    """Задаёт папку, внутри которой программам разрешено работать с файлами."""
    global _sandbox_dir
    os.makedirs(path, exist_ok=True)
    _sandbox_dir = os.path.realpath(path)


def request_stop(run_id):
    with _stop_lock:
        _stop_flags[str(run_id)] = True


class _LimitedWriter(io.TextIOBase):
    def __init__(self, sink, bridge=None):
        self.sink = sink
        self.bridge = bridge
        self.pending = []
        self.pending_len = 0
        self.last_flush = time.monotonic()
        # Счётчик — у объекта, а не в threading.local: так print() из потоков,
        # которые создала программа, тоже попадает в вывод.
        self.out_len = 0

    def writable(self):
        return True

    def write(self, s):
        if not isinstance(s, str):
            raise TypeError("write() argument must be str")
        total = self.out_len + len(s)
        if total > MAX_OUTPUT_CHARS:
            self._add(s[: max(0, MAX_OUTPUT_CHARS - self.out_len)])
            self.out_len = MAX_OUTPUT_CHARS
            self.flush()
            raise OutputLimitExceeded()
        self.out_len = total
        self._add(s)
        return len(s)

    def _add(self, s):
        self.sink.append(s)
        if self.bridge is not None and s:
            self.pending.append(s)
            self.pending_len += len(s)
            now = time.monotonic()
            if self.pending_len >= 2048 or now - self.last_flush >= 0.1:
                self.flush()

    def flush(self):
        """Передаёт накопленный вывод в интерфейс (если программа запущена с мостом)."""
        if self.bridge is not None and self.pending:
            chunk = "".join(self.pending)
            self.pending = []
            self.pending_len = 0
            self.last_flush = time.monotonic()
            self.bridge.output(chunk)


def _make_tracer(run_id, deadline):
    """deadline — список из одного числа: его продлевает ожидание ввода от пользователя."""
    key = str(run_id)
    counter = [0]

    def tracer(frame, event, arg):
        counter[0] += 1
        if counter[0] & 63 == 0 or event == "call":
            if _stop_flags.get(key):
                raise StopExecution()
            if time.monotonic() > deadline[0]:
                raise ExecutionTimeout()
        return tracer

    return tracer


def _safe_open_factory(original_open):
    def safe_open(file, mode="r", *args, **kwargs):
        if isinstance(file, int):
            raise PermissionError("Работа с файловыми дескрипторами запрещена в песочнице")
        path = os.fspath(file)
        base = _sandbox_dir or os.getcwd()
        full = os.path.realpath(os.path.join(base, path))
        if not (full == base or full.startswith(base + os.sep)):
            raise PermissionError(
                "Доступ к файлу вне рабочей папки запрещён: %s" % path)
        if "b" not in mode and "encoding" not in kwargs and len(args) < 2:
            kwargs["encoding"] = "utf-8"
        return original_open(full, mode, *args, **kwargs)

    return safe_open


def _inside_sandbox(path):
    """True, если путь (с учётом текущей папки и ссылок) лежит внутри песочницы."""
    base = _sandbox_dir
    if not base:
        return True
    try:
        full = os.path.realpath(os.fspath(path))
    except (TypeError, ValueError):
        return False
    return full == base or full.startswith(base + os.sep)


def _deny(what, path):
    raise PermissionError(
        "%s запрещено вне рабочей папки программы: %s" % (what, path))


_WRITE_MODE_CHARS = set("wax+")

# Функции os, которые изменяют файловую систему: (имя, сколько первых аргументов — пути).
_OS_PATH_FUNCS = [
    ("remove", 1), ("unlink", 1), ("rmdir", 1), ("removedirs", 1), ("mkdir", 1),
    ("makedirs", 1), ("rename", 2), ("renames", 2), ("replace", 2), ("chmod", 1),
    ("chown", 1), ("lchown", 1), ("utime", 1), ("truncate", 1), ("link", 2),
    ("symlink", 2), ("mkfifo", 1), ("mknod", 1), ("chdir", 1), ("listdir", 1),
    ("scandir", 1),
]
# Запуск других программ и управление процессами недоступны полностью.
_OS_FORBIDDEN = [
    "system", "popen", "fork", "forkpty", "kill", "killpg", "execl", "execle", "execlp",
    "execlpe", "execv", "execve", "execvp", "execvpe", "spawnl", "spawnle", "spawnlp",
    "spawnlpe", "spawnv", "spawnve", "spawnvp", "spawnvpe", "posix_spawn", "posix_spawnp",
    "_exit", "abort", "setuid", "setgid", "chroot", "fchdir", "fchmod", "fchown",
]


class _FsGuard:
    """
    На время выполнения программы подменяет функции os/io/builtins так, что изменять
    файлы можно только внутри песочницы. Чтение стандартной библиотеки не ограничено.
    """

    def __init__(self):
        self.saved = []

    def _patch(self, obj, name, value):
        if hasattr(obj, name):
            self.saved.append((obj, name, getattr(obj, name)))
            setattr(obj, name, value)

    def __enter__(self):
        if not _sandbox_dir:
            return self
        for name, npaths in _OS_PATH_FUNCS:
            orig = getattr(os, name, None)
            if orig is None:
                continue
            self._patch(os, name, self._wrap_paths(name, orig, npaths))
        for name in _OS_FORBIDDEN:
            if hasattr(os, name):
                self._patch(os, name, self._forbidden(name))
        orig_os_open = os.open

        def guarded_os_open(path, flags, *args, **kwargs):
            writing = flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND)
            if writing and not _inside_sandbox(path):
                _deny("os.open", path)
            return orig_os_open(path, flags, *args, **kwargs)

        self._patch(os, "open", guarded_os_open)
        orig_open = builtins.open

        def guarded_open(file, mode="r", *args, **kwargs):
            if isinstance(file, int):
                raise PermissionError("Работа с файловыми дескрипторами запрещена в песочнице")
            if _WRITE_MODE_CHARS & set(str(mode)) and not _inside_sandbox(file):
                _deny("open", file)
            return orig_open(file, mode, *args, **kwargs)

        # Стандартная библиотека (shutil, pathlib, json.dump и т.д.) вызывает именно их.
        self._patch(builtins, "open", guarded_open)
        self._patch(io, "open", guarded_open)
        orig_fileio = io.FileIO

        class GuardedFileIO(orig_fileio):
            def __init__(self, file, mode="r", *args, **kwargs):
                if isinstance(file, int):
                    raise PermissionError("Работа с файловыми дескрипторами запрещена в песочнице")
                if _WRITE_MODE_CHARS & set(str(mode)) and not _inside_sandbox(file):
                    _deny("FileIO", file)
                super().__init__(file, mode, *args, **kwargs)

        self._patch(io, "FileIO", GuardedFileIO)
        import shutil
        orig_rmtree = shutil.rmtree

        def guarded_rmtree(path, *args, **kwargs):
            if not _inside_sandbox(path):
                _deny("shutil.rmtree", path)
            return orig_rmtree(path, *args, **kwargs)

        self._patch(shutil, "rmtree", guarded_rmtree)
        return self

    @staticmethod
    def _wrap_paths(name, orig, npaths):
        def wrapper(*args, **kwargs):
            paths = list(args[:npaths])
            for key in ("path", "src", "dst", "name", "target"):
                if key in kwargs:
                    paths.append(kwargs[key])
            if name in ("listdir", "scandir") and not args and "path" not in kwargs:
                paths.append(".")
            for p in paths:
                if isinstance(p, int):
                    if name in ("listdir", "scandir"):
                        continue  # так работает shutil.rmtree внутри песочницы
                    raise PermissionError("Работа с файловыми дескрипторами запрещена в песочнице")
                if not _inside_sandbox(p):
                    _deny("os." + name, p)
            return orig(*args, **kwargs)

        wrapper.__name__ = name
        return wrapper

    @staticmethod
    def _forbidden(name):
        def wrapper(*args, **kwargs):
            raise PermissionError("os.%s недоступна в учебной песочнице Python Academy" % name)

        wrapper.__name__ = name
        return wrapper

    def __exit__(self, *exc):
        for obj, name, value in reversed(self.saved):
            setattr(obj, name, value)
        self.saved = []
        return False


def _safe_import_factory(original_import):
    def safe_import(name, globals=None, locals=None, fromlist=(), level=0):
        root = name.split(".")[0]
        if name in BLOCKED_MODULES or root in BLOCKED_MODULES:
            raise ImportError(
                "Модуль '%s' недоступен в учебной песочнице Python Academy" % name)
        return original_import(name, globals, locals, fromlist, level)

    return safe_import


def _make_builtins(stdin_lines, echo_input, out_sink, bridge=None, writer=None, deadline=None):
    b = dict(builtins.__dict__)
    lines = list(stdin_lines)

    def fake_input(prompt=""):
        prompt = str(prompt)
        if echo_input and prompt:
            sys.stdout.write(prompt)
        if lines:
            value = lines.pop(0)
        elif bridge is not None:
            # Интерактивный режим: показываем вывод и ждём строку от пользователя.
            if writer is not None:
                writer.flush()
            started = time.monotonic()
            value = bridge.readLine(prompt)
            if deadline is not None:
                deadline[0] += time.monotonic() - started  # ожидание ввода не считается
            if value is None:
                raise StopExecution()
            value = str(value)
        else:
            raise InputExhausted(
                "input() ждёт данные, но входные данные закончились")
        if echo_input:
            sys.stdout.write(value + "\n")
        return value

    def fake_exit(code=None):
        raise SystemExit(code)

    b["input"] = fake_input
    b["exit"] = fake_exit
    b["quit"] = fake_exit
    b["open"] = _safe_open_factory(builtins.open)
    b["__import__"] = _safe_import_factory(builtins.__import__)
    return b


# ---------------------------------------------------------------------------
# Объяснения ошибок
# ---------------------------------------------------------------------------

ERROR_HELP = {
    "SyntaxError": "Синтаксическая ошибка: Python не смог прочитать код. Проверьте двоеточия после if/for/def, парность скобок и кавычек.",
    "IndentationError": "Ошибка отступов. В Python отступы (обычно 4 пробела) показывают, какие строки входят в блок if/for/def. Выровняйте строки блока одинаково.",
    "TabError": "Смешаны табуляции и пробелы в отступах. Используйте только пробелы (4 на уровень).",
    "NameError": "Используется имя (переменная или функция), которое ещё не создано. Проверьте написание имени и то, что переменной присвоено значение ДО её использования.",
    "TypeError": "Операция применяется к значению неподходящего типа. Например, нельзя сложить строку и число: '5' + 3. Преобразуйте типы через int(), str(), float().",
    "ValueError": "Значение имеет правильный тип, но недопустимое содержимое. Например, int('abc') — строку 'abc' нельзя превратить в число.",
    "ZeroDivisionError": "Деление на ноль. Перед делением проверьте, что делитель не равен 0.",
    "IndexError": "Обращение к несуществующему индексу. Индексы начинаются с 0, последний индекс равен len(список) - 1.",
    "KeyError": "В словаре нет такого ключа. Проверьте ключ или используйте dict.get(ключ, значение_по_умолчанию).",
    "AttributeError": "У объекта нет такого атрибута или метода. Проверьте тип объекта и написание имени метода.",
    "ImportError": "Не удалось импортировать модуль или имя из модуля.",
    "ModuleNotFoundError": "Модуль не найден. Проверьте название. В приложении доступна стандартная библиотека Python.",
    "FileNotFoundError": "Файл не найден. Проверьте имя файла. Файлы создаются в рабочей папке песочницы.",
    "PermissionError": "Нет доступа. В песочнице можно работать только с файлами в рабочей папке.",
    "RecursionError": "Слишком глубокая рекурсия. Скорее всего, у рекурсивной функции нет базового случая или он никогда не достигается.",
    "AssertionError": "Проверка assert не прошла: условие оказалось ложным.",
    "UnboundLocalError": "Локальная переменная используется до присваивания. Если вы меняете глобальную переменную внутри функции, нужен global — но лучше передать значение параметром.",
    "StopIteration": "Итератор закончился: next() вызван, когда элементов больше нет.",
    "OverflowError": "Число слишком большое для этой операции.",
    "MemoryError": "Программе не хватило памяти. Уменьшите объём данных.",
    "EOFError": "input() ждёт данные, но входные данные закончились. В редакторе заполните поле «Ввод программы»: каждая строка — ответ на один input().",
    "InputExhausted": "input() ждёт данные, но входные данные закончились. В редакторе заполните поле «Ввод программы»: каждая строка — ответ на один input().",
    "UnicodeDecodeError": "Не удалось прочитать текст в этой кодировке. Попробуйте encoding='utf-8'.",
    "JSONDecodeError": "Строка не является корректным JSON. Проверьте кавычки (в JSON только двойные) и запятые.",
    "ExecutionTimeout": "Программа выполнялась слишком долго и была остановлена. Частая причина — бесконечный цикл while, условие которого никогда не становится ложным.",
    "StopExecution": "Выполнение остановлено кнопкой «Стоп».",
    "OutputLimitExceeded": "Программа вывела слишком много текста, вывод обрезан. Возможно, print() стоит внутри бесконечного цикла.",
}


def _specific_hint(exc_type, message):
    m = message or ""
    if exc_type == "NameError" and "is not defined" in m:
        name = m.split("'")[1] if "'" in m else ""
        if name in ("Print", "PRINT"):
            return "Python различает регистр: пишите print с маленькой буквы."
        if name in ("true", "false", "none"):
            return "В Python логические значения пишутся с большой буквы: True, False, None."
        return "Имя '%s' не найдено. Возможно, опечатка или переменная создаётся ниже по коду." % name
    if exc_type == "TypeError":
        if "can only concatenate str" in m or "unsupported operand type(s) for +: 'int' and 'str'" in m:
            return "Нельзя складывать строку и число. Используйте str(число) или f-строку: f'Итого: {x}'."
        if "not callable" in m:
            return "Вы пытаетесь «вызвать» значение, которое не является функцией. Возможно, переменная перекрыла имя функции (например, list = [1, 2])."
        if "missing" in m and "required positional argument" in m:
            return "Функции передано меньше аргументов, чем она ожидает."
        if "takes" in m and "given" in m:
            return "Функции передано больше или меньше аргументов, чем указано в её определении."
        if "'NoneType'" in m:
            return "Где-то получилось значение None. Частая причина — функция без return или метод списка вроде sort(), который ничего не возвращает."
    if exc_type == "ValueError" and "invalid literal for int()" in m:
        return "int() получил строку, которая не является целым числом. Проверьте, что вводите цифры без пробелов и точек."
    if exc_type == "SyntaxError":
        if "expected ':'" in m:
            return "Пропущено двоеточие ':' в конце строки с if, elif, else, for, while, def или class."
        if "unterminated string" in m or "EOL" in m:
            return "Строка не закрыта кавычкой."
        if "was never closed" in m:
            return "Скобка открыта, но не закрыта."
        if "invalid syntax" in m:
            return "Проверьте строку на опечатки: пропущенные скобки, кавычки, лишние символы."
        if "'(' was never closed" in m or "unmatched" in m:
            return "Непарные скобки."
    if exc_type == "IndentationError":
        if "expected an indented block" in m:
            return "После строки с двоеточием должен идти блок с отступом (4 пробела)."
        if "unexpected indent" in m:
            return "Лишний отступ: строка сдвинута вправо без причины."
    if exc_type == "AttributeError" and "'NoneType'" in m:
        return "Значение равно None. Возможно, вы сохранили результат метода, который изменяет объект на месте и возвращает None."
    return ""


def explain_error(exc_type, message):
    base = ERROR_HELP.get(exc_type, "Во время выполнения произошла ошибка %s." % exc_type)
    extra = _specific_hint(exc_type, message)
    return (base + (" " + extra if extra else "")).strip()


def _format_error(exc, code_lines):
    exc_type = type(exc).__name__
    message = str(exc)
    line = None
    if isinstance(exc, SyntaxError):
        line = exc.lineno
        message = exc.msg
    else:
        tb = traceback.extract_tb(exc.__traceback__)
        for fr in reversed(tb):
            if fr.filename == "<main.py>":
                line = fr.lineno
                break
    if isinstance(exc, ExecutionTimeout):
        message = "Превышено время выполнения"
    elif isinstance(exc, StopExecution):
        message = "Остановлено пользователем"
    elif isinstance(exc, OutputLimitExceeded):
        message = "Превышен объём вывода"
    elif isinstance(exc, InputExhausted):
        exc_type = "EOFError"
    if isinstance(exc, SyntaxError):
        tb_text = "".join(traceback.format_exception_only(type(exc), exc))
    else:
        frames = [f for f in traceback.extract_tb(exc.__traceback__) if f.filename == "<main.py>"]
        tb_lines = ["Traceback (most recent call last):\n"]
        for f in frames:
            tb_lines.append('  File "main.py", line %d, in %s\n' % (f.lineno, f.name))
            if f.lineno and 0 < f.lineno <= len(code_lines):
                tb_lines.append("    " + code_lines[f.lineno - 1].strip() + "\n")
        tb_lines.append("%s: %s\n" % (exc_type, message))
        tb_text = "".join(tb_lines)
    return {
        "type": exc_type,
        "message": message,
        "line": line,
        "traceback": tb_text.replace("<main.py>", "main.py"),
        "explanation": explain_error(exc_type, message),
    }


# ---------------------------------------------------------------------------
# Выполнение
# ---------------------------------------------------------------------------

def _execute(code, stdin_text, timeout, run_id, echo_input, extra_code=None, bridge=None):
    out = []
    stdin_lines = stdin_text.split("\n") if stdin_text else []
    if stdin_lines and stdin_lines[-1] == "":
        stdin_lines.pop()
    started = time.monotonic()
    deadline = [started + timeout]
    writer = _LimitedWriter(out, bridge)
    g = {"__name__": "__main__",
         "__builtins__": _make_builtins(stdin_lines, echo_input, out, bridge, writer, deadline)}
    old_out, old_err, old_trace = sys.stdout, sys.stderr, sys.gettrace()
    old_cwd = os.getcwd()
    guard = _FsGuard()
    err = None
    code_lines = code.split("\n")
    try:
        compiled = compile(code, "<main.py>", "exec")
        extra = compile(extra_code, "<check>", "exec") if extra_code else None
    except SyntaxError as e:
        return {"stdout": "", "error": _format_error(e, code_lines), "durationMs": 0}
    try:
        if _sandbox_dir:
            os.chdir(_sandbox_dir)
        sys.stdout = writer
        sys.stderr = writer
        sys.settrace(_make_tracer(run_id, deadline))
        try:
            with guard:
                exec(compiled, g)
                if extra is not None:
                    exec(extra, g)
        except SystemExit as e:
            if e.code not in (None, 0):
                writer.write(str(e.code) + "\n")
        finally:
            sys.settrace(old_trace)
    except BaseException as e:  # noqa: B902 — пользовательский код может бросить что угодно
        if isinstance(e, KeyboardInterrupt):
            e = StopExecution()
        err = _format_error(e, code_lines)
        if isinstance(e, AssertionError) and extra is not None:
            tb = traceback.extract_tb(e.__traceback__)
            if tb and tb[-1].filename == "<check>":
                err["fromCheck"] = True
    finally:
        try:
            writer.flush()
        except BaseException:  # noqa: B902 — мост мог закрыться вместе с интерфейсом
            pass
        sys.stdout, sys.stderr = old_out, old_err
        try:
            os.chdir(old_cwd)
        except OSError:
            pass
        with _stop_lock:
            _stop_flags.pop(str(run_id), None)
    return {
        "stdout": "".join(out),
        "error": err,
        "durationMs": int((time.monotonic() - started) * 1000),
    }


def run(code, stdin_text="", timeout=DEFAULT_TIMEOUT, run_id="0", bridge=None):
    """
    Запуск программы в редакторе. Возвращает JSON.
    bridge — необязательный объект с методами output(text) и readLine(prompt) -> str | None:
    через него вывод передаётся по мере появления, а input() спрашивает пользователя.
    """
    res = _execute(code, stdin_text or "", float(timeout), run_id, echo_input=True, bridge=bridge)
    return json.dumps(res, ensure_ascii=False)


def normalize_output(text):
    lines = [ln.rstrip() for ln in (text or "").replace("\r\n", "\n").split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


def check(code, tests_json, timeout=3.0, run_id="0"):
    """
    Проверяет решение на тестах.
    tests_json — список объектов {"stdin": str, "expected": str|null, "assert": str|null, "hidden": bool}
    """
    tests = json.loads(tests_json) if isinstance(tests_json, str) else tests_json
    results = []
    passed = 0
    for i, t in enumerate(tests):
        res = _execute(code, t.get("stdin") or "", float(timeout), run_id,
                       echo_input=False, extra_code=t.get("assert"))
        got = normalize_output(res["stdout"])
        expected = t.get("expected")
        allow_error = bool(t.get("allowError"))
        ok = res["error"] is None or allow_error
        reason = ""
        if not ok:
            e = res["error"]
            if e.get("fromCheck"):
                reason = "Проверка не пройдена: " + (e["message"] or "результат не совпал с ожидаемым")
            else:
                reason = "Ошибка %s: %s" % (e["type"], e["message"])
        elif expected is not None and got != normalize_output(expected):
            ok = False
            reason = "Вывод не совпадает с ожидаемым"
        if ok:
            passed += 1
        results.append({
            "index": i + 1,
            "passed": ok,
            "stdin": t.get("stdin") or "",
            "expected": expected,
            "got": got,
            "reason": reason,
            "hidden": bool(t.get("hidden")),
            "error": res["error"],
        })
        if res["error"] is not None and res["error"].get("type") == "StopExecution":
            break
    return json.dumps({"passed": passed, "total": len(tests), "results": results}, ensure_ascii=False)


def syntax_check(code):
    """Быстрая проверка синтаксиса без выполнения (для подсветки ошибок в редакторе)."""
    try:
        ast.parse(code, "<main.py>")
        return json.dumps(None)
    except SyntaxError as e:
        return json.dumps(_format_error(e, code.split("\n")), ensure_ascii=False)
