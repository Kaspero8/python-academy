"""Уровень 6. Уроки лежат в beginner/, прежние задачи — в level6_bank.py."""
from beginner import projects_a, projects_b

LEVEL = {
    "id": 6,
    "title": "Реальные проекты",
    "description": "Десять программ, от калькулятора до Telegram-бота и своего сервера. Каждый проект разделён на две части и собирается маленькими шагами.",
    "lessons": [*projects_a.LESSONS, *projects_b.LESSONS],
}

# Все прежние задачи должны остаться в курсе ровно по одному разу: к их id привязан прогресс.
from level6_bank import TASKS
_used = [t["id"] for l in LEVEL["lessons"] for t in l["tasks"]]
assert len(_used) == len(set(_used)), "задача использована дважды"
assert not set(TASKS) - set(_used), set(TASKS) - set(_used)
