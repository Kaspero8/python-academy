"""
Проверка «в коде только пройденное».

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
    # уровень 2
    "список": "l2_01", "индекс": "l2_01", "замена элемента": "l2_01b", "append": "l2_01b", "in": "l2_01b",
    "sum": "l2_01c", "max": "l2_01c", "min": "l2_01c", "print(*a)": "l2_01d",
    "split": "l2_01e", "индекс с конца": "l2_02", "срез": "l2_02b", "срез с шагом": "l2_02c",
    "insert": "l2_03", "remove": "l2_03", "pop": "l2_03", "del": "l2_03", "sort": "l2_03b", "sorted": "l2_03b",
    "count": "l2_03c", "index": "l2_03c", "copy": "l2_03d",
    "upper": "l2_04", "lower": "l2_02c", "capitalize": "l2_04", "title": "l2_04", "strip": "l2_04",
    "replace": "l2_04b", "find": "l2_04b", "startswith": "l2_04b", "endswith": "l2_04b", "join": "l2_04c",
    "isdigit": "l2_04d", "isalpha": "l2_04d", "isupper": "l2_04d", "islower": "l2_04d", "isalnum": "l2_04d",
    "кортеж": "l2_05", "распаковка": "l2_05b", "распаковка в цикле": "l2_05b", "*rest": "l2_05b",
    "множество": "l2_06", "set": "l2_06", "add": "l2_06", "discard": "l2_06",
    "операции множеств": "l2_06b", "словарь": "l2_07", "get": "l2_07b", "keys": "l2_07c", "values": "l2_07c",
    "items": "l2_07c", "setdefault": "l2_07e", "enumerate": "l2_08", "zip": "l2_08b", "list": "l2_08b", "dict": "l2_08b",
    "списковое включение": "l2_08c", "включение с if": "l2_08d", "включение словаря": "l2_08d",
    "key": "l2_08e", "any": "l2_08f", "all": "l2_08f", "генератор в скобках": "l2_08f",
    # уровень 3
    "def": "l3_01", "параметр": "l3_02", "return": "l3_02b", "None": "l3_02b", "is": "l3_02b", "x if y else z": "l3_02d",
    "значение по умолчанию": "l3_03", "именованный аргумент": "l3_03", "*args": "l3_03b", "**kwargs": "l3_03c",
    "global": "l3_04", "функция в функции": "l3_04b", "nonlocal": "l3_04b", "lambda": "l3_05", "map": "l3_05b",
    "filter": "l3_05c", "isinstance": "l3_06b", "abs": "l3_07", "divmod": "l3_07", "reversed": "l3_07",
    "ord": "l3_07b", "chr": "l3_07b",
    # уровень 4
    "try": "l4_02", "pass": "l4_02", "несколько except": "l4_02b", "except as": "l4_02b", "exec": "l4_02b",
    "else у try": "l4_02c", "finally": "l4_02c", "raise": "l4_01b",
    "with": "l4_03", "open": "l4_03", "write": "l4_03", "read": "l4_03", "readlines": "l4_03b", "rstrip": "l4_03b",
    "writer": "l4_04", "writerow": "l4_04", "writerows": "l4_04", "reader": "l4_04", "next": "l4_04",
    "DictReader": "l4_04b", "StringIO": "l4_04b",
    "sqrt": "l4_05", "hypot": "l4_05", "ceil": "l4_05", "floor": "l4_05", "Random": "l4_05b", "choice": "l4_05b",
    "shuffle": "l4_05b", "sample": "l4_05b", "seed": "l4_05b", "date": "l4_05c", "fromisoformat": "l4_05c",
    "timedelta": "l4_05c", "strftime": "l4_05c", "weekday": "l4_05c", "Counter": "l4_05d", "most_common": "l4_05d",
    "class": "l4_06", "метод": "l4_06b", "__init__": "l4_07", "__str__": "l4_07b", "__repr__": "l4_07b",
    "__eq__": "l4_07c", "__add__": "l4_07c", "__mul__": "l4_07c", "__abs__": "l4_07c", "__len__": "l4_07c", "__lt__": "l4_07c",
    "наследование": "l4_08", "super": "l4_08b", "hasattr": "l4_09", "@property": "l4_09b", "@setter": "l4_09c",
    "ABC": "l4_10b", "@abstractmethod": "l4_10b", "iter": "l4_11", "__iter__": "l4_11b", "__next__": "l4_11b",
    "yield": "l4_12", "yield from": "l4_12b", "@": "l4_13", "@wraps": "l4_13c", "wraps": "l4_13c", "@lru_cache": "l4_13c",
    "__enter__": "l4_14", "__exit__": "l4_14", "issubclass": "l4_14", "clear": "l4_14", "update": "l4_14", "@contextmanager": "l4_14b",
    # уровень 5
    "loads": "l5_01", "dumps": "l5_01", "load": "l5_01b", "dump": "l5_01b", "urlencode": "l5_02b", "urlparse": "l5_02b",
    "parse_qsl": "l5_02b", "lstrip": "l5_02b", "urlopen": "l5_02c", "json": "l5_02c", "decode": "l5_02c", "encode": "l5_02c",
    "connect": "l5_04", "execute": "l5_04", "executemany": "l5_04", "fetchone": "l5_04", "fetchall": "l5_04", "commit": "l5_04b",
    "fnmatch": "l5_06b", "splitlines": "l5_07b", "assert": "l5_09", "main": "l5_09b", "assertEqual": "l5_09b",
    "assertTrue": "l5_09b", "assertFalse": "l5_09b", "assertRaises": "l5_09b", "defaultTestLoader": "l5_09b",
    "basicConfig": "l5_10b", "info": "l5_10b", "warning": "l5_10b", "debug": "l5_10b", "error": "l5_10b", "__import__": "l5_07", "repr": "l5_10", "reverse": "l2_03b",
    "loadTestsFromTestCase": "l5_09b", "TextTestRunner": "l5_09b", "run": "l5_09b", "countTestCases": "l5_09b",
    # уровень 6
    "?": "l6_01", "truediv": "l6_01", "findall": "l6_01b", "randbelow": "l6_02", "SystemRandom": "l6_02", "log2": "l6_02b",
    "partition": "l6_03", "isascii": "l6_04", "groups": "l6_05", "match": "l6_05", "sub": "l6_05",
    "feed": "l6_05b", "urljoin": "l6_05b", "DictWriter": "l6_05b", "writeheader": "l6_05b",
    "Path": "l6_06", "mkdir": "l6_06", "iterdir": "l6_06", "write_text": "l6_06", "exists": "l6_06", "with_name": "l6_06",
    "is_file": "l6_06", "move": "l6_06", "walk": "l6_06b", "makedirs": "l6_06b", "getsize": "l6_06b", "listdir": "l6_06b",
    "isfile": "l6_06b", "splitext": "l6_06b", "sha256": "l6_06b", "hexdigest": "l6_06b", "rglob": "l6_06b", "read_bytes": "l6_06b",
    "relative_to": "l6_06b", "as_posix": "l6_06b", "escape": "l6_07", "HTTPStatus": "l6_08", "parse_qs": "l6_08b",
    "HTTPServer": "l6_08b", "send_response": "l6_08b", "send_header": "l6_08b", "end_headers": "l6_08b", "serve_forever": "l6_08b",
    "token_hex": "l6_09b", "executescript": "l6_09b", "vars": "l6_10",
}


# «Найди ошибку»: заготовка нарочно использует непройденное (запятая вместо точки, ^ вместо **, {} вместо set()).
WRONG_ON_PURPOSE = {"l1_07_t4", "l1_09_t5", "l2_06_t4"}


def _own_names(tree):
    """Имена, которые код определяет сам: их не нужно искать в курсе."""
    names = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            names.add(n.name)
        elif isinstance(n, ast.arg):
            names.add(n.arg)
        elif isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
            names.add(n.id)
        elif isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Store):
            names.add(n.attr)
    return names


def features(code):
    """Какие конструкции есть в коде. Код с синтаксической ошибкой не разбирается."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return set()
    out = set()
    own = _own_names(tree)

    swaps = {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Tuple)}

    def in_target(node):
        return id(node) in swaps

    inner = {id(n) for f in ast.walk(tree) if isinstance(f, ast.FunctionDef) for n in ast.walk(f) if n is not f}

    methods = {id(n) for c in ast.walk(tree) if isinstance(c, ast.ClassDef) for n in c.body}

    def visit(node, in_if, in_loop):
        k = type(node).__name__
        in_def = id(node) in inner
        if k == "Assign":
            target = node.targets[0]
            if isinstance(target, ast.Tuple):
                out.add("обмен a, b" if isinstance(node.value, ast.Tuple) and len(node.value.elts) == len(target.elts) else "распаковка")
            else:
                out.add("замена элемента" if isinstance(target, ast.Subscript) else "переменная")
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
        elif k == "Constant" and node.value is None:
            out.add("None")
        elif k == "ClassDef":
            out.add("class")
            if node.bases:
                out.add("наследование")
                out.update(b.id for b in node.bases if isinstance(b, ast.Name) and b.id == "ABC")
        elif k == "Try":
            out.add("try")
            if len(node.handlers) > 1:
                out.add("несколько except")
            if any(h.name for h in node.handlers):
                out.add("except as")
            if node.orelse:
                out.add("else у try")
            if node.finalbody:
                out.add("finally")
        elif k in ("Raise", "Pass", "With", "Yield", "Assert"):
            out.add(k.lower())
        elif k == "YieldFrom":
            out.add("yield from")
        elif k in ("ExceptHandler", "withitem"):
            pass
        elif k == "FunctionDef":
            if id(node) in methods:
                out.add("метод")
                if node.name.startswith("__"):
                    out.add(node.name)
            else:
                out.add("функция в функции" if in_def else "def")
            for dec in node.decorator_list:
                dec = dec.func if isinstance(dec, ast.Call) else dec
                name = dec.id if isinstance(dec, ast.Name) else dec.attr
                known = "@" + name in INTRODUCED
                if name.strip("_"):  # ___ это пропуск в заготовке
                    out.add("@" + name if known else "@")
            a = node.args
            if a.args or a.vararg or a.kwarg:
                out.add("параметр")
            if a.defaults or a.kwonlyargs:
                out.add("значение по умолчанию")
            if a.vararg:
                out.add("*args")
            if a.kwarg:
                out.add("**kwargs")
        elif k in ("Return", "Global", "Nonlocal"):
            out.add(k.lower())
        elif k == "IfExp":
            out.add("x if y else z")
        elif k in ("arguments", "arg"):
            pass
        elif k == "Constant" and isinstance(node.value, float):
            out.add("float")
        elif k == "JoinedStr":
            out.add("f-строка")
        elif k == "Compare":
            out.add("in" if isinstance(node.ops[0], (ast.In, ast.NotIn)) else "is" if isinstance(node.ops[0], (ast.Is, ast.IsNot)) else "сравнение")
        elif k == "BoolOp" or (k == "UnaryOp" and isinstance(node.op, ast.Not)):
            out.add("and/or/not")
        elif k in ("Break", "Continue"):
            out.add(k.lower())
        elif k in ("Import", "ImportFrom"):
            out.add("import")
        elif k == "Call":
            name = node.func.id if isinstance(node.func, ast.Name) else getattr(node.func, "attr", "?")
            if name not in own and not name.endswith("Error") and name not in ("Exception", "StopIteration"):
                out.add("float()" if name == "float" else name)
            if any(kw.arg == "key" for kw in node.keywords) and name not in own:
                out.add("key")
            if any(kw.arg for kw in node.keywords) and name in own:
                out.add("именованный аргумент")
            if any(kw.arg is None for kw in node.keywords):
                out.add("**kwargs")
            if name == "print" and len(node.args) > 1:
                out.add("несколько значений в print")
            if any(kw.arg in ("sep", "end") for kw in node.keywords):
                out.add("sep/end")
        elif k == "List":
            out.add("список")
        elif k == "Dict":
            out.add("словарь")
        elif k == "Set":
            out.add("множество")
        elif k == "Delete":
            out.add("del")
        elif k == "Lambda":
            out.add("lambda")
        elif k == "Subscript":
            i = node.slice
            if isinstance(i, ast.Slice):
                out.add("срез с шагом" if i.step else "срез")
            elif isinstance(i, ast.UnaryOp):
                out.add("индекс с конца")
            else:
                out.add("индекс")
        elif k == "Slice":
            pass
        elif k == "Starred":
            out.add("*rest" if isinstance(node.ctx, ast.Store) else "print(*a)")
        elif k == "Tuple":
            if isinstance(node.ctx, ast.Load) and not in_target(node):
                out.add("кортеж")
        elif k in ("ListComp", "DictComp", "SetComp", "GeneratorExp"):
            if k == "GeneratorExp":
                out.add("генератор в скобках")
            elif k == "ListComp":
                out.add("включение с if" if node.generators[0].ifs else "списковое включение")
            else:
                out.add("включение словаря")
        elif k == "comprehension":
            pass
        elif k == "BitOr" or k == "BitAnd" or k == "BitXor":
            out.add("операции множеств")
        elif k in ("Module", "Expr", "Name", "Load", "Store", "Del", "If", "For", "While", "Constant", "Attribute", "UnaryOp",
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
            if k == "For" and isinstance(node.target, ast.Tuple):
                out.add("распаковка в цикле")
            for c in ast.iter_child_nodes(node):
                visit(c, False, True)
            return
        for c in ast.iter_child_nodes(node):
            visit(c, in_if, in_loop)

    visit(tree, False, False)
    return out


def check(levels, err):
    """levels — уровни по порядку. Проверяются уроки, для которых в INTRODUCED есть раздел."""
    order = {}
    for lv in levels:
        for les in lv["lessons"]:
            order[les["id"]] = len(order)
    missing = set(INTRODUCED.values()) - set(order)
    assert not missing, missing
    for lv in levels:
        for les in lv["lessons"]:
            for where, code in _codes(les):
                for f in sorted(features(code)):
                    at = INTRODUCED.get(f)
                    if at is None:
                        # В заготовках бывают нарочные опечатки (Print) и пропуски ___, незнакомые имена там не проверяем.
                        if not where.endswith("заготовка"):
                            err(les["id"], f"{where}: «{f}» нигде не объясняется")
                    elif order[at] > order[les["id"]]:
                        err(les["id"], f"{where}: «{f}» объясняется позже, в уроке {at}")


def _codes(les):
    out = [(f"пример {i + 1}", e["code"]) for i, e in enumerate(les["examples"])]
    out.append(("конспект", les["note"]["code"]))
    out += [(t["id"], t["solution"]) for t in les["tasks"]]
    out += [(t["id"] + ", заготовка", t["starter"]) for t in les["tasks"] if t["id"] not in WRONG_ON_PURPOSE]
    out += [(f"вопрос {i + 1}", x["code"]) for i, x in enumerate(les["quiz"]) if x["code"]]
    # Блоки кода внутри теории
    out += [(f"теория, блок {i // 2 + 1}", c) for i, c in enumerate(les["theory"].split("```")) if i % 2]
    return out
