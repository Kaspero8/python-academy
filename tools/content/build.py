"""Собирает курс из levelN.py в JSON-файлы приложения: python3 build.py"""
import importlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "..", "..", "app", "src", "main", "assets", "course")
# Увеличивайте при каждом изменении курса: приложения скачают его из репозитория.
COURSE_VERSION = 3
# Формат JSON; увеличивается только при несовместимых изменениях структуры.
COURSE_FORMAT = 1


def load_levels():
    levels = []
    for i in range(1, 7):
        path = os.path.join(HERE, f"level{i}.py")
        if os.path.exists(path):
            levels.append(importlib.import_module(f"level{i}").LEVEL)
    # Дополнения курса версии 2: задачи «Допиши код» и этапы проектов.
    import complete_tasks
    import project_stages
    complete_tasks.add_to(levels)
    project_stages.add_to(levels)
    # Версия 3: подробные разборы тем уровней 2–6 и подсказки-лестница к задачам.
    import deep_dive
    deep_dive.add_to(levels)
    return levels


def main():
    os.makedirs(OUT, exist_ok=True)
    levels = load_levels()
    index = {"version": COURSE_VERSION, "format": COURSE_FORMAT, "levels": []}
    for lv in levels:
        fname = f"level{lv['id']}.json"
        with open(os.path.join(OUT, fname), "w", encoding="utf-8") as f:
            json.dump(lv, f, ensure_ascii=False, indent=1)
        index["levels"].append({"id": lv["id"], "title": lv["title"], "file": fname, "lessons": len(lv["lessons"])})
    with open(os.path.join(OUT, "index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=1)
    print("levels:", len(levels), "lessons:", sum(len(l["lessons"]) for l in levels))


if __name__ == "__main__":
    main()
