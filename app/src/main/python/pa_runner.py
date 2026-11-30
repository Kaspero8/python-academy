"""
Python Academy — исполнитель пользовательского кода.

Код действительно выполняется интерпретатором CPython (через Chaquopy на Android).
Модуль отвечает за:
  * перехват stdout/stderr и ограничение объёма вывода;
  * подстановку входных данных для input();
  * ограничение времени выполнения и кнопку «Стоп» (через sys.settrace);
  * ограничение файловых операций рабочей папкой-песочницей;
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
}

_state = threading.local()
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
    def __init__(self, sink):
        self.sink = sink

    def writable(self):
        return True

    def write(self, s):
        if not isinstance(s, str):
            raise TypeError("write() argument must be str")
        total = _state.out_len + len(s)
        if total > MAX_OUTPUT_CHARS:
            self.sink.append(s[: max(0, MAX_OUTPUT_CHARS - _state.out_len)])
            _state.out_len = MAX_OUTPUT_CHARS
            raise OutputLimitExceeded()
        _state.out_len = total
        self.sink.append(s)
        return len(s)

    def flush(self):
        pass


def _make_tracer(run_id, deadline):
    key = str(run_id)
    counter = [0]

    def tracer(frame, event, arg):
        counter[0] += 1
        if counter[0] & 63 == 0 or event == "call":
            if _stop_flags.get(key):
                raise StopExecution()
            if time.monotonic() > deadline:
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


def _safe_import_factory(original_import):
    def safe_import(name, globals=None, locals=None, fromlist=(), level=0):
        root = name.split(".")[0]
        if name in BLOCKED_MODULES or root in BLOCKED_MODULES:
            raise ImportError(
                "Модуль '%s' недоступен в учебной песочнице Python Academy" % name)
        return original_import(name, globals, locals, fromlist, level)

    return safe_import


def _make_builtins(stdin_lines, echo_input, out_sink):
    b = dict(builtins.__dict__)
    lines = list(stdin_lines)

    def fake_input(prompt=""):
        prompt = str(prompt)
        if echo_input and prompt:
            sys.stdout.write(prompt)
        if not lines:
            raise InputExhausted(
                "input() ждёт данные, но входные данные закончились")
        value = lines.pop(0)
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

def _execute(code, stdin_text, timeout, run_id, echo_input, extra_code=None):
    out = []
    _state.out_len = 0
    stdin_lines = stdin_text.split("\n") if stdin_text else []
    if stdin_lines and stdin_lines[-1] == "":
        stdin_lines.pop()
    g = {"__name__": "__main__", "__builtins__": _make_builtins(stdin_lines, echo_input, out)}
    old_out, old_err, old_trace = sys.stdout, sys.stderr, sys.gettrace()
    old_cwd = os.getcwd()
    writer = _LimitedWriter(out)
    err = None
    started = time.monotonic()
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
        sys.settrace(_make_tracer(run_id, started + timeout))
        try:
            exec(compiled, g)
            if extra is not None:
                exec(extra, g)
        except SystemExit as e:
            if e.code not in (None, 0):
                writer_safe = str(e.code)
                out.append(writer_safe + "\n")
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


def run(code, stdin_text="", timeout=DEFAULT_TIMEOUT, run_id="0"):
    """Запуск программы в редакторе. Возвращает JSON."""
    res = _execute(code, stdin_text or "", float(timeout), run_id, echo_input=True)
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
