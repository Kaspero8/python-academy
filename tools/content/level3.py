"""Уровень 3. Уроки лежат в beginner/, прежние задачи — в level3_bank.py."""
from beginner import functions, functions_tools

LEVEL = {
    "id": 3,
    "title": "Функции",
    "description": "Как дать имя куску кода и вызывать его, когда нужно. Параметры, return, lambda, рекурсия, а в конце программа для учёта расходов.",
    "lessons": [*functions.LESSONS, *functions_tools.LESSONS],
}

# Все прежние задачи должны остаться в курсе ровно по одному разу: к их id привязан прогресс.
from level3_bank import TASKS
_used = [t["id"] for l in LEVEL["lessons"] for t in l["tasks"]]
assert len(_used) == len(set(_used)), "задача использована дважды"
assert not set(TASKS) - set(_used), set(TASKS) - set(_used)
