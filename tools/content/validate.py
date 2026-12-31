"""
Проверка курса настоящим интерпретатором: python3 validate.py
(или быстрее, только нужные уровни: python3 validate.py 2 3)
- каждый пример выполняется, вывод сравнивается с указанным;
- каждое эталонное решение проходит все тесты;
- код в заданиях «Найди ошибку»/«Дополни» не проходит тесты (ошибка действительно есть);
- ответы «Предскажи вывод» и текстовые вопросы тестов совпадают с реальным выводом;
- в коде только то, что уже объяснили (progression.py);
- структура: 5–10 заданий, 3+ вопросов, уникальные id, объяснения строк примеров.
"""
import json, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "app", "src", "main", "python"))
import pa_runner
from build import load_levels
import progression
from deep_dive import REWRITTEN

pa_runner.set_sandbox(tempfile.mkdtemp())
errors = []
ids = set()
stats = {"lessons": 0, "tasks": 0, "quiz": 0, "examples": 0}


def err(where, msg):
    errors.append(f"{where}: {msg}")


LEVELS = load_levels()
only = {int(a) for a in sys.argv[1:]}
for lv in LEVELS:
    if only and lv["id"] not in only:
        continue
    for les in lv["lessons"]:
        lid = les["id"]
        stats["lessons"] += 1
        if lid in ids: err(lid, "duplicate id")
        ids.add(lid)
        if not (5 <= len(les["tasks"]) <= 10): err(lid, f"tasks count {len(les['tasks'])}")
        if len(les["quiz"]) < 3: err(lid, "quiz < 3")
        if lv["id"] in REWRITTEN and sum(t["difficulty"] == "easy" for t in les["tasks"]) < 3: err(lid, "меньше трёх лёгких задач")
        if lv["id"] <= 5 and not any(t["kind"] == "complete" for t in les["tasks"]): err(lid, "нет задачи «Допиши код»")
        diffs = {t["difficulty"] for t in les["tasks"]}
        if not {"easy", "medium", "hard"} <= diffs: err(lid, f"difficulties {diffs}")
        for i, e in enumerate(les["examples"]):
            stats["examples"] += 1
            code_lines = [l for l in e["code"].split("\n") if l.strip()]
            if len(code_lines) != len(e["lines"]):
                err(f"{lid} example {i+1}", f"lines {len(e['lines'])} != code lines {len(code_lines)}")
            if e.get("noRun"):
                continue
            r = json.loads(pa_runner.run(e["code"], e.get("stdin", ""), 5))
            if r["error"] and not e.get("allowError"):
                err(f"{lid} example {i+1}", f"error {r['error']['type']}: {r['error']['message']}")
            elif pa_runner.normalize_output(r["stdout"]) != pa_runner.normalize_output(e["output"]):
                err(f"{lid} example {i+1}", f"output mismatch:\n--- got\n{r['stdout']}\n--- expected\n{e['output']}")
        n = les["note"]
        if n.get("code") and not n.get("noRun"):
            r = json.loads(pa_runner.run(n["code"], n.get("stdin", ""), 5))
            if r["error"] or pa_runner.normalize_output(r["stdout"]) != pa_runner.normalize_output(n["output"]):
                    err(f"{lid} note", f"note output mismatch: got {r['stdout']!r} err={r['error'] and r['error']['message']} expected {n['output']!r}")
        for t in les["tasks"]:
            stats["tasks"] += 1
            if t["id"] in ids: err(t["id"], "duplicate id")
            ids.add(t["id"])
            if not t["hints"]: err(t["id"], "no hints")
            if not t["tests"]: err(t["id"], "no tests")
            res = json.loads(pa_runner.check(t["solution"], json.dumps(t["tests"]), 5))
            if res["passed"] != res["total"]:
                bad = [x for x in res["results"] if not x["passed"]][0]
                err(t["id"], f"solution fails test {bad['index']}: {bad['reason']} got={bad['got']!r} expected={bad['expected']!r}")
            if t["kind"] in ("fix", "complete") and t["starter"]:
                res2 = json.loads(pa_runner.check(t["starter"], json.dumps(t["tests"]), 2))
                if res2["passed"] == res2["total"]:
                    err(t["id"], "starter already passes all tests")
        for qi, qq in enumerate(les["quiz"]):
            stats["quiz"] += 1
            if qq["type"] == "text" and qq.get("code") and qq.get("verify", True):
                r = json.loads(pa_runner.run(qq["code"], "", 5))
                if pa_runner.normalize_output(r["stdout"]) != pa_runner.normalize_output(qq["answer"]):
                    err(f"{lid} quiz {qi+1}", f"answer {qq['answer']!r} != real {r['stdout']!r}")

progression.check([l for l in LEVELS if l["id"] in REWRITTEN], err)

print(stats)
if errors:
    print(f"{len(errors)} ERRORS:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("OK: весь курс проверен")
