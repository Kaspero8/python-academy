"""Уровень 4. Уроки лежат в beginner/, прежние задачи — в level4_bank.py."""
from beginner import advanced, classes, errors_files

LEVEL = {
    "id": 4,
    "title": "Продвинутый Python",
    "description": "Ошибки, которые программа обрабатывает сама, файлы, модули и классы. Дальше генераторы и декораторы, а в конце домашняя библиотека с сохранением в файл.",
    "lessons": [*errors_files.LESSONS, *classes.LESSONS, *advanced.LESSONS],
}

# Все прежние задачи должны остаться в курсе ровно по одному разу: к их id привязан прогресс.
from level4_bank import TASKS
_used = [t["id"] for l in LEVEL["lessons"] for t in l["tasks"]]
assert len(_used) == len(set(_used)), "задача использована дважды"
assert not set(TASKS) - set(_used), set(TASKS) - set(_used)
