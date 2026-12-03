"""
Python Academy (компьютер) — процесс-исполнитель.

Электрон запускает этот файл настоящим CPython 3.13, который поставляется вместе
с приложением, и передаёт задание первой строкой stdin (JSON). Сам код ученика
выполняет pa_runner.py — тот же модуль, что и в Android-версии.

Протокол (JSON по строке):
  запрос:  {"mode": "run"|"check"|"syntax", "code": ..., "stdin": ..., "tests": [...],
            "timeout": 5, "sandbox": "/путь/к/папке", "runner": "/путь/к/pa_runner.py"}
  ответы:  {"t": "out", "s": "..."}            — вывод программы по мере появления
           {"t": "input", "prompt": "..."}       — программа ждёт строку (ответ: {"line": "..."} или {"line": null})
           {"t": "result", "data": {...}}        — итог (как у pa_runner.run/check)

Дескрипторы 0 и 1 перенаправляются в «никуда», чтобы программа ученика
(в том числе через os.write или sys.__stdout__) не могла сломать протокол.
"""
import json
import os
import sys


def main():
    proto_in = os.fdopen(os.dup(0), "r", encoding="utf-8", newline="\n")
    proto_out = os.fdopen(os.dup(1), "w", encoding="utf-8", newline="\n")
    devnull = os.open(os.devnull, os.O_RDWR)
    os.dup2(devnull, 0)
    os.dup2(devnull, 1)
    sys.stdin = open(os.devnull, "r", encoding="utf-8")
    sys.__stdin__ = sys.stdin

    def send(obj):
        proto_out.write(json.dumps(obj, ensure_ascii=False) + "\n")
        proto_out.flush()

    req = json.loads(proto_in.readline())
    sys.path.insert(0, os.path.dirname(os.path.abspath(req.get("runner") or __file__)))
    import pa_runner  # noqa: E402

    if req.get("sandbox"):
        pa_runner.set_sandbox(req["sandbox"])

    class Bridge:
        def output(self, text):
            send({"t": "out", "s": text})

        def readLine(self, prompt):  # noqa: N802 — имя как в Android-мосте
            send({"t": "input", "prompt": prompt})
            line = proto_in.readline()
            if not line:
                return None
            return json.loads(line).get("line")

    mode = req.get("mode")
    if mode == "run":
        res = pa_runner.run(req.get("code", ""), req.get("stdin", ""),
                            float(req.get("timeout", 10)), "1",
                            Bridge() if req.get("interactive", True) else None)
    elif mode == "check":
        res = pa_runner.check(req.get("code", ""), json.dumps(req.get("tests", [])),
                              float(req.get("timeout", 3)), "1")
    elif mode == "syntax":
        res = pa_runner.syntax_check(req.get("code", ""))
    else:
        res = json.dumps({"error": "unknown mode"})
    send({"t": "result", "data": json.loads(res)})


if __name__ == "__main__":
    main()
