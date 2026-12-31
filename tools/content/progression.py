"""
Проверка «в коде только пройденное» для уровня 1.

Для каждой конструкции и функции указан урок, где её объясняют. Если пример,
решение, заготовка или вопрос теста использует её раньше, validate.py сообщит об ошибке.
"""
import ast

INTRODUCED = {
    # конструкции
    "переменная": "l1_06", "+=": "l1_06b", "обмен a, b": "l1_06b", "float": "l1_07", "/": "l1_07",
    "bool": "l1_07b", "строка * число": "l1_07b", "f-строка": "l1_08b", "**": "l1_09",
    "//": "l1_09b", "%": "l1_09b", "сравнение": "l1_10", "if": "l1_12", "elif": "l1_12b",
    "and/or/not": "l1_11", "вложенный if": "l1_12c", "for": "l1_13", "while": "l1_14", "break": "l1_15",
    "continue": "l1_15b", "else у цикла": "l1_15b", "вложенный цикл": "l1_15c", "import": "l1_16",
    "sep/end": "l1_04b", "несколько значений в print": "l1_04", "склейка строк": "l1_05",
    # функции
    "print": "l1_01", "input": "l1_05", "int": "l1_05b", "type": "l1_07b", "len": "l1_07b",
    "float()": "l1_08", "str": "l1_08", "round": "l1_08", "range": "l1_13", "randint": "l1_16",
}


def features(code):
    """Какие конструкции есть в коде. Код с синтаксической ошибкой не разбирается."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return set()
    out = set()

    def visit(node, in_if, in_loop):
        k = type(node).__name__
        if k == "Assign":
            out.add("обмен a, b" if isinstance(node.targets[0], ast.Tuple) else "переменная")
        elif k == "AugAssign":
            out.add("+=")
        elif k == "BinOp":
            op = {"Div": "/", "Pow": "**", "FloorDiv": "//", "Mod": "%"}.get(type(node.op).__name__)
            if op:
                out.add(op)
            if isinstance(node.op, ast.Add) and any(isinstance(x, ast.Constant) and isinstance(x.value, str) for x in (node.left, node.right)):
                out.add("склейка строк")
            if isinstance(node.op, ast.Mult) and isinstance(node.left, ast.Constant) and isinstance(node.left.value, str):
                out.add("строка * число")
        elif k == "Constant" and isinstance(node.value, bool):
            out.add("bool")
        elif k == "Constant" and isinstance(node.value, float):
            out.add("float")
        elif k == "JoinedStr":
            out.add("f-строка")
        elif k == "Compare":
            out.add("сравнение")
        elif k == "BoolOp" or (k == "UnaryOp" and isinstance(node.op, ast.Not)):
            out.add("and/or/not")
        elif k in ("Break", "Continue"):
            out.add(k.lower())
        elif k in ("Import", "ImportFrom"):
            out.add("import")
        elif k == "Call":
            name = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", "?")
            out.add("float()" if name == "float" else name)
            if name == "print" and len(node.args) > 1:
                out.add("несколько значений в print")
            if any(kw.arg in ("sep", "end") for kw in node.keywords):
                out.add("sep/end")
        elif k in ("Module", "Expr", "Name", "Load", "Store", "If", "For", "While", "Tuple", "Constant", "Attribute", "UnaryOp",
                   "USub", "keyword", "FormattedValue", "alias") or isinstance(node, (ast.operator, ast.cmpop, ast.boolop, ast.unaryop)):
            pass
        else:
            out.add(k)  # списки, срезы, функции и прочее в уровне 1 не объясняются
        if k == "If":
            out.add("вложенный if" if in_if else "if")
            for c in [node.test, *node.body]:
                visit(c, True, in_loop)
            if len(node.orelse) == 1 and isinstance(node.orelse[0], ast.If):
                # ast не отличает elif от «else: if», поэтому смотрим на отступ
                same = node.orelse[0].col_offset == node.col_offset
                out.add("elif" if same else "вложенный if")
                visit(node.orelse[0], not same, in_loop)
            else:
                for c in node.orelse:
                    visit(c, True, in_loop)
            return
        if k in ("For", "While"):
            out.add("вложенный цикл" if in_loop else k.lower())
            if node.orelse:
                out.add("else у цикла")
            for c in ast.iter_child_nodes(node):
                visit(c, False, True)
            return
        for c in ast.iter_child_nodes(node):
            visit(c, in_if, in_loop)

    visit(tree, False, False)
    return out


def check(level, err, allow=()):
    order = {l["id"]: i for i, l in enumerate(level["lessons"])}
    assert set(INTRODUCED.values()) <= set(order)
    for les in level["lessons"]:
        codes = [(f"пример {i + 1}", e["code"]) for i, e in enumerate(les["examples"])]
        codes.append(("конспект", les["note"]["code"]))
        codes += [(t["id"], t["solution"]) for t in les["tasks"]]
        # В заготовках бывают нарочные опечатки (Print) и пропуски ___, поэтому незнакомые имена там не проверяем.
        codes += [(t["id"] + ", заготовка", t["starter"]) for t in les["tasks"]]
        codes += [(f"вопрос {i + 1}", x["code"]) for i, x in enumerate(les["quiz"]) if x["code"]]
        # Блоки кода внутри теории
        parts = les["theory"].split("```")
        codes += [(f"теория, блок {i // 2 + 1}", c) for i, c in enumerate(parts) if i % 2]
        for where, code in codes:
            for f in features(code):
                at = INTRODUCED.get(f)
                if at is None and where.endswith("заготовка"):
                    continue
                if at is None:
                    err(les["id"], f"{where}: «{f}» не объясняется в уровне 1")
                elif order[at] > order[les["id"]]:
                    err(les["id"], f"{where}: «{f}» объясняется позже, в уроке {at}")
