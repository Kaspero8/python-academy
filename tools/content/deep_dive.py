"""
Подробные разборы тем (добавлены в версии курса 3).

После первого уровня темы и задачи становятся заметно сложнее, а короткой
теории не хватало, чтобы решить задачу самостоятельно. Поэтому к каждому
уроку уровней 2–6 добавляются:

- теория «по шагам»: как Python выполняет код, с таблицами состояния
  переменных; разбор похожей задачи «от условия к коду»; шаблоны решений;
  частые ошибки с неправильным и правильным кодом;
- ещё один пример с построчным объяснением (validate.py его запускает);
- подсказки-лестница к задачам: сначала план решения словами (написан
  вручную в deep/levelN.py), затем прежние подсказки, а последней —
  каркас решения или точное место ошибки (строятся автоматически из
  эталонного решения, поэтому всегда с ним согласованы).

Содержимое уроков лежит в deep/level2.py … deep/level6.py: в каждом словарь
LESSONS = {id_урока: dict(theory=..., example=ex(...), plans={id_задачи: ...})}.
"""
import difflib
import importlib
import re

from course_lib import d

LEVEL_MODULES = [f"deep.level{i}" for i in range(2, 7)]

# Строки, которые в каркасе остаются как есть.
_KEEP = re.compile(r"^(def |class |import |from |global |nonlocal |@|else:|try:|finally:|break$|continue$|pass$|return$)")
# Заголовки блоков: ключевое слово остаётся, условие прячется.
_HEADERS = [
    (re.compile(r"^for (.+?) in .+:$"), lambda m: f"for {m.group(1)} in ...:"),
    (re.compile(r"^(if|elif|while) .+:$"), lambda m: f"{m.group(1)} ...:"),
    (re.compile(r"^except\b.*:$"), lambda m: m.group(0)),
    (re.compile(r"^with .+ as (.+):$"), lambda m: f"with ... as {m.group(1)}:"),
    (re.compile(r"^with .+:$"), lambda m: "with ...:"),
]
_ASSIGN = re.compile(r"^([A-Za-z_][\w\.\[\]\"', ]*?)\s*(=|\+=|-=|\*=|/=|//=|%=|\*\*=)\s*(?!=)(.+)$")
_STRINGS = re.compile(r"\"(?:\\\\.|[^\"\\\\])*\"|'(?:\\\\.|[^'\\\\])*'")
_CALL = re.compile(r"^([A-Za-z_][\w\.]*)\(")


def _skeleton_line(code):
    if _KEEP.match(code):
        return code
    for rx, fn in _HEADERS:
        m = rx.match(code)
        if m:
            return fn(m)
    if code.startswith("return "):
        return "return ..."
    if code.startswith("raise "):
        return code.split("(")[0] + "(...)" if "(" in code else code
    m = _ASSIGN.match(code)
    if m:
        return f"{m.group(1)} {m.group(2)} ..."
    m = _CALL.match(code)
    if m:
        return code if code == m.group(0) + ")" else f"{m.group(1)}(...)"
    return "..."


def skeleton(solution):
    """Каркас решения: структура блоков и имена переменных без выражений."""
    if '"""' in solution or "'''" in solution:
        return None
    out = []
    lines = []
    depth = 0
    for line in solution.split("\n"):
        # Многострочное выражение (словарь, вызов на нескольких строках) склеиваем в одно.
        if depth > 0 and lines:
            lines[-1] += " " + line.strip()
        else:
            lines.append(line)
        bare = _STRINGS.sub("", line).split("#")[0]
        depth += sum(bare.count(c) for c in "([{") - sum(bare.count(c) for c in ")]}")
        depth = max(depth, 0)
    for line in lines:
        if not line.strip() or line.strip().startswith("#"):
            if out and out[-1] != "":
                out.append("")
            continue
        indent = line[: len(line) - len(line.lstrip())]
        code = line.strip()
        if code.endswith(":") is False and re.match(r"^(if|for|while|elif|else|def|class|with|try|except)\b", code) and ":" in code:
            # Однострочный блок вроде «if x: break» — показываем только заголовок.
            head = code.split(":")[0] + ":"
            out.append(indent + _skeleton_line(head))
            out.append(indent + "    ...")
            continue
        out.append(indent + _skeleton_line(code))
    while out and out[-1] == "":
        out.pop()
    # Каркас без единого пропуска или слишком короткий ничего не даёт.
    text = "\n".join(out)
    if "..." not in text or len([l for l in out if l.strip()]) < 3:
        return None
    return text


def fix_hint(starter, solution):
    """Указывает на строки, где спряталась ошибка (сравнение заготовки с решением)."""
    a = starter.split("\n")
    b = solution.split("\n")
    changed = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b).get_opcodes():
        if tag == "equal":
            continue
        if i1 < i2:
            changed.extend(range(i1 + 1, i2 + 1))
        else:
            changed.append(("after", i1))
    if not changed or len(changed) > 3:
        return None
    parts = []
    for c in changed:
        if isinstance(c, tuple):
            parts.append(f"после строки {c[1]} не хватает кода" if c[1] else "в самом начале не хватает кода")
        elif a[c - 1].strip():
            parts.append(f"строка {c}: `{a[c - 1].strip()}`")
    if not parts:
        return None
    return "Где искать: " + "; ".join(parts) + ". Остальные строки верные."


def _code_hint(t):
    if t["kind"] == "fix" and t["starter"]:
        return fix_hint(t["starter"], t["solution"])
    if t["kind"] in ("write", "practical"):
        sk = skeleton(t["solution"])
        if sk:
            return "Каркас решения — замените `...` своим кодом:\n```\n" + sk + "\n```"
    return None


def load_lessons():
    lessons = {}
    for name in LEVEL_MODULES:
        try:
            mod = importlib.import_module(name)
        except ModuleNotFoundError:
            continue
        for lid, data in mod.LESSONS.items():
            assert lid not in lessons, lid
            lessons[lid] = data
    return lessons


def _extend_note(les, extra):
    """Шпаргалка к конспекту (версия курса 4): дополняем только существующие поля,
    поэтому новое видно и в старых версиях приложения."""
    n = les["note"]
    n["rules"] = list(n["rules"]) + list(extra.get("rules", []))
    if extra.get("syntax"):
        n["syntax"] = (n["syntax"].rstrip() + "\n\n" + d(extra["syntax"])).strip("\n")
    n["remarks"] = list(n["remarks"]) + list(extra.get("remarks", []))


REWRITTEN = {1, 2, 3, 4, 5}


def add_to(levels):
    """Дополняет уроки уровней 2–6 (вызывается из build.load_levels после остальных дополнений)."""
    deep = load_lessons()
    from deep.notes import NOTES
    known = {les["id"] for lv in levels for les in lv["lessons"]}
    assert not set(NOTES) - known, set(NOTES) - known
    for lv in levels:
        if lv["id"] in REWRITTEN:
            # У переписанных уровней своя теория (beginner/), добавляем только последнюю подсказку.
            for t in (t for les in lv["lessons"] for t in les["tasks"]):
                extra = _code_hint(t)
                if extra:
                    t["hints"] = [*t["hints"], extra]
            continue
        for les in lv["lessons"]:
            data = deep.get(les["id"])
            if les["id"] in NOTES:
                _extend_note(les, NOTES[les["id"]])
            plans = {}
            if data:
                les["theory"] = les["theory"] + "\n\n" + d(data["theory"])
                if data.get("example"):
                    les["examples"].append(data["example"])
                les["minutes"] += data.get("extra_minutes", 10)
                plans = data.get("plans", {})
                unknown = set(plans) - {t["id"] for t in les["tasks"]}
                assert not unknown, (les["id"], unknown)
            for t in les["tasks"]:
                hints = list(t["hints"])
                if t["id"] in plans:
                    hints.insert(0, d(plans[t["id"]]))
                extra = _code_hint(t)
                if extra:
                    hints.append(extra)
                t["hints"] = hints
