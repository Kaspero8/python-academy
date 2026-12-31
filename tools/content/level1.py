"""Уровень 1. Сами уроки лежат в beginner/part1.py … part3.py, прежние задачи — в level1_bank.py."""
from beginner import part1, part2, part3

LEVEL = {
    "id": 1,
    "title": "Основы программирования",
    "description": "Для тех, кто никогда не писал код. Первые команды, переменные, условия и циклы. В конце соберёте игру «Угадай число».",
    "lessons": [*part1.LESSONS, *part2.LESSONS, *part3.LESSONS],
}

# Все прежние задачи должны остаться в курсе ровно по одному разу: к их id привязан прогресс.
from level1_bank import TASKS
_used = [t["id"] for l in LEVEL["lessons"] for t in l["tasks"]]
assert len(_used) == len(set(_used)), "задача использована дважды"
assert not set(TASKS) - set(_used), set(TASKS) - set(_used)
