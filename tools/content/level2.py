"""Уровень 2. Уроки лежат в beginner/, прежние задачи — в level2_bank.py."""
from beginner import collections_tools, dicts, lists, strings_sets

LEVEL = {
    "id": 2,
    "title": "Структуры данных",
    "description": "Как хранить не одно значение, а сотню: списки, словари, множества и кортежи. Каждый приём в отдельном уроке, в конце соберёте телефонную книгу.",
    "lessons": [*lists.LESSONS, *strings_sets.LESSONS, *dicts.LESSONS, *collections_tools.LESSONS],
}

# Все прежние задачи должны остаться в курсе ровно по одному разу: к их id привязан прогресс.
from level2_bank import TASKS
_used = [t["id"] for l in LEVEL["lessons"] for t in l["tasks"]]
assert len(_used) == len(set(_used)), "задача использована дважды"
assert not set(TASKS) - set(_used), set(TASKS) - set(_used)
