"""
Вспомогательные функции для описания учебного курса.

Курс описывается Python-файлами levelN.py (по одному на уровень). Скрипт build.py
собирает их в JSON (app/src/main/assets/course/), а validate.py запускает каждый
пример, каждое эталонное решение и каждую задачу «предскажи вывод» настоящим
интерпретатором через pa_runner — так содержимое курса проверяется автоматически.

Формат текста теории/конспекта (упрощённый Markdown, его рисует приложение):
  ## Заголовок
  обычный абзац
  - пункт списка
  > совет
  ! предупреждение / частая ошибка
  ```
  код
  ```
  `код в строке` и **жирный** внутри абзацев.
"""
import textwrap


def d(s):
    """Убирает общий отступ и крайние пустые строки."""
    return textwrap.dedent(s).strip("\n")


def lesson(id, title, minutes, theory, examples, note, tasks, quiz, sources=None, summary="", project=False):
    return {
        "id": id,
        "title": title,
        "minutes": minutes,
        "summary": summary,
        "isProject": project,
        "theory": d(theory),
        "examples": examples,
        "note": note,
        "tasks": tasks,
        "quiz": quiz,
        "sources": sources or [],
    }


def ex(title, code, lines, output, why, stdin=""):
    """Пример кода. lines — объяснение каждой строки (по порядку, пустые строки кода пропускаются)."""
    return {"title": title, "code": d(code), "lines": lines, "output": d(output), "why": why, "stdin": stdin}


def note(title, definition, rules, syntax, code, output, remarks, stdin=""):
    return {
        "title": title,
        "definition": definition,
        "rules": rules,
        "syntax": d(syntax),
        "code": d(code),
        "output": d(output),
        "remarks": remarks,
        "stdin": stdin,
    }


def io(stdin, expected, hidden=False):
    return {"stdin": d(stdin) if stdin else "", "expected": d(expected), "assert": None, "hidden": hidden}


def asrt(code, stdin="", expected=None, hidden=False):
    return {"stdin": stdin, "expected": d(expected) if expected is not None else None, "assert": d(code), "hidden": hidden}


def task(id, difficulty, kind, title, prompt, solution, tests, hints, starter="", explanation=""):
    """
    difficulty: easy | medium | hard
    kind: write | complete | fix | practical
    """
    assert difficulty in ("easy", "medium", "hard"), id
    assert kind in ("write", "complete", "fix", "practical"), id
    return {
        "id": id, "difficulty": difficulty, "kind": kind, "title": title,
        "prompt": d(prompt), "starter": d(starter), "hints": hints,
        "solution": d(solution), "explanation": explanation, "tests": tests, "answer": None,
    }


def predict(id, difficulty, title, code, answer, hints, explanation, stdin=""):
    """Задание «Предскажи результат»: пользователь вводит ожидаемый вывод."""
    return {
        "id": id, "difficulty": difficulty, "kind": "predict", "title": title,
        "prompt": "Что выведет этот код? Впишите вывод точно (каждая строка вывода — с новой строки).",
        "starter": d(code), "hints": hints, "solution": d(code), "explanation": explanation,
        "tests": [io(stdin, answer)], "answer": d(answer),
    }


def q(question, options, correct, explanation, code=None):
    """Вопрос с вариантами ответа. correct — индекс правильного варианта (с 0)."""
    assert 0 <= correct < len(options)
    return {"type": "code" if code else "choice", "question": question, "code": d(code) if code else None,
            "options": options, "correct": correct, "answer": None, "explanation": explanation}


def qt(question, answer, explanation, code=None, verify=True):
    """Небольшое практическое задание в тесте: ответ вводится текстом."""
    return {"type": "text", "question": question, "code": d(code) if code else None,
            "options": [], "correct": -1, "answer": answer, "explanation": explanation, "verify": verify}


def src(title, url, license="Ссылка на первоисточник"):
    return {"title": title, "url": url, "license": license}


PY_DOCS_LICENSE = "Документация Python © Python Software Foundation, PSF License; примеры кода — Zero-Clause BSD"


def docs(title, path):
    return src(title, "https://docs.python.org/3/" + path, PY_DOCS_LICENSE)


# ---------------------------------------------------------------- короткая запись задач
PROMPT_TAIL = "\n\nЗамените каждый `___` на нужный код. Остальные строки менять не нужно."


def _tests(items):
    """("ввод", "вывод"), ("ввод", "вывод", True) — скрытый тест, "assert ..." — проверка кода."""
    out = []
    for t in items:
        if isinstance(t, dict):
            out.append(t)
        elif isinstance(t, str):
            out.append(asrt(t))
        else:
            out.append(io(t[0], t[1], hidden=len(t) > 2))
    return out


def write(id, difficulty, title, prompt, solution, tests, hints, starter=""):
    return task(id, difficulty, "write", title, prompt, solution, _tests(tests), hints, starter=starter)


def practical(id, title, prompt, solution, tests, hints):
    return task(id, "hard", "practical", title, prompt, solution, _tests(tests), hints)


def fill(id, difficulty, title, prompt, starter, solution, tests, hints):
    return task(id, difficulty, "complete", title, d(prompt) + PROMPT_TAIL, solution, _tests(tests), hints, starter=starter)


def fix(id, difficulty, title, prompt, starter, solution, tests, hints):
    return task(id, difficulty, "fix", title, prompt, solution, _tests(tests), hints, starter=starter)


def changed(t, **fields):
    """Прежняя задача с упрощённым решением или подсказками. id, а с ним и прогресс, остаётся."""
    assert not {"id", "tests"} & set(fields), t["id"]
    return {**t, **fields}
