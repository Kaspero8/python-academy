"""Уровень 5. Уроки лежат в beginner/, прежние задачи — в level5_bank.py."""
from beginner import tools, web_data

LEVEL = {
    "id": 5,
    "title": "Практический Python",
    "description": "То, с чем программист работает каждый день: запросы к сайтам, базы данных, Git, установка библиотек, тесты и поиск ошибок. Каждый шаг отдельно и с примерами.",
    "lessons": [*web_data.LESSONS, *tools.LESSONS],
}

# Все прежние задачи должны остаться в курсе ровно по одному разу: к их id привязан прогресс.
from level5_bank import TASKS
_used = [t["id"] for l in LEVEL["lessons"] for t in l["tasks"]]
assert len(_used) == len(set(_used)), "задача использована дважды"
assert not set(TASKS) - set(_used), set(TASKS) - set(_used)
