"""
Задачи и вопросы уровня 6 из прежних версий курса.

Проекты разделены на две части (beginner/projects_a.py, projects_b.py), уроки берут задачи отсюда по id.
Менять id нельзя: к ним привязан прогресс учеников.
"""

_TASKS = [{'id': 'l6_01_t1',
  'difficulty': 'easy',
  'kind': 'write',
  'title': 'Разбор выражения',
  'prompt': 'Напишите `parse(line)`, возвращающую кортеж (a, op, b), где a и b — float. Числа и оператор разделены пробелами. Если частей не три или '
            'числа некорректны — ValueError с сообщением `Формат: число оператор число`.',
  'starter': '',
  'hints': ['split() без аргументов игнорирует лишние пробелы.', 'float() внутри try.'],
  'solution': 'def parse(line):\n'
              '    parts = line.split()\n'
              '    if len(parts) != 3:\n'
              '        raise ValueError("Формат: число оператор число")\n'
              '    a, op, b = parts\n'
              '    try:\n'
              '        return float(a), op, float(b)\n'
              '    except ValueError:\n'
              '        raise ValueError("Формат: число оператор число")',
  'explanation': '',
  'tests': [{'stdin': '', 'expected': None, 'assert': "assert parse('2 + 3') == (2.0, '+', 3.0)", 'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert parse(' 1.5  *  -2 ') == (1.5, '*', -2.0)", 'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "for bad in ('2 +', 'a + 1', '1 + 2 + 3'):\n"
                       '    try:\n'
                       '        parse(bad)\n'
                       '        assert False, bad\n'
                       '    except ValueError as e:\n'
                       "        assert str(e) == 'Формат: число оператор число'",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_01_t2',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Вычисление',
  'prompt': 'Напишите `calculate(a, op, b)` для операторов `+ - * / // % **` через словарь. Неизвестный оператор — ValueError `Неизвестная операция: '
            'op`; деление (/, //, %) на 0 — ValueError `Деление на ноль`.',
  'starter': '',
  'hints': ['Словарь оператор → функция из модуля operator.', 'Проверьте делитель до вызова.'],
  'solution': 'import operator\n'
              '\n'
              'OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv,\n'
              '       "//": operator.floordiv, "%": operator.mod, "**": operator.pow}\n'
              '\n'
              'def calculate(a, op, b):\n'
              '    if op not in OPS:\n'
              '        raise ValueError(f"Неизвестная операция: {op}")\n'
              '    if op in ("/", "//", "%") and b == 0:\n'
              '        raise ValueError("Деление на ноль")\n'
              '    return OPS[op](a, b)',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "assert calculate(2, '+', 3) == 5 and calculate(7, '//', 2) == 3 and calculate(2, '**', 10) == 1024 and calculate(7, '%', 3) "
                       '== 1',
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "try:\n    calculate(1, '/', 0); assert False\nexcept ValueError as e:\n    assert str(e) == 'Деление на ноль'",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "try:\n    calculate(1, '^', 2); assert False\nexcept ValueError as e:\n    assert str(e) == 'Неизвестная операция: ^'",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_01_t3',
  'difficulty': 'easy',
  'kind': 'write',
  'title': 'Красивое число',
  'prompt': 'Напишите `format_number(x)`: целые значения выводятся без `.0` (`6.0` → `6`), дробные — округляются до 6 знаков и без лишних нулей '
            '(`0.1 + 0.2` → `0.3`, `2.5` → `2.5`). Возвращайте строку.',
  'starter': '',
  'hints': ['round(x, 6) уберёт хвосты вроде 0.30000000000000004.', 'x == int(x) — целое ли значение.'],
  'solution': 'def format_number(x):\n'
              '    x = round(x, 6)\n'
              '    if x == int(x):\n'
              '        return str(int(x))\n'
              '    return f"{x:.6f}".rstrip(\'0\').rstrip(\'.\')',
  'explanation': '',
  'tests': [{'stdin': '', 'expected': None, 'assert': "assert format_number(6.0) == '6'", 'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert format_number(0.1 + 0.2) == '0.3'", 'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert format_number(2.5) == '2.5'", 'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert format_number(-4.0) == '-4'", 'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert format_number(1/3) == '0.333333'", 'hidden': True}],
  'answer': None},
 {'id': 'l6_01_t4',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Программа целиком',
  'prompt': 'Соберите калькулятор: читайте строки до `выход`. Для каждой выводите результат (через format_number) или `Ошибка: СООБЩЕНИЕ`. После '
            '`выход` выведите `Пока!`. Пустые строки пропускайте.\n'
            'Функции parse, calculate, format_number напишите заново (или скопируйте из прошлых задач).',
  'starter': '',
  'hints': ['План:\n'
            '- Перенесите parse, calculate, format_number из прошлых задач.\n'
            '- Главный цикл из теории: strip, «выход» → «Пока!» и break, пустая строка → continue.\n'
            '- В try печатайте `format_number(calculate(*parse(line)))`, в `except ValueError as e` — «Ошибка:» и e.',
            'Цикл while True, внутри try/except ValueError.',
            'calculate(*parse(line)) — распаковка кортежа в аргументы.'],
  'solution': 'import operator\n'
              '\n'
              'OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv,\n'
              '       "//": operator.floordiv, "%": operator.mod, "**": operator.pow}\n'
              '\n'
              'def parse(line):\n'
              '    parts = line.split()\n'
              '    if len(parts) != 3:\n'
              '        raise ValueError("Формат: число оператор число")\n'
              '    a, op, b = parts\n'
              '    try:\n'
              '        return float(a), op, float(b)\n'
              '    except ValueError:\n'
              '        raise ValueError("Формат: число оператор число")\n'
              '\n'
              'def calculate(a, op, b):\n'
              '    if op not in OPS:\n'
              '        raise ValueError(f"Неизвестная операция: {op}")\n'
              '    if op in ("/", "//", "%") and b == 0:\n'
              '        raise ValueError("Деление на ноль")\n'
              '    return OPS[op](a, b)\n'
              '\n'
              'def format_number(x):\n'
              '    x = round(x, 6)\n'
              '    if x == int(x):\n'
              '        return str(int(x))\n'
              '    return f"{x:.6f}".rstrip("0").rstrip(".")\n'
              '\n'
              'def main():\n'
              '    while True:\n'
              '        line = input().strip()\n'
              '        if line == "выход":\n'
              '            print("Пока!")\n'
              '            break\n'
              '        if not line:\n'
              '            continue\n'
              '        try:\n'
              '            print(format_number(calculate(*parse(line))))\n'
              '        except ValueError as e:\n'
              '            print("Ошибка:", e)\n'
              '\n'
              'main()',
  'explanation': '',
  'tests': [{'stdin': '2 + 2\n10 / 4\n\n1 / 0\n2 ^ 3\nабв\nвыход',
             'expected': '4\n2.5\nОшибка: Деление на ноль\nОшибка: Неизвестная операция: ^\nОшибка: Формат: число оператор число\nПока!',
             'assert': None,
             'hidden': False},
            {'stdin': '2 ** 0.5\nвыход', 'expected': '1.414214\nПока!', 'assert': None, 'hidden': True}],
  'answer': None},
 {'id': 'l6_01_t5',
  'difficulty': 'medium',
  'kind': 'practical',
  'title': 'История вычислений',
  'prompt': 'Добавьте класс `History` с методами `add(expr, result)`, `last(n)` — последние n записей строками `expr = result` от новых к старым, и '
            '`clear()`.',
  'starter': '',
  'hints': ['Храните строки в списке.', 'Последние n в обратном порядке: [::-1][:n].'],
  'solution': 'class History:\n'
              '    def __init__(self):\n'
              '        self.items = []\n'
              '    def add(self, expr, result):\n'
              '        self.items.append(f"{expr} = {result}")\n'
              '    def last(self, n):\n'
              '        return self.items[::-1][:n]\n'
              '    def clear(self):\n'
              '        self.items = []',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 'h = History()\n'
                       "h.add('2 + 2', '4'); h.add('3 * 3', '9'); h.add('1 - 5', '-4')\n"
                       "assert h.last(2) == ['1 - 5 = -4', '3 * 3 = 9']\n"
                       'h.clear()\n'
                       'assert h.last(5) == []',
             'hidden': False}],
  'answer': None},
 {'id': 'l6_01_t6',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Разбор на токены',
  'prompt': 'Чтобы считать выражения со скобками, строку сначала делят на «токены». Напишите `tokenize(expr)` — список токенов: числа (как строки, '
            'могут быть дробными через точку), операторы `+ - * /` и скобки. Пробелы игнорируются.\n'
            '\n'
            "Пример: `tokenize('2 * (3.5+4)')` → `['2', '*', '(', '3.5', '+', '4', ')']`.",
  'starter': '',
  'hints': ['Удобно использовать re.findall с шаблоном «число или один из символов».',
            'Шаблон числа: \\d+(?:\\.\\d+)? — цифры и необязательная дробная часть.'],
  'solution': 'import re\n\ndef tokenize(expr):\n    return re.findall(r"\\d+(?:\\.\\d+)?|[-+*/()]", expr.replace(" ", ""))',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "assert tokenize('2 * (3.5+4)') == ['2', '*', '(', '3.5', '+', '4', ')']\nassert tokenize('10/5') == ['10', '/', '5']",
             'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert tokenize('  (1)  ') == ['(', '1', ')']\nassert tokenize('') == []", 'hidden': True}],
  'answer': None},
 {'id': 'l6_01_t7',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Скобки и приоритет',
  'prompt': 'Напишите `evaluate(expr)` — значение выражения с `+ - * /` и скобками с правильным приоритетом (сначала скобки, потом умножение и '
            'деление, потом сложение и вычитание). Результат — float. Не используйте eval(): это небезопасно.\n'
            '\n'
            'Подсказка по устройству: функция `expr` складывает «слагаемые», `term` перемножает «множители», `factor` — это число или выражение в '
            'скобках.',
  'starter': '',
  'hints': ['План (рекурсивный спуск из теории):\n'
            '- Токены (прошлая задача), счётчик pos и две помощницы: peek() — текущий токен или None, take() — взять и сдвинуть pos (nonlocal).\n'
            '- factor: взять токен; "(" → v = expr(), забрать ")"; иначе float(токен).\n'
            '- term: v = factor(); пока peek() в ("*", "/") — взять знак и умножить/разделить на factor().\n'
            '- expr: то же для "+" и "-" с term(). Ответ — expr().',
            'Разбейте задачу на три функции: expr, term, factor — каждая вызывает следующую.',
            "factor: если токен '(' — посчитать expr() и пропустить ')'; иначе вернуть float(токен).",
            'Вычитание выполняйте слева направо в цикле while, тогда 8 - 2 - 1 = 5.'],
  'solution': 'import re\n'
              '\n'
              'def tokenize(s):\n'
              '    return re.findall(r"\\d+(?:\\.\\d+)?|[-+*/()]", s.replace(" ", ""))\n'
              '\n'
              'def evaluate(s):\n'
              '    tokens = tokenize(s)\n'
              '    pos = 0\n'
              '\n'
              '    def peek():\n'
              '        return tokens[pos] if pos < len(tokens) else None\n'
              '\n'
              '    def take():\n'
              '        nonlocal pos\n'
              '        pos += 1\n'
              '        return tokens[pos - 1]\n'
              '\n'
              '    def factor():\n'
              '        t = take()\n'
              '        if t == "(":\n'
              '            v = expr()\n'
              '            take()\n'
              '            return v\n'
              '        return float(t)\n'
              '\n'
              '    def term():\n'
              '        v = factor()\n'
              '        while peek() in ("*", "/"):\n'
              '            if take() == "*":\n'
              '                v *= factor()\n'
              '            else:\n'
              '                v /= factor()\n'
              '        return v\n'
              '\n'
              '    def expr():\n'
              '        v = term()\n'
              '        while peek() in ("+", "-"):\n'
              '            if take() == "+":\n'
              '                v += term()\n'
              '            else:\n'
              '                v -= term()\n'
              '        return v\n'
              '\n'
              '    return expr()',
  'explanation': 'Это «рекурсивный спуск»: приоритет операций задаётся тем, какая функция какую вызывает.',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "assert evaluate('2 + 3 * 4') == 14.0\nassert evaluate('(2 + 3) * 4') == 20.0\nassert evaluate('10 / 4') == 2.5",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "assert evaluate('2 * (3 + (4 - 1)) / 3') == 4.0\nassert evaluate('7') == 7.0\nassert evaluate('8 - 2 - 1') == 5.0",
             'hidden': True}],
  'answer': None},
 {'id': 'l6_01_t8',
  'difficulty': 'medium',
  'kind': 'complete',
  'title': 'Память калькулятора',
  'prompt': 'Допишите класс `Memory` — кнопки памяти калькулятора: `m_plus(x)` прибавляет к памяти, `m_minus(x)` вычитает, `recall()` возвращает '
            'значение, `clear()` обнуляет.\n'
            '\n'
            'Замените каждый `___` на нужный код.',
  'starter': 'class Memory:\n'
             '    def __init__(self):\n'
             '        self.value = 0.0\n'
             '\n'
             '    def m_plus(self, x):\n'
             '        ___\n'
             '\n'
             '    def m_minus(self, x):\n'
             '        self.value -= x\n'
             '\n'
             '    def recall(self):\n'
             '        ___\n'
             '\n'
             '    def clear(self):\n'
             '        self.value = ___\n'
             '\n'
             'm = Memory()\n'
             'm.m_plus(10)\n'
             'm.m_minus(2.5)\n'
             'print(m.recall())\n'
             'm.clear()\n'
             'print(m.recall())',
  'hints': ['В m_plus значение увеличивается: self.value += x.', 'recall просто возвращает self.value.'],
  'solution': 'class Memory:\n'
              '    def __init__(self):\n'
              '        self.value = 0.0\n'
              '\n'
              '    def m_plus(self, x):\n'
              '        self.value += x\n'
              '\n'
              '    def m_minus(self, x):\n'
              '        self.value -= x\n'
              '\n'
              '    def recall(self):\n'
              '        return self.value\n'
              '\n'
              '    def clear(self):\n'
              '        self.value = 0.0\n'
              '\n'
              'm = Memory()\n'
              'm.m_plus(10)\n'
              'm.m_minus(2.5)\n'
              'print(m.recall())\n'
              'm.clear()\n'
              'print(m.recall())',
  'explanation': '',
  'tests': [{'stdin': '', 'expected': '7.5\n0.0', 'assert': None, 'hidden': False},
            {'stdin': '', 'expected': None, 'assert': 'm2 = Memory()\nm2.m_plus(3)\nm2.m_plus(4)\nassert m2.recall() == 7', 'hidden': True}],
  'answer': None},
 {'id': 'l6_02_t1',
  'difficulty': 'easy',
  'kind': 'write',
  'title': 'Алфавит',
  'prompt': 'Напишите `build_alphabet(digits=True, symbols=False, upper=True)`: строчные латинские буквы всегда, плюс '
            'заглавные/цифры/`string.punctuation` по флагам.',
  'starter': '',
  'hints': ['Начните со string.ascii_lowercase и добавляйте наборы.'],
  'solution': 'import string\n'
              '\n'
              'def build_alphabet(digits=True, symbols=False, upper=True):\n'
              '    a = string.ascii_lowercase\n'
              '    if upper:\n'
              '        a += string.ascii_uppercase\n'
              '    if digits:\n'
              '        a += string.digits\n'
              '    if symbols:\n'
              '        a += string.punctuation\n'
              '    return a',
  'explanation': '',
  'tests': [{'stdin': '', 'expected': None, 'assert': 'assert len(build_alphabet()) == 62', 'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert build_alphabet(False, False, False) == 'abcdefghijklmnopqrstuvwxyz'", 'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': 'import string\nassert set(string.punctuation) <= set(build_alphabet(symbols=True))',
             'hidden': False}],
  'answer': None},
 {'id': 'l6_02_t2',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Генерация с гарантией',
  'prompt': 'Напишите `generate(length, digits=True, symbols=False, upper=True)`: пароль из secrets, в котором точно есть хотя бы одна строчная, и '
            'по одной из каждой включённой категории. Если length меньше числа категорий — ValueError.',
  'starter': '',
  'hints': ['Сначала возьмите по одному символу из каждой группы.', 'Остальное — из общего алфавита, затем перемешайте.'],
  'solution': 'import secrets\n'
              'import string\n'
              '\n'
              'def generate(length, digits=True, symbols=False, upper=True):\n'
              '    groups = [string.ascii_lowercase]\n'
              '    if upper:\n'
              '        groups.append(string.ascii_uppercase)\n'
              '    if digits:\n'
              '        groups.append(string.digits)\n'
              '    if symbols:\n'
              '        groups.append(string.punctuation)\n'
              '    if length < len(groups):\n'
              "        raise ValueError('Слишком короткий пароль')\n"
              '    chars = [secrets.choice(g) for g in groups]\n'
              "    alphabet = ''.join(groups)\n"
              '    chars += [secrets.choice(alphabet) for _ in range(length - len(chars))]\n'
              '    secrets.SystemRandom().shuffle(chars)\n'
              "    return ''.join(chars)",
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 'import string\n'
                       'for _ in range(50):\n'
                       '    p = generate(8)\n'
                       '    assert len(p) == 8\n'
                       '    assert any(c.islower() for c in p) and any(c.isupper() for c in p) and any(c.isdigit() for c in p), p',
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': 'import string\nfor _ in range(30):\n    p = generate(4, symbols=True)\n    assert any(c in string.punctuation for c in p), p',
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': 'try:\n    generate(2, symbols=True)\n    assert False\nexcept ValueError:\n    pass',
             'hidden': False}],
  'answer': None},
 {'id': 'l6_02_t3',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Оценка стойкости',
  'prompt': 'Напишите `strength(p)`: баллы — +1 за длину ≥ 8, +1 за длину ≥ 12, +1 за строчные, +1 за заглавные, +1 за цифры, +1 за другие символы. '
            '0–2 → `слабый`, 3–4 → `средний`, 5–6 → `надёжный`.',
  'starter': '',
  'hints': ['True + True = 2 — логические значения складываются как числа.'],
  'solution': 'def strength(p):\n'
              '    score = (len(p) >= 8) + (len(p) >= 12)\n'
              '    score += any(c.islower() for c in p)\n'
              '    score += any(c.isupper() for c in p)\n'
              '    score += any(c.isdigit() for c in p)\n'
              '    score += any(not c.isalnum() for c in p)\n'
              '    if score <= 2:\n'
              "        return 'слабый'\n"
              '    if score <= 4:\n'
              "        return 'средний'\n"
              "    return 'надёжный'",
  'explanation': '',
  'tests': [{'stdin': '', 'expected': None, 'assert': "assert strength('1234') == 'слабый'", 'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert strength('password1') == 'средний'", 'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert strength('Pa55word!') == 'надёжный'", 'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert strength('Tr0ub4dor&3x!') == 'надёжный'", 'hidden': True}],
  'answer': None},
 {'id': 'l6_02_t4',
  'difficulty': 'easy',
  'kind': 'predict',
  'title': 'Энтропия',
  'prompt': 'Что выведет этот код? Впишите вывод точно (каждая строка вывода — с новой строки).',
  'starter': 'import math\nprint(round(8 * math.log2(26)), round(16 * math.log2(26)))',
  'hints': ['Длина в 2 раза больше — энтропия в 2 раза больше.'],
  'solution': 'import math\nprint(round(8 * math.log2(26)), round(16 * math.log2(26)))',
  'explanation': '8 · 4.7 ≈ 38, 16 · 4.7 ≈ 75.',
  'tests': [{'stdin': '', 'expected': '38 75', 'assert': None, 'hidden': False}],
  'answer': '38 75'},
 {'id': 'l6_02_t5',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Парольная фраза',
  'prompt': "Напишите `passphrase(words, n, sep='-')`: n случайных слов из списка words через secrets, соединённых sep, первая буква каждого слова "
            'заглавная, в конце — случайная цифра. Если слов в списке меньше 2 — ValueError.',
  'starter': '',
  'hints': ['План: слов меньше 2 → ValueError → n раз `secrets.choice(words).capitalize()` → `sep.join(...)` → плюс `str(secrets.randbelow(10))`.',
            'secrets.choice(words)',
            'secrets.randbelow(10) — цифра 0–9.'],
  'solution': 'import secrets\n'
              '\n'
              "def passphrase(words, n, sep='-'):\n"
              '    if len(words) < 2:\n'
              "        raise ValueError('Нужно больше слов')\n"
              '    chosen = [secrets.choice(words).capitalize() for _ in range(n)]\n'
              '    return sep.join(chosen) + str(secrets.randbelow(10))',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "w = ['кот', 'луна', 'река', 'зима', 'кофе']\n"
                       'for _ in range(20):\n'
                       '    p = passphrase(w, 3)\n'
                       "    parts = p[:-1].split('-')\n"
                       '    assert len(parts) == 3 and all(x.lower() in w and x[0].isupper() for x in parts), p\n'
                       '    assert p[-1].isdigit()',
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "try:\n    passphrase(['один'], 3)\n    assert False\nexcept ValueError:\n    pass",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_02_t6',
  'difficulty': 'easy',
  'kind': 'write',
  'title': 'Проверка по словарю',
  'prompt': 'Популярные пароли взламывают первыми. Напишите `is_common(p, common)`: True, если пароль без учёта регистра и без цифр в конце есть в '
            'множестве `common`.\n'
            '\n'
            "Пример: `is_common('Password123', {'password'})` → True.",
  'starter': '',
  'hints': ['Регистр убирает lower().', "Цифры с конца строки убирает rstrip('0123456789')."],
  'solution': 'def is_common(p, common):\n    return p.lower().rstrip("0123456789") in common',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "c = {'password', 'qwerty', 'admin'}\n"
                       "assert is_common('Password123', c)\n"
                       "assert is_common('QWERTY', c)\n"
                       "assert not is_common('Tr0ub4dor&3', c)",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "assert not is_common('', {'password'})\nassert is_common('admin2026', {'admin'})",
             'hidden': True}],
  'answer': None},
 {'id': 'l6_02_t7',
  'difficulty': 'easy',
  'kind': 'complete',
  'title': 'Маскировка пароля',
  'prompt': 'Пароль нельзя показывать целиком. Допишите `mask(p)`: первые 2 символа видны, остальные заменяются на `*`. Пароли короче 3 символов '
            'полностью скрываются.\n'
            '\n'
            'Замените каждый `___` на нужный код.',
  'starter': 'def mask(p):\n'
             '    if len(p) < 3:\n'
             '        return "*" * ___\n'
             '    return p[___] + "*" * (len(p) - 2)\n'
             '\n'
             'print(mask("secret42"))\n'
             'print(mask("ab"))',
  'hints': ['Первые два символа — срез p[:2].', "Строку можно повторить умножением: '*' * n."],
  'solution': 'def mask(p):\n'
              '    if len(p) < 3:\n'
              '        return "*" * len(p)\n'
              '    return p[:2] + "*" * (len(p) - 2)\n'
              '\n'
              'print(mask("secret42"))\n'
              'print(mask("ab"))',
  'explanation': '',
  'tests': [{'stdin': '', 'expected': 'se******\n**', 'assert': None, 'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert mask('') == ''\nassert mask('abc') == 'ab*'", 'hidden': True}],
  'answer': None},
 {'id': 'l6_02_t8',
  'difficulty': 'medium',
  'kind': 'practical',
  'title': 'Пакет паролей',
  'prompt': 'Напишите `generate_many(n, length)`: список из n **разных** паролей длины length из латинских букв и цифр, созданных модулем `secrets`. '
            'Если n > 1000 — ValueError `Слишком много паролей`.',
  'starter': '',
  'hints': ['Уникальность удобно обеспечить множеством set: повторы в него не добавятся.',
            'secrets.choice(алфавит) — случайный символ, подходящий для паролей.'],
  'solution': 'import secrets\n'
              'import string\n'
              '\n'
              'ALPHABET = string.ascii_letters + string.digits\n'
              '\n'
              'def generate_many(n, length):\n'
              '    if n > 1000:\n'
              '        raise ValueError("Слишком много паролей")\n'
              '    result = set()\n'
              '    while len(result) < n:\n'
              '        result.add("".join(secrets.choice(ALPHABET) for _ in range(length)))\n'
              '    return list(result)',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 'import string\n'
                       'ps = generate_many(20, 12)\n'
                       'assert len(ps) == 20 and len(set(ps)) == 20\n'
                       'assert all(len(p) == 12 for p in ps)\n'
                       'assert all(set(p) <= set(string.ascii_letters + string.digits) for p in ps)',
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': 'try:\n'
                       '    generate_many(5000, 8)\n'
                       "    assert False, 'нужна ошибка'\n"
                       'except ValueError as e:\n'
                       "    assert str(e) == 'Слишком много паролей'",
             'hidden': True}],
  'answer': None},
 {'id': 'l6_03_t1',
  'difficulty': 'easy',
  'kind': 'write',
  'title': 'Модель Task',
  'prompt': 'Создайте класс `Task(id, title, done=False)` с методами `to_dict()` и классовым методом `from_dict(d)` (`@classmethod`), а также '
            '`__str__` как в примере: `[ ] 1. Название` / `[x] 1. Название`.',
  'starter': '',
  'hints': ['@classmethod получает cls вместо self.', 'return cls(...)'],
  'solution': 'class Task:\n'
              '    def __init__(self, id, title, done=False):\n'
              '        self.id = id\n'
              '        self.title = title\n'
              '        self.done = done\n'
              '    def to_dict(self):\n'
              "        return {'id': self.id, 'title': self.title, 'done': self.done}\n"
              '    @classmethod\n'
              '    def from_dict(cls, d):\n'
              "        return cls(d['id'], d['title'], d.get('done', False))\n"
              '    def __str__(self):\n'
              '        return f"[{\'x\' if self.done else \' \'}] {self.id}. {self.title}"',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "t = Task(2, 'Тест')\nassert str(t) == '[ ] 2. Тест'\nt.done = True\nassert str(t) == '[x] 2. Тест'",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "d = {'id': 5, 'title': 'A', 'done': True}\nt = Task.from_dict(d)\nassert t.to_dict() == d",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_03_t2',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Сервис задач',
  'prompt': 'Класс `TodoService` (задачи в списке `self.tasks` объектов Task):\n'
            '- `add(title)` → Task с новым id (max+1, первая — 1). Пустое название — ValueError;\n'
            '- `complete(id)` → True/False (нашлась ли);\n'
            '- `delete(id)` → True/False;\n'
            '- `pending()` и `completed()` — списки задач;\n'
            '- `stats()` → `(всего, выполнено, процент_целым_числом)`.\n'
            'Класс Task напишите сами (как в первой задаче).',
  'starter': '',
  'hints': ['max(..., default=0) + 1 для нового id.', 'next(генератор, None) — найти первый подходящий элемент.'],
  'solution': 'class Task:\n'
              '    def __init__(self, id, title, done=False):\n'
              '        self.id, self.title, self.done = id, title, done\n'
              '\n'
              'class TodoService:\n'
              '    def __init__(self):\n'
              '        self.tasks = []\n'
              '    def add(self, title):\n'
              '        title = title.strip()\n'
              '        if not title:\n'
              "            raise ValueError('Пустое название')\n"
              '        t = Task(max((t.id for t in self.tasks), default=0) + 1, title)\n'
              '        self.tasks.append(t)\n'
              '        return t\n'
              '    def _find(self, id):\n'
              '        return next((t for t in self.tasks if t.id == id), None)\n'
              '    def complete(self, id):\n'
              '        t = self._find(id)\n'
              '        if t:\n'
              '            t.done = True\n'
              '        return t is not None\n'
              '    def delete(self, id):\n'
              '        t = self._find(id)\n'
              '        if t:\n'
              '            self.tasks.remove(t)\n'
              '        return t is not None\n'
              '    def pending(self):\n'
              '        return [t for t in self.tasks if not t.done]\n'
              '    def completed(self):\n'
              '        return [t for t in self.tasks if t.done]\n'
              '    def stats(self):\n'
              '        total = len(self.tasks)\n'
              '        done = len(self.completed())\n'
              '        return total, done, (done * 100 // total if total else 0)',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 's = TodoService()\n'
                       "a = s.add('Урок'); b = s.add('Конспект'); c = s.add('Тест')\n"
                       'assert (a.id, b.id, c.id) == (1, 2, 3)\n'
                       'assert s.complete(2) and not s.complete(9)\n'
                       "assert [t.title for t in s.pending()] == ['Урок', 'Тест']\n"
                       'assert s.stats() == (3, 1, 33)',
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': 's = TodoService()\n'
                       "s.add('a'); s.add('b')\n"
                       'assert s.delete(1) and not s.delete(1)\n'
                       "assert s.add('c').id == 3\n"
                       'try:\n'
                       "    s.add('   ')\n"
                       '    assert False\n'
                       'except ValueError:\n'
                       '    pass\n'
                       'assert TodoService().stats() == (0, 0, 0)',
             'hidden': False}],
  'answer': None},
 {'id': 'l6_03_t3',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'JSON-хранилище',
  'prompt': 'Напишите функции `save_tasks(tasks, path)` (список словарей → JSON с ensure_ascii=False) и `load_tasks(path)` (возвращает список '
            'словарей; при отсутствии файла или ошибке JSON — пустой список).',
  'starter': '',
  'hints': ['json.dump / json.load.', 'Ловите FileNotFoundError и json.JSONDecodeError.'],
  'solution': 'import json\n'
              '\n'
              'def save_tasks(tasks, path):\n'
              "    with open(path, 'w', encoding='utf-8') as f:\n"
              '        json.dump(tasks, f, ensure_ascii=False, indent=2)\n'
              '\n'
              'def load_tasks(path):\n'
              '    try:\n'
              "        with open(path, encoding='utf-8') as f:\n"
              '            return json.load(f)\n'
              '    except (FileNotFoundError, json.JSONDecodeError):\n'
              '        return []',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "data = [{'id': 1, 'title': 'Урок', 'done': False}]\n"
                       "save_tasks(data, 'todo.json')\n"
                       "assert load_tasks('todo.json') == data\n"
                       "assert 'Урок' in open('todo.json', encoding='utf-8').read()",
             'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert load_tasks('нет_такого_файла.json') == []", 'hidden': False}],
  'answer': None},
 {'id': 'l6_03_t4',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Командный интерфейс',
  'prompt': 'Напишите программу, читающую команды до `exit`:\n'
            '- `add ТЕКСТ` → `Добавлено: N`\n'
            '- `done N` → `Готово: N` или `Нет задачи N`\n'
            '- `del N` → `Удалено: N` или `Нет задачи N`\n'
            '- `list` → все задачи (`[ ] 1. Текст`), или `Список пуст`\n'
            '- `stats` → `Всего: A, выполнено: B (C%)`\n'
            '- иначе → `Неизвестная команда`\n'
            'Номер, который не является числом, — `Нужен номер задачи`.',
  'starter': '',
  'hints': ['План:\n'
            '- Класс Task с `__str__`, список tasks, помощник find(n).\n'
            '- Цикл: строка → `cmd, _, arg = line.partition(" ")`; exit → break.\n'
            '- add: новый id, «Добавлено: N».\n'
            '- done/del: `arg.isdigit()` нет → «Нужен номер задачи»; задачи нет → «Нет задачи N»; иначе действие.\n'
            '- list и stats — как в теории; остальное → «Неизвестная команда».',
            "line.partition(' ') делит команду и аргумент.",
            'arg.isdigit() — проверка номера.',
            'Новый id: max(id) + 1.'],
  'solution': 'class Task:\n'
              '    def __init__(self, id, title):\n'
              '        self.id, self.title, self.done = id, title, False\n'
              '    def __str__(self):\n'
              '        return f"[{\'x\' if self.done else \' \'}] {self.id}. {self.title}"\n'
              '\n'
              'tasks = []\n'
              '\n'
              'def find(n):\n'
              '    return next((t for t in tasks if t.id == n), None)\n'
              '\n'
              'while True:\n'
              '    line = input().strip()\n'
              "    if line == 'exit':\n"
              '        break\n'
              "    cmd, _, arg = line.partition(' ')\n"
              "    if cmd == 'add' and arg:\n"
              '        t = Task(max((t.id for t in tasks), default=0) + 1, arg)\n'
              '        tasks.append(t)\n'
              "        print('Добавлено:', t.id)\n"
              "    elif cmd in ('done', 'del'):\n"
              '        if not arg.isdigit():\n'
              "            print('Нужен номер задачи')\n"
              '            continue\n'
              '        t = find(int(arg))\n'
              '        if t is None:\n'
              "            print('Нет задачи', arg)\n"
              "        elif cmd == 'done':\n"
              '            t.done = True\n'
              "            print('Готово:', t.id)\n"
              '        else:\n'
              '            tasks.remove(t)\n'
              "            print('Удалено:', t.id)\n"
              "    elif cmd == 'list':\n"
              '        if not tasks:\n'
              "            print('Список пуст')\n"
              '        for t in tasks:\n'
              '            print(t)\n'
              "    elif cmd == 'stats':\n"
              '        done = sum(t.done for t in tasks)\n'
              '        pct = done * 100 // len(tasks) if tasks else 0\n'
              "        print(f'Всего: {len(tasks)}, выполнено: {done} ({pct}%)')\n"
              '    else:\n'
              "        print('Неизвестная команда')",
  'explanation': '',
  'tests': [{'stdin': 'list\nadd Урок по классам\nadd Переписать конспект\ndone 1\nlist\nstats\ndone 7\ndel x\nfly\nexit',
             'expected': 'Список пуст\n'
                         'Добавлено: 1\n'
                         'Добавлено: 2\n'
                         'Готово: 1\n'
                         '[x] 1. Урок по классам\n'
                         '[ ] 2. Переписать конспект\n'
                         'Всего: 2, выполнено: 1 (50%)\n'
                         'Нет задачи 7\n'
                         'Нужен номер задачи\n'
                         'Неизвестная команда',
             'assert': None,
             'hidden': False},
            {'stdin': 'add a\ndel 1\nadd b\nlist\nexit',
             'expected': 'Добавлено: 1\nУдалено: 1\nДобавлено: 1\n[ ] 1. b',
             'assert': None,
             'hidden': True}],
  'answer': None},
 {'id': 'l6_03_t5',
  'difficulty': 'medium',
  'kind': 'practical',
  'title': 'Приоритеты и сортировка',
  'prompt': 'Напишите `sort_tasks(tasks)`, сортирующую список словарей `{title, priority, done}`: сначала невыполненные, внутри — по приоритету '
            '(`high`, `medium`, `low`), затем по названию. Возвращайте список названий.',
  'starter': '',
  'hints': ['Ключ сортировки — кортеж (done, приоритет, название).', 'False < True, поэтому невыполненные будут первыми.'],
  'solution': "ORDER = {'high': 0, 'medium': 1, 'low': 2}\n"
              '\n'
              'def sort_tasks(tasks):\n'
              "    return [t['title'] for t in sorted(tasks, key=lambda t: (t['done'], ORDER[t['priority']], t['title']))]",
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 'ts = [\n'
                       " {'title': 'в', 'priority': 'low', 'done': False},\n"
                       " {'title': 'а', 'priority': 'high', 'done': True},\n"
                       " {'title': 'б', 'priority': 'high', 'done': False},\n"
                       " {'title': 'г', 'priority': 'medium', 'done': False},\n"
                       ']\n'
                       "assert sort_tasks(ts) == ['б', 'г', 'в', 'а'], sort_tasks(ts)",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_03_t6',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Просроченные задачи',
  'prompt': 'Задачи — словари `{"title", "due", "done"}`, где due — строка даты `ГГГГ-ММ-ДД` или None. Напишите `overdue(tasks, today)` — список '
            'названий невыполненных задач со сроком раньше today, по возрастанию срока.',
  'starter': '',
  'hints': ['Даты в формате ГГГГ-ММ-ДД можно сравнивать как строки.', 'Сначала отфильтруйте, потом отсортируйте по ключу due.'],
  'solution': 'def overdue(tasks, today):\n'
              '    late = [t for t in tasks if not t["done"] and t["due"] and t["due"] < today]\n'
              '    return [t["title"] for t in sorted(late, key=lambda t: t["due"])]',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "ts = [{'title': 'A', 'due': '2026-11-20', 'done': False}, {'title': 'B', 'due': '2026-11-10', 'done': False},\n"
                       "      {'title': 'C', 'due': '2026-11-01', 'done': True}, {'title': 'D', 'due': None, 'done': False},\n"
                       "      {'title': 'E', 'due': '2026-12-01', 'done': False}]\n"
                       "assert overdue(ts, '2026-11-30') == ['B', 'A']",
             'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert overdue([], '2026-01-01') == []", 'hidden': True}],
  'answer': None},
 {'id': 'l6_03_t7',
  'difficulty': 'easy',
  'kind': 'complete',
  'title': 'Поиск задач',
  'prompt': 'Допишите `search(tasks, query)`: названия задач, в которых встречается query без учёта регистра.\n'
            '\n'
            'Замените каждый `___` на нужный код.',
  'starter': 'def search(tasks, query):\n'
             '    q = query.___()\n'
             '    return [t["title"] for t in tasks if q ___ t["title"].lower()]\n'
             '\n'
             'tasks = [{"title": "Купить хлеб"}, {"title": "Учить Python"}, {"title": "Купить молоко"}]\n'
             'print(search(tasks, "КУПИТЬ"))',
  'hints': ['Приведите и запрос, и название к нижнему регистру.', 'Проверка вхождения подстроки — оператор in.'],
  'solution': 'def search(tasks, query):\n'
              '    q = query.lower()\n'
              '    return [t["title"] for t in tasks if q in t["title"].lower()]\n'
              '\n'
              'tasks = [{"title": "Купить хлеб"}, {"title": "Учить Python"}, {"title": "Купить молоко"}]\n'
              'print(search(tasks, "КУПИТЬ"))',
  'explanation': '',
  'tests': [{'stdin': '', 'expected': "['Купить хлеб', 'Купить молоко']", 'assert': None, 'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert search([{'title': 'a'}], 'b') == []", 'hidden': True}],
  'answer': None},
 {'id': 'l6_03_t8',
  'difficulty': 'medium',
  'kind': 'practical',
  'title': 'Сводка',
  'prompt': 'Напишите `summary(tasks)` → строка `Всего: N, выполнено: K (P%)`, где P — целый процент (округление вниз). Для пустого списка — `Задач '
            'нет`.',
  'starter': '',
  'hints': ["Число выполненных: sum(1 for t in tasks if t['done']).", 'Целый процент: done * 100 // len(tasks).'],
  'solution': 'def summary(tasks):\n'
              '    if not tasks:\n'
              '        return "Задач нет"\n'
              '    done = sum(1 for t in tasks if t["done"])\n'
              '    return f"Всего: {len(tasks)}, выполнено: {done} ({done * 100 // len(tasks)}%)"',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "assert summary([{'done': True}, {'done': False}, {'done': False}]) == 'Всего: 3, выполнено: 1 (33%)'\n"
                       "assert summary([]) == 'Задач нет'",
             'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert summary([{'done': True}]) == 'Всего: 1, выполнено: 1 (100%)'", 'hidden': True}],
  'answer': None},
 {'id': 'l6_04_t1',
  'difficulty': 'easy',
  'kind': 'write',
  'title': 'URL запроса',
  'prompt': 'Напишите `rates_url(base, symbols)`: возвращает `https://api.frankfurter.dev/v1/latest?base=BASE&symbols=A,B` (символы через запятую, в '
            'верхнем регистре). Если symbols пуст — без параметра symbols.',
  'starter': '',
  'hints': ["','.join(...)", 'upper()'],
  'solution': 'def rates_url(base, symbols):\n'
              "    url = f'https://api.frankfurter.dev/v1/latest?base={base.upper()}'\n"
              '    if symbols:\n'
              "        url += '&symbols=' + ','.join(s.upper() for s in symbols)\n"
              '    return url',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "assert rates_url('usd', ['eur', 'gbp']) == 'https://api.frankfurter.dev/v1/latest?base=USD&symbols=EUR,GBP'",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "assert rates_url('EUR', []) == 'https://api.frankfurter.dev/v1/latest?base=EUR'",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_04_t2',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Конвертация',
  'prompt': 'Напишите `convert(amount, src, dst, rates, base)` с кросс-курсом (rates — курсы к base). Неизвестная валюта — ValueError `Неизвестная '
            'валюта: XXX`. Результат округлите до 2 знаков.',
  'starter': '',
  'hints': ['Курс базовой валюты к самой себе = 1.', 'amount / rate(src) * rate(dst).'],
  'solution': 'def convert(amount, src, dst, rates, base):\n'
              '    def rate(c):\n'
              '        if c == base:\n'
              '            return 1.0\n'
              '        if c not in rates:\n'
              "            raise ValueError(f'Неизвестная валюта: {c}')\n"
              '        return rates[c]\n'
              '    return round(amount / rate(src) * rate(dst), 2)',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "r = {'EUR': 0.86, 'RUB': 80.0}\n"
                       "assert convert(100, 'USD', 'RUB', r, 'USD') == 8000.0\n"
                       "assert convert(100, 'EUR', 'RUB', r, 'USD') == 9302.33\n"
                       "assert convert(5, 'EUR', 'EUR', r, 'USD') == 5.0",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': 'try:\n'
                       "    convert(1, 'USD', 'XYZ', {}, 'USD')\n"
                       '    assert False\n'
                       'except ValueError as e:\n'
                       "    assert str(e) == 'Неизвестная валюта: XYZ'",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_04_t3',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Получение курсов',
  'prompt': 'Напишите `fetch_rates(base, opener)`: opener(url) возвращает строку JSON-ответа (в приложении это urlopen, в тесте — имитация). Верните '
            'кортеж (date, rates). Если в ответе нет `rates` — ValueError.',
  'starter': '',
  'hints': ['json.loads(opener(url))'],
  'solution': 'import json\n'
              '\n'
              'def fetch_rates(base, opener):\n'
              "    data = json.loads(opener(f'https://api.frankfurter.dev/v1/latest?base={base}'))\n"
              "    if 'rates' not in data:\n"
              "        raise ValueError('Некорректный ответ API')\n"
              "    return data.get('date'), data['rates']",
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 'seen = []\n'
                       'def op(url):\n'
                       '    seen.append(url)\n'
                       '    return \'{"amount": 1.0, "base": "USD", "date": "2026-11-27", "rates": {"EUR": 0.86}}\'\n'
                       "assert fetch_rates('USD', op) == ('2026-11-27', {'EUR': 0.86})\n"
                       "assert 'base=USD' in seen[0]",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': 'try:\n    fetch_rates(\'USD\', lambda url: \'{"message": "not found"}\')\n    assert False\nexcept ValueError:\n    pass',
             'hidden': False}],
  'answer': None},
 {'id': 'l6_04_t4',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Кэш и оффлайн',
  'prompt': 'Класс `RatesService(opener, path)`: метод `get(base)` пытается загрузить свежие курсы (opener может бросить `OSError` при отсутствии '
            'сети), сохраняет их в JSON-файл path вместе с датой и base и возвращает `(date, rates, "online")`. Если сети нет — возвращает последние '
            'сохранённые курсы `(date, rates, "offline")`. Если и кэша нет — RuntimeError `Нет сети и сохранённых курсов`.',
  'starter': '',
  'hints': ['План (схема «онлайн, кэш, оффлайн» из теории):\n'
            '- try: json.loads(opener(url)) → записать в path словарь {base, date, rates} → вернуть (date, rates, "online").\n'
            '- except OSError: внутренний try читает файл → (date, rates, "offline").\n'
            '- Внутренний except (OSError, ValueError, KeyError) → RuntimeError с текстом из условия.',
            'URLError и TimeoutError — наследники OSError.',
            'Сначала try сети, в except — чтение кэша.'],
  'solution': 'import json\n'
              '\n'
              'class RatesService:\n'
              '    def __init__(self, opener, path):\n'
              '        self.opener = opener\n'
              '        self.path = path\n'
              '    def get(self, base):\n'
              '        try:\n'
              "            data = json.loads(self.opener(f'https://api.frankfurter.dev/v1/latest?base={base}'))\n"
              "            with open(self.path, 'w', encoding='utf-8') as f:\n"
              "                json.dump({'base': base, 'date': data['date'], 'rates': data['rates']}, f)\n"
              "            return data['date'], data['rates'], 'online'\n"
              '        except OSError:\n'
              '            try:\n'
              "                with open(self.path, encoding='utf-8') as f:\n"
              '                    c = json.load(f)\n'
              "                return c['date'], c['rates'], 'offline'\n"
              '            except (OSError, ValueError, KeyError):\n'
              "                raise RuntimeError('Нет сети и сохранённых курсов')",
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 'import os\n'
                       "if os.path.exists('rates.json'): os.remove('rates.json')\n"
                       "net = {'on': True}\n"
                       'def op(url):\n'
                       "    if not net['on']:\n"
                       "        raise OSError('нет сети')\n"
                       '    return \'{"date": "2026-11-27", "rates": {"EUR": 0.86}}\'\n'
                       "s = RatesService(op, 'rates.json')\n"
                       "assert s.get('USD') == ('2026-11-27', {'EUR': 0.86}, 'online')\n"
                       "net['on'] = False\n"
                       "assert s.get('USD') == ('2026-11-27', {'EUR': 0.86}, 'offline')",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': 'import os\n'
                       "if os.path.exists('none.json'): os.remove('none.json')\n"
                       'def op(url):\n'
                       '    raise OSError\n'
                       'try:\n'
                       "    RatesService(op, 'none.json').get('USD')\n"
                       '    assert False\n'
                       'except RuntimeError as e:\n'
                       "    assert 'Нет сети' in str(e)",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_04_t5',
  'difficulty': 'medium',
  'kind': 'practical',
  'title': 'Форматирование результата',
  'prompt': 'Напишите `format_result(amount, src, result, dst, date, mode)` → строка `100 USD = 8000.00 RUB (курс на 2026-11-27)`, а для mode == '
            "'offline' добавьте в конце ` — без сети, сохранённый курс`. Суммы — с двумя знаками и пробелами между тысячами: `1 234.50`.",
  'starter': '',
  'hints': ['f"{x:,.2f}" даёт 1,234.50 — замените запятую на пробел.'],
  'solution': 'def money(x):\n'
              "    return f'{x:,.2f}'.replace(',', ' ')\n"
              '\n'
              'def format_result(amount, src, result, dst, date, mode):\n'
              "    s = f'{money(amount)} {src} = {money(result)} {dst} (курс на {date})'\n"
              "    if mode == 'offline':\n"
              "        s += ' — без сети, сохранённый курс'\n"
              '    return s',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "assert format_result(100, 'USD', 8000, 'RUB', '2026-11-27', 'online') == '100.00 USD = 8 000.00 RUB (курс на 2026-11-27)'",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "assert format_result(1234.5, 'EUR', 99.1, 'GBP', '2026-11-26', 'offline') == '1 234.50 EUR = 99.10 GBP (курс на 2026-11-26) "
                       "— без сети, сохранённый курс'",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_04_t6',
  'difficulty': 'easy',
  'kind': 'write',
  'title': 'Проверка кода валюты',
  'prompt': 'Напишите `valid_code(code)`: убирает пробелы по краям и возвращает код в верхнем регистре, если это ровно 3 латинские буквы. Иначе — '
            'ValueError `Неверный код валюты: <code>` (исходная строка).',
  'starter': '',
  'hints': ['Сначала strip() и upper().', "Кириллица не входит в диапазон 'A'..'Z' — так её легко отсечь."],
  'solution': 'def valid_code(code):\n'
              '    c = code.strip().upper()\n'
              '    if len(c) != 3 or not all("A" <= ch <= "Z" for ch in c):\n'
              '        raise ValueError(f"Неверный код валюты: {code}")\n'
              '    return c',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "assert valid_code(' usd ') == 'USD'\n"
                       "assert valid_code('Eur') == 'EUR'\n"
                       'try:\n'
                       "    valid_code('рубль')\n"
                       '    assert False\n'
                       'except ValueError as e:\n'
                       "    assert str(e) == 'Неверный код валюты: рубль'",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "for bad in ['US', 'USDT', 'U5D', '']:\n"
                       '    try:\n'
                       '        valid_code(bad)\n'
                       '        assert False, bad\n'
                       '    except ValueError:\n'
                       '        pass',
             'hidden': True}],
  'answer': None},
 {'id': 'l6_04_t7',
  'difficulty': 'medium',
  'kind': 'complete',
  'title': 'Таблица курсов',
  'prompt': 'Допишите вывод таблицы курсов: валюты по алфавиту, курс выровнен вправо в поле шириной 10 с 4 знаками после точки.\n'
            '\n'
            'Замените каждый `___` на нужный код.',
  'starter': 'rates = {"USD": 0.0112, "EUR": 0.0105, "CNY": 0.0811}\nfor code in ___(rates):\n    print(f"{code}: {rates[code]:___}")',
  'hints': ['Ключи словаря по алфавиту даёт sorted(rates).', 'Формат «вправо, ширина 10, 4 знака»: >10.4f.'],
  'solution': 'rates = {"USD": 0.0112, "EUR": 0.0105, "CNY": 0.0811}\nfor code in sorted(rates):\n    print(f"{code}: {rates[code]:>10.4f}")',
  'explanation': '',
  'tests': [{'stdin': '', 'expected': 'CNY:     0.0811\nEUR:     0.0105\nUSD:     0.0112', 'assert': None, 'hidden': False}],
  'answer': None},
 {'id': 'l6_04_t8',
  'difficulty': 'medium',
  'kind': 'practical',
  'title': 'Запрос пользователя',
  'prompt': 'Напишите `parse_request(text)`: разбирает фразы вида `100 usd в rub`, `2,5 EUR to USD`, `10 cny -> eur` и возвращает кортеж (сумма '
            'float, ИЗ, В) с кодами в верхнем регистре. Разделитель — `в`, `to` или `->`; десятичная запятая допустима. Любой другой формат — '
            'ValueError `Формат: 100 USD в RUB`.',
  'starter': '',
  'hints': ['Разбейте строку split() — должно получиться 4 части.', 'Запятую замените точкой перед float().'],
  'solution': 'def parse_request(text):\n'
              '    parts = text.split()\n'
              '    if len(parts) != 4 or parts[2].lower() not in ("в", "to", "->"):\n'
              '        raise ValueError("Формат: 100 USD в RUB")\n'
              '    try:\n'
              '        amount = float(parts[0].replace(",", "."))\n'
              '    except ValueError:\n'
              '        raise ValueError("Формат: 100 USD в RUB")\n'
              '    return amount, parts[1].upper(), parts[3].upper()',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "assert parse_request('100 usd в rub') == (100.0, 'USD', 'RUB')\n"
                       "assert parse_request('2,5 EUR to USD') == (2.5, 'EUR', 'USD')\n"
                       "assert parse_request('10 cny -> eur') == (10.0, 'CNY', 'EUR')",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "for bad in ['100 usd', 'сто usd в rub', '1 usd из rub']:\n"
                       '    try:\n'
                       '        parse_request(bad)\n'
                       '        assert False, bad\n'
                       '    except ValueError as e:\n'
                       "        assert str(e) == 'Формат: 100 USD в RUB'",
             'hidden': True}],
  'answer': None},
 {'id': 'l6_05_t1',
  'difficulty': 'easy',
  'kind': 'write',
  'title': 'Все числа',
  'prompt': 'Напишите `numbers(text)`, возвращающую список целых чисел (int), найденных в тексте, включая отрицательные (`-5`).',
  'starter': '',
  'hints': ["Шаблон r'-?\\d+'."],
  'solution': "import re\n\ndef numbers(text):\n    return [int(x) for x in re.findall(r'-?\\d+', text)]",
  'explanation': '',
  'tests': [{'stdin': '', 'expected': None, 'assert': "assert numbers('было 5, стало -3, всего 120') == [5, -3, 120]", 'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert numbers('нет чисел') == []", 'hidden': False}],
  'answer': None},
 {'id': 'l6_05_t2',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Email и домены',
  'prompt': 'Напишите `email_domains(text)` — словарь домен → количество адресов с этим доменом (адреса в любом регистре; домен приводите к '
            'нижнему). Порядок — по первому появлению.',
  'starter': '',
  'hints': ['Группа ( ) в шаблоне — findall вернёт только её содержимое.', 'Домен: части через точку.'],
  'solution': 'import re\n'
              '\n'
              'def email_domains(text):\n'
              '    res = {}\n'
              "    for email in re.findall(r'[\\w.+-]+@([\\w-]+(?:\\.[\\w-]+)+)', text):\n"
              '        d = email.lower()\n'
              '        res[d] = res.get(d, 0) + 1\n'
              '    return res',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "t = 'a@mail.ru, B@Mail.ru; c.d@gmail.com и e@sub.example.org'\n"
                       "assert email_domains(t) == {'mail.ru': 2, 'gmail.com': 1, 'sub.example.org': 1}, email_domains(t)",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_05_t3',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Заголовки HTML',
  'prompt': 'Напишите класс `HeadingParser(HTMLParser)`, собирающий текст всех заголовков h1–h3 в список `self.headings` как пары (`h1`, `Текст`). '
            'Функция `headings(html)` возвращает этот список.',
  'starter': '',
  'hints': ['Запоминайте текущий заголовок в handle_starttag.', 'Накапливайте текст в handle_data, сохраняйте в handle_endtag.'],
  'solution': 'from html.parser import HTMLParser\n'
              '\n'
              'class HeadingParser(HTMLParser):\n'
              '    def __init__(self):\n'
              '        super().__init__()\n'
              '        self.headings = []\n'
              '        self.current = None\n'
              '    def handle_starttag(self, tag, attrs):\n'
              "        if tag in ('h1', 'h2', 'h3'):\n"
              "            self.current = [tag, '']\n"
              '    def handle_data(self, data):\n'
              '        if self.current:\n'
              '            self.current[1] += data\n'
              '    def handle_endtag(self, tag):\n'
              '        if self.current and tag == self.current[0]:\n'
              '            self.headings.append((tag, self.current[1].strip()))\n'
              '            self.current = None\n'
              '\n'
              'def headings(html):\n'
              '    p = HeadingParser()\n'
              '    p.feed(html)\n'
              '    return p.headings',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "h = '<h1>Python Academy</h1><p>текст</p><h2>Урок <b>1</b></h2><h4>нет</h4><h3> Итоги </h3>'\n"
                       "assert headings(h) == [('h1', 'Python Academy'), ('h2', 'Урок 1'), ('h3', 'Итоги')], headings(h)",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_05_t4',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Парсер логов',
  'prompt': 'Строки лога: `2026-11-30 10:15:02 ERROR [db] Нет соединения`. Напишите `parse_log(text)` → список словарей `{"date", "time", "level", '
            '"module", "message"}` для корректных строк (некорректные пропускать), и `summary(entries)` → словарь уровень → количество, '
            'отсортированный по убыванию количества (при равенстве — по алфавиту уровня).',
  'starter': '',
  'hints': ['План:\n'
            '- Шаблон из теории (пять групп) через re.compile.\n'
            '- parse_log: для каждой строки match; есть совпадение → словарь из m.groups().\n'
            '- summary: счётчик уровней → `dict(sorted(c.items(), key=lambda kv: (-kv[1], kv[0])))`.',
            're.compile для шаблона с группами.',
            'm.groups() возвращает кортеж групп.'],
  'solution': 'import re\n'
              '\n'
              "PATTERN = re.compile(r'^(\\d{4}-\\d{2}-\\d{2}) (\\d{2}:\\d{2}:\\d{2}) (\\w+) \\[(\\w+)\\] (.+)$')\n"
              '\n'
              'def parse_log(text):\n'
              '    res = []\n'
              '    for line in text.splitlines():\n'
              '        m = PATTERN.match(line.strip())\n'
              '        if m:\n'
              '            d, t, lvl, mod, msg = m.groups()\n'
              "            res.append({'date': d, 'time': t, 'level': lvl, 'module': mod, 'message': msg})\n"
              '    return res\n'
              '\n'
              'def summary(entries):\n'
              '    c = {}\n'
              '    for e in entries:\n'
              "        c[e['level']] = c.get(e['level'], 0) + 1\n"
              '    return dict(sorted(c.items(), key=lambda kv: (-kv[1], kv[0])))',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "log = '''2026-11-30 10:15:02 ERROR [db] Нет соединения\n"
                       'мусор\n'
                       '2026-11-30 10:15:05 INFO [web] Запрос /\n'
                       '2026-11-30 10:16:00 ERROR [web] Тайм-аут\n'
                       "2026-11-30 10:17:00 WARNING [db] Медленно'''\n"
                       'e = parse_log(log)\n'
                       'assert len(e) == 4\n'
                       "assert e[0] == {'date': '2026-11-30', 'time': '10:15:02', 'level': 'ERROR', 'module': 'db', 'message': 'Нет соединения'}\n"
                       "assert list(summary(e).items()) == [('ERROR', 2), ('INFO', 1), ('WARNING', 1)]",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_05_t5',
  'difficulty': 'medium',
  'kind': 'practical',
  'title': 'Отчёт в CSV',
  'prompt': 'Напишите `to_csv(entries, path)`: записать список словарей в CSV с заголовком из ключей первого словаря (DictWriter). Для пустого '
            'списка — создать пустой файл. Верните число записанных строк данных.',
  'starter': '',
  'hints': ['csv.DictWriter(f, fieldnames=...)', 'writeheader(), writerows().'],
  'solution': 'import csv\n'
              '\n'
              'def to_csv(entries, path):\n'
              "    with open(path, 'w', newline='', encoding='utf-8') as f:\n"
              '        if not entries:\n'
              '            return 0\n'
              '        w = csv.DictWriter(f, fieldnames=list(entries[0]))\n'
              '        w.writeheader()\n'
              '        w.writerows(entries)\n'
              '    return len(entries)',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "n = to_csv([{'a': 1, 'b': 'x'}, {'a': 2, 'b': 'y, z'}], 'r.csv')\n"
                       'assert n == 2\n'
                       'assert open(\'r.csv\', encoding=\'utf-8\').read().splitlines() == [\'a,b\', \'1,x\', \'2,"y, z"\']',
             'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert to_csv([], 'e.csv') == 0 and open('e.csv').read() == ''", 'hidden': False}],
  'answer': None},
 {'id': 'l6_05_t6',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Даты в тексте',
  'prompt': 'Напишите `dates(text)`: найти в тексте даты вида `ДД.ММ.ГГГГ` и вернуть их списком в формате ISO `ГГГГ-ММ-ДД` в порядке появления.',
  'starter': '',
  'hints': ['Группы в шаблоне re.findall вернут кортежи (день, месяц, год).', 'Шаблон: (\\d{2})\\.(\\d{2})\\.(\\d{4}) — точку экранируйте.'],
  'solution': 'import re\n\ndef dates(text):\n    return [f"{y}-{m}-{d}" for d, m, y in re.findall(r"\\b(\\d{2})\\.(\\d{2})\\.(\\d{4})\\b", text)]',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "assert dates('Встреча 05.12.2026, отчёт до 30.11.2026.') == ['2026-12-05', '2026-11-30']\nassert dates('нет дат') == []",
             'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert dates('1.2.2026 не подходит, 01.02.2026 подходит') == ['2026-02-01']", 'hidden': True}],
  'answer': None},
 {'id': 'l6_05_t7',
  'difficulty': 'easy',
  'kind': 'complete',
  'title': 'Самые частые слова',
  'prompt': 'Допишите подсчёт: выведите 2 самых частых слова текста (без учёта регистра) с количеством.\n\nЗамените каждый `___` на нужный код.',
  'starter': 'from collections import ___\n'
             'text = "Кот видит кота. Кот спит, пёс спит"\n'
             'words = [w.strip(".,").lower() for w in text.split()]\n'
             'for word, n in Counter(words).___(2):\n'
             '    print(word, n)',
  'hints': ['Счётчик элементов — Counter из collections.', 'Самые частые даёт most_common(2).'],
  'solution': 'from collections import Counter\n'
              'text = "Кот видит кота. Кот спит, пёс спит"\n'
              'words = [w.strip(".,").lower() for w in text.split()]\n'
              'for word, n in Counter(words).most_common(2):\n'
              '    print(word, n)',
  'explanation': '',
  'tests': [{'stdin': '', 'expected': 'кот 2\nспит 2', 'assert': None, 'hidden': False}],
  'answer': None},
 {'id': 'l6_05_t8',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Ссылки из HTML',
  'prompt': 'Напишите `links(html, base)`: найти все ссылки `<a href="...">` и вернуть список абсолютных адресов (относительные достраиваются от '
            'base через urllib.parse.urljoin), без повторов, в порядке появления. Используйте html.parser.HTMLParser.',
  'starter': '',
  'hints': ['План: класс-парсер из теории собирает href тегов a → для каждого `urljoin(base, href)` → добавляйте в результат, только если такого ещё '
            'нет.',
            'Унаследуйте класс от HTMLParser и переопределите handle_starttag(tag, attrs).',
            'attrs — список пар (имя, значение).',
            "urljoin('https://e.com/dir/', 'page.html') достраивает адрес."],
  'solution': 'from html.parser import HTMLParser\n'
              'from urllib.parse import urljoin\n'
              '\n'
              'class LinkParser(HTMLParser):\n'
              '    def __init__(self):\n'
              '        super().__init__()\n'
              '        self.found = []\n'
              '\n'
              '    def handle_starttag(self, tag, attrs):\n'
              '        if tag == "a":\n'
              '            for name, value in attrs:\n'
              '                if name == "href" and value:\n'
              '                    self.found.append(value)\n'
              '\n'
              'def links(html, base):\n'
              '    p = LinkParser()\n'
              '    p.feed(html)\n'
              '    result = []\n'
              '    for href in p.found:\n'
              '        url = urljoin(base, href)\n'
              '        if url not in result:\n'
              '            result.append(url)\n'
              '    return result',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 'h = \'<p><a href="/docs">Docs</a> <a href="https://python.org">Py</a> <a href="/docs">ещё</a></p>\'\n'
                       "assert links(h, 'https://example.com/') == ['https://example.com/docs', 'https://python.org']",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': 'assert links(\'<a name="x">без ссылки</a>\', \'https://e.com/\') == []\n'
                       'assert links(\'<a href="page.html">p</a>\', \'https://e.com/dir/\') == [\'https://e.com/dir/page.html\']',
             'hidden': True}],
  'answer': None},
 {'id': 'l6_06_t1',
  'difficulty': 'easy',
  'kind': 'write',
  'title': 'Категория файла',
  'prompt': 'Напишите `category(filename)`: `.jpg .jpeg .png .gif` → `Изображения`, `.pdf .docx .txt .md` → `Документы`, `.zip .rar .7z` → `Архивы`, '
            '`.mp3 .wav` → `Музыка`, иначе `Другое`. Регистр расширения не важен.',
  'starter': '',
  'hints': ['Path(filename).suffix.lower()', 'Словарь категория → множество расширений.'],
  'solution': 'from pathlib import Path\n'
              '\n'
              'CATS = {\n'
              "    'Изображения': {'.jpg', '.jpeg', '.png', '.gif'},\n"
              "    'Документы': {'.pdf', '.docx', '.txt', '.md'},\n"
              "    'Архивы': {'.zip', '.rar', '.7z'},\n"
              "    'Музыка': {'.mp3', '.wav'},\n"
              '}\n'
              '\n'
              'def category(filename):\n'
              '    ext = Path(filename).suffix.lower()\n'
              '    for name, exts in CATS.items():\n'
              '        if ext in exts:\n'
              '            return name\n'
              "    return 'Другое'",
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "assert category('IMG_001.JPG') == 'Изображения'\n"
                       "assert category('отчёт.pdf') == 'Документы'\n"
                       "assert category('backup.7z') == 'Архивы'\n"
                       "assert category('song.mp3') == 'Музыка'\n"
                       "assert category('setup.exe') == 'Другое'\n"
                       "assert category('README') == 'Другое'",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_06_t2',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Человекочитаемый размер',
  'prompt': 'Напишите `human_size(n)`: байты → строка с единицами `Б, КБ, МБ, ГБ` (основание 1024), одна цифра после точки для КБ и больше: 500 → '
            '`500 Б`, 1536 → `1.5 КБ`, 1048576 → `1.0 МБ`.',
  'starter': '',
  'hints': ['Делите на 1024, пока размер ≥ 1024.'],
  'solution': 'def human_size(n):\n'
              "    units = ['Б', 'КБ', 'МБ', 'ГБ', 'ТБ']\n"
              '    if n < 1024:\n'
              "        return f'{n} Б'\n"
              '    size = float(n)\n'
              '    i = 0\n'
              '    while size >= 1024 and i < len(units) - 1:\n'
              '        size /= 1024\n'
              '        i += 1\n'
              "    return f'{size:.1f} {units[i]}'",
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "assert human_size(500) == '500 Б'\n"
                       "assert human_size(1536) == '1.5 КБ'\n"
                       "assert human_size(1048576) == '1.0 МБ'\n"
                       "assert human_size(3 * 1024 ** 3) == '3.0 ГБ'\n"
                       "assert human_size(0) == '0 Б'",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_06_t3',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'План сортировки (dry run)',
  'prompt': 'Напишите `plan(folder)`: для каждого файла (не папки) в folder возвращает пару (имя_файла, категория) — список, отсортированный по '
            'имени. Ничего не перемещайте. Функцию category напишите тоже (как в первой задаче, достаточно категорий Изображения/Документы/Другое).',
  'starter': '',
  'hints': ['Path(folder).iterdir() и f.is_file().'],
  'solution': 'from pathlib import Path\n'
              '\n'
              'def category(name):\n'
              '    ext = Path(name).suffix.lower()\n'
              "    if ext in ('.jpg', '.jpeg', '.png', '.gif'):\n"
              "        return 'Изображения'\n"
              "    if ext in ('.pdf', '.docx', '.txt', '.md'):\n"
              "        return 'Документы'\n"
              "    return 'Другое'\n"
              '\n'
              'def plan(folder):\n'
              '    return sorted((f.name, category(f.name)) for f in Path(folder).iterdir() if f.is_file())',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 'from pathlib import Path\n'
                       'import shutil\n'
                       "shutil.rmtree('plan_demo', ignore_errors=True)\n"
                       "d = Path('plan_demo'); d.mkdir()\n"
                       "for n in ['b.png', 'a.txt', 'c.bin']:\n"
                       "    (d / n).write_text('x')\n"
                       "(d / 'sub').mkdir()\n"
                       "assert plan('plan_demo') == [('a.txt', 'Документы'), ('b.png', 'Изображения'), ('c.bin', 'Другое')]\n"
                       "assert sorted(p.name for p in d.iterdir()) == ['a.txt', 'b.png', 'c.bin', 'sub'], 'Файлы не должны перемещаться'",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_06_t4',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Сортировка файлов',
  'prompt': 'Напишите `organize(folder)`: переместить каждый файл в подпапку своей категории (создавая её). Если файл с таким именем уже есть в '
            'подпапке — добавить суффикс ` (1)`, ` (2)`… перед расширением. Вернуть словарь категория → число перемещённых файлов.',
  'starter': '',
  'hints': ['План:\n'
            '- category и unique_path из теории.\n'
            '- Перебирайте `list(folder.iterdir())`, только файлы.\n'
            '- Папка категории: `(folder / cat).mkdir(exist_ok=True)`.\n'
            '- `shutil.move` в unique_path(папка / имя); считайте в словаре category → количество.',
            'list(folder.iterdir()) — фиксируем список до перемещений.',
            "dst.with_name(f'{stem} ({i}){suffix}')."],
  'solution': 'from pathlib import Path\n'
              'import shutil\n'
              '\n'
              'def category(name):\n'
              '    ext = Path(name).suffix.lower()\n'
              "    if ext in ('.jpg', '.jpeg', '.png', '.gif'):\n"
              "        return 'Изображения'\n"
              "    if ext in ('.pdf', '.docx', '.txt', '.md'):\n"
              "        return 'Документы'\n"
              "    return 'Другое'\n"
              '\n'
              'def unique_path(dst):\n'
              '    if not dst.exists():\n'
              '        return dst\n'
              '    i = 1\n'
              '    while True:\n'
              "        cand = dst.with_name(f'{dst.stem} ({i}){dst.suffix}')\n"
              '        if not cand.exists():\n'
              '            return cand\n'
              '        i += 1\n'
              '\n'
              'def organize(folder):\n'
              '    folder = Path(folder)\n'
              '    counts = {}\n'
              '    for f in list(folder.iterdir()):\n'
              '        if not f.is_file():\n'
              '            continue\n'
              '        cat = category(f.name)\n'
              '        target_dir = folder / cat\n'
              '        target_dir.mkdir(exist_ok=True)\n'
              '        shutil.move(str(f), str(unique_path(target_dir / f.name)))\n'
              '        counts[cat] = counts.get(cat, 0) + 1\n'
              '    return counts',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 'from pathlib import Path\n'
                       'import shutil\n'
                       "shutil.rmtree('org', ignore_errors=True)\n"
                       "d = Path('org'); d.mkdir()\n"
                       "for n in ['a.jpg', 'b.pdf', 'c.txt', 'x.bin']:\n"
                       '    (d / n).write_text(n)\n'
                       "(d / 'Документы').mkdir()\n"
                       "(d / 'Документы' / 'b.pdf').write_text('old')\n"
                       "r = organize('org')\n"
                       "assert r == {'Изображения': 1, 'Документы': 2, 'Другое': 1}, r\n"
                       "assert (d / 'Документы' / 'b (1).pdf').read_text() == 'b.pdf'\n"
                       "assert (d / 'Документы' / 'b.pdf').read_text() == 'old'\n"
                       'assert sorted(p.name for p in d.iterdir() if p.is_file()) == []',
             'hidden': False}],
  'answer': None},
 {'id': 'l6_06_t5',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Поиск дубликатов',
  'prompt': 'Напишите `duplicates(folder)`: рекурсивно найти файлы с одинаковым содержимым (sha256). Вернуть список групп — каждая группа список '
            'имён файлов (относительных путей с `/`), отсортированный; группы отсортированы по первому имени. Группы из одного файла не включать.',
  'starter': '',
  'hints': ['План: `folder.rglob("*")` → только файлы → sha256 от `read_bytes()` → словарь хеш → список относительных путей (as_posix) → группы '
            'длиной > 1, каждая отсортирована → отсортировать список групп.',
            "rglob('*') обходит папку рекурсивно.",
            'relative_to(folder).as_posix() — путь с /.'],
  'solution': 'from pathlib import Path\n'
              'import hashlib\n'
              '\n'
              'def duplicates(folder):\n'
              '    folder = Path(folder)\n'
              '    groups = {}\n'
              "    for f in folder.rglob('*'):\n"
              '        if f.is_file():\n'
              '            h = hashlib.sha256(f.read_bytes()).hexdigest()\n'
              '            groups.setdefault(h, []).append(f.relative_to(folder).as_posix())\n'
              '    return sorted(sorted(g) for g in groups.values() if len(g) > 1)',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 'from pathlib import Path\n'
                       'import shutil\n'
                       "shutil.rmtree('dup', ignore_errors=True)\n"
                       "d = Path('dup'); (d / 'sub').mkdir(parents=True)\n"
                       "(d / 'a.txt').write_text('X')\n"
                       "(d / 'b.txt').write_text('Y')\n"
                       "(d / 'sub' / 'copy_of_a.txt').write_text('X')\n"
                       "(d / 'c.txt').write_text('Y')\n"
                       "(d / 'u.txt').write_text('уникальный')\n"
                       "assert duplicates('dup') == [['a.txt', 'sub/copy_of_a.txt'], ['b.txt', 'c.txt']], duplicates('dup')",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_06_t6',
  'difficulty': 'easy',
  'kind': 'write',
  'title': 'Безопасное имя файла',
  'prompt': 'Напишите `safe_name(name)`: заменить символы `<>:"/\\|?*` на `_`, убрать пробелы и точки по краям; если ничего не осталось — вернуть '
            '`file`.',
  'starter': '',
  'hints': ['Переберите запрещённые символы в цикле и замените каждый.', "strip(' .') убирает и пробелы, и точки по краям."],
  'solution': 'def safe_name(name):\n'
              '    for ch in \'<>:"/\\\\|?*\':\n'
              '        name = name.replace(ch, "_")\n'
              '    name = name.strip(" .")\n'
              '    return name or "file"',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "assert safe_name('отчёт: 2026/11?.txt') == 'отчёт_ 2026_11_.txt'\n"
                       "assert safe_name('  ...  ') == 'file'\n"
                       "assert safe_name('норм.txt') == 'норм.txt'",
             'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert safe_name('a*b|c') == 'a_b_c'", 'hidden': True}],
  'answer': None},
 {'id': 'l6_06_t7',
  'difficulty': 'medium',
  'kind': 'complete',
  'title': 'Размер папки',
  'prompt': 'Допишите `folder_size(path)`: суммарный размер всех файлов в папке и её подпапках (os.walk и os.path.getsize).\n'
            '\n'
            'Замените каждый `___` на нужный код.',
  'starter': 'import os\n'
             '\n'
             'def folder_size(path):\n'
             '    total = 0\n'
             '    for root, dirs, files in os.___(path):\n'
             '        for name in files:\n'
             '            total += os.path.getsize(os.path.___(root, name))\n'
             '    return total\n'
             '\n'
             'os.makedirs("demo/sub", exist_ok=True)\n'
             'open("demo/a.txt", "w").write("12345")\n'
             'open("demo/sub/b.txt", "w").write("abc")\n'
             'print(folder_size("demo"))',
  'hints': ['os.walk отдаёт тройки (папка, подпапки, файлы).', 'Полный путь к файлу: os.path.join(root, name).'],
  'solution': 'import os\n'
              '\n'
              'def folder_size(path):\n'
              '    total = 0\n'
              '    for root, dirs, files in os.walk(path):\n'
              '        for name in files:\n'
              '            total += os.path.getsize(os.path.join(root, name))\n'
              '    return total\n'
              '\n'
              'os.makedirs("demo/sub", exist_ok=True)\n'
              'open("demo/a.txt", "w").write("12345")\n'
              'open("demo/sub/b.txt", "w").write("abc")\n'
              'print(folder_size("demo"))',
  'explanation': '',
  'tests': [{'stdin': '', 'expected': '8', 'assert': None, 'hidden': False}],
  'answer': None},
 {'id': 'l6_06_t8',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Отчёт по категориям',
  'prompt': 'Напишите `report(folder)` → словарь `категория → (количество файлов, общий размер)` для файлов прямо в folder (без подпапок). Категорию '
            'определяйте функцией `category` из первой задачи (включите её в решение): `.jpg .png` → `Изображения`, `.txt .pdf` → `Документы`, остальное — '
            '`Другое`.',
  'starter': '',
  'hints': ['План: category из условия → цикл по `os.listdir(folder)` → только файлы → накопление пары (количество, размер) через get(cat, (0, 0)) → '
            'вернуть словарь.',
            'Перебирайте os.listdir(folder) и пропускайте папки (os.path.isfile).',
            'Для накопления удобно result.get(cat, (0, 0)).'],
  'solution': 'import os\n'
              '\n'
              'def category(filename):\n'
              '    ext = os.path.splitext(filename)[1].lower()\n'
              '    if ext in (".jpg", ".png"):\n'
              '        return "Изображения"\n'
              '    if ext in (".txt", ".pdf"):\n'
              '        return "Документы"\n'
              '    return "Другое"\n'
              '\n'
              'def report(folder):\n'
              '    result = {}\n'
              '    for name in os.listdir(folder):\n'
              '        path = os.path.join(folder, name)\n'
              '        if not os.path.isfile(path):\n'
              '            continue\n'
              '        cat = category(name)\n'
              '        count, size = result.get(cat, (0, 0))\n'
              '        result[cat] = (count + 1, size + os.path.getsize(path))\n'
              '    return result',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 'import os\n'
                       "os.makedirs('rep/inner', exist_ok=True)\n"
                       "open('rep/a.txt', 'w').write('1234')\n"
                       "open('rep/b.PNG', 'w').write('12')\n"
                       "open('rep/c.txt', 'w').write('1')\n"
                       "open('rep/d.bin', 'w').write('')\n"
                       "open('rep/inner/e.txt', 'w').write('999')\n"
                       "assert report('rep') == {'Документы': (2, 5), 'Изображения': (1, 2), 'Другое': (1, 0)}",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_07_t1',
  'difficulty': 'easy',
  'kind': 'write',
  'title': 'Разбор обновления',
  'prompt': 'Напишите `extract(update)` → кортеж (chat_id, text, first_name) из словаря обновления Telegram. Если нет message или text — вернуть '
            'None.',
  'starter': '',
  'hints': ["update.get('message')", 'Стикеры и фото не имеют поля text.'],
  'solution': 'def extract(update):\n'
              "    msg = update.get('message')\n"
              "    if not msg or 'text' not in msg:\n"
              '        return None\n'
              "    return msg['chat']['id'], msg['text'], msg.get('from', {}).get('first_name', '')",
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "u = {'update_id': 1, 'message': {'chat': {'id': 555}, 'text': '/start', 'from': {'first_name': 'Аня'}}}\n"
                       "assert extract(u) == (555, '/start', 'Аня')",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "assert extract({'update_id': 2, 'message': {'chat': {'id': 1}, 'sticker': {}}}) is None\n"
                       "assert extract({'update_id': 3, 'edited_message': {}}) is None",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_07_t2',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Команды',
  'prompt': 'Напишите `parse_command(text)` → (команда, аргументы-строка) для текста, начинающегося с `/`: `/tip python` → (`tip`, `python`), '
            '`/start@MyBot` → (`start`, ``). Для обычного текста → (None, text).',
  'starter': '',
  'hints': ["partition(' ') отделяет команду от аргументов.", "split('@')[0] убирает имя бота."],
  'solution': 'def parse_command(text):\n'
              "    if not text.startswith('/'):\n"
              '        return None, text\n'
              "    head, _, args = text.partition(' ')\n"
              "    cmd = head[1:].split('@')[0].lower()\n"
              '    return cmd, args.strip()',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "assert parse_command('/tip python') == ('tip', 'python')\n"
                       "assert parse_command('/start@MyBot') == ('start', '')\n"
                       "assert parse_command('привет') == (None, 'привет')\n"
                       "assert parse_command('/HELP  ') == ('help', '')",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_07_t3',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Логика бота с викториной',
  'prompt': 'Напишите `handle(text, state)` → ответ бота. state — словарь пользователя.\n'
            '- `/start` → сбросить `state` в `{"score": 0, "quiz": None}`, ответ `Привет! /quiz — вопрос, /score — счёт`;\n'
            '- `/quiz` → задать вопрос `Сколько будет 2 ** 3?`, запомнить ответ `8` в state["quiz"], ответ — текст вопроса;\n'
            '- `/score` → `Счёт: N`;\n'
            '- любой другой текст при активном вопросе: правильный → `Верно! +1`, score += 1; неправильный → `Неверно, правильно: 8`; вопрос '
            'закрывается;\n'
            '- иначе → `Не понимаю. /quiz — вопрос`.',
  'starter': '',
  'hints': ['План (автомат из примера):\n'
            '- /start: state.clear() + update начальными значениями, приветствие.\n'
            '- setdefault для score и quiz (на случай, если /start не было).\n'
            '- /quiz → state["quiz"] = "8" и вопрос; /score → «Счёт: N».\n'
            '- Активный вопрос → закрыть, сравнить, ответить.\n'
            '- Иначе → «Не понимаю. /quiz — вопрос».',
            "Храните ожидаемый ответ в state['quiz'].",
            "После ответа закрывайте вопрос: state['quiz'] = None."],
  'solution': 'def handle(text, state):\n'
              "    if text == '/start':\n"
              '        state.clear()\n'
              "        state.update({'score': 0, 'quiz': None})\n"
              "        return 'Привет! /quiz — вопрос, /score — счёт'\n"
              "    state.setdefault('score', 0)\n"
              "    state.setdefault('quiz', None)\n"
              "    if text == '/quiz':\n"
              "        state['quiz'] = '8'\n"
              "        return 'Сколько будет 2 ** 3?'\n"
              "    if text == '/score':\n"
              '        return f"Счёт: {state[\'score\']}"\n'
              "    if state['quiz'] is not None:\n"
              "        right = state['quiz']\n"
              "        state['quiz'] = None\n"
              '        if text.strip() == right:\n'
              "            state['score'] += 1\n"
              "            return 'Верно! +1'\n"
              "        return f'Неверно, правильно: {right}'\n"
              "    return 'Не понимаю. /quiz — вопрос'",
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 's = {}\n'
                       "assert handle('/start', s).startswith('Привет')\n"
                       "assert handle('/quiz', s) == 'Сколько будет 2 ** 3?'\n"
                       "assert handle('8', s) == 'Верно! +1'\n"
                       "assert handle('/quiz', s) and handle('6', s) == 'Неверно, правильно: 8'\n"
                       "assert handle('/score', s) == 'Счёт: 1'\n"
                       "assert handle('что?', s) == 'Не понимаю. /quiz — вопрос'",
             'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "s = {}\nassert handle('/score', s) == 'Счёт: 0'", 'hidden': True}],
  'answer': None},
 {'id': 'l6_07_t4',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Цикл обработки',
  'prompt': 'Напишите `process(updates, states, send)`: для каждого обновления (список словарей Telegram) извлечь chat_id и text (пропускать без '
            'текста), получить ответ функцией `reply(text, state)` (напишите простую: `/start` → `Привет, ИМЯ!`, иначе эхо `Вы написали: TEXT`), '
            'вызвать `send(chat_id, ответ)`. У каждого chat_id — своё состояние в словаре states. Вернуть новый offset (максимальный update_id + 1, '
            'или None, если обновлений нет).',
  'starter': '',
  'hints': ['План:\n'
            '- reply(text, name, state): /start → «Привет, ИМЯ!», иначе «Вы написали: TEXT».\n'
            '- process: offset = None; для каждого обновления обновляйте offset = max(update_id + 1).\n'
            '- Нет message или text → continue.\n'
            '- chat_id, имя, `state = states.setdefault(chat_id, {})` → `send(chat_id, reply(...))`.\n'
            '- Верните offset.',
            'states.setdefault(chat_id, {}) — состояние пользователя.',
            'offset = max(update_id) + 1.'],
  'solution': 'def reply(text, name, state):\n'
              "    state['count'] = state.get('count', 0) + 1\n"
              "    if text == '/start':\n"
              "        return f'Привет, {name}!'\n"
              "    return f'Вы написали: {text}'\n"
              '\n'
              'def process(updates, states, send):\n'
              '    offset = None\n'
              '    for u in updates:\n'
              "        offset = u['update_id'] + 1 if offset is None else max(offset, u['update_id'] + 1)\n"
              "        msg = u.get('message')\n"
              "        if not msg or 'text' not in msg:\n"
              '            continue\n'
              "        chat_id = msg['chat']['id']\n"
              "        name = msg.get('from', {}).get('first_name', '')\n"
              '        state = states.setdefault(chat_id, {})\n'
              "        send(chat_id, reply(msg['text'], name, state))\n"
              '    return offset',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 'sent = []\n'
                       'ups = [\n'
                       " {'update_id': 10, 'message': {'chat': {'id': 1}, 'text': '/start', 'from': {'first_name': 'Аня'}}},\n"
                       " {'update_id': 11, 'message': {'chat': {'id': 2}, 'sticker': {}}},\n"
                       " {'update_id': 12, 'message': {'chat': {'id': 1}, 'text': 'урок', 'from': {'first_name': 'Аня'}}},\n"
                       ']\n'
                       'st = {}\n'
                       'assert process(ups, st, lambda c, t: sent.append((c, t))) == 13\n'
                       "assert sent == [(1, 'Привет, Аня!'), (1, 'Вы написали: урок')]\n"
                       "assert st[1]['count'] == 2 and 2 not in st",
             'hidden': False},
            {'stdin': '', 'expected': None, 'assert': 'assert process([], {}, print) is None', 'hidden': False}],
  'answer': None},
 {'id': 'l6_07_t5',
  'difficulty': 'medium',
  'kind': 'fix',
  'title': 'Токен в коде',
  'prompt': "Функция `api_url(method)` строит адрес Bot API, но токен записан прямо в коде. Перепишите: брать токен из `os.environ['BOT_TOKEN']`; "
            'если его нет — RuntimeError `Не задан BOT_TOKEN`.',
  'starter': "def api_url(method):\n    token = '123456:ABC-SECRET'\n    return f'https://api.telegram.org/bot{token}/{method}'",
  'hints': ["os.environ.get('BOT_TOKEN')"],
  'solution': 'import os\n'
              '\n'
              'def api_url(method):\n'
              "    token = os.environ.get('BOT_TOKEN')\n"
              '    if not token:\n'
              "        raise RuntimeError('Не задан BOT_TOKEN')\n"
              "    return f'https://api.telegram.org/bot{token}/{method}'",
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "import os\nos.environ['BOT_TOKEN'] = '123:ABC'\nassert api_url('getMe') == 'https://api.telegram.org/bot123:ABC/getMe'",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': 'import os\n'
                       "os.environ.pop('BOT_TOKEN', None)\n"
                       'try:\n'
                       "    api_url('getMe')\n"
                       '    assert False\n'
                       'except RuntimeError as e:\n'
                       "    assert str(e) == 'Не задан BOT_TOKEN'",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_07_t6',
  'difficulty': 'easy',
  'kind': 'write',
  'title': 'Клавиатура с кнопками',
  'prompt': 'Бот может показывать кнопки. Напишите `keyboard(rows)`: rows — список списков текстов кнопок; вернуть словарь reply_markup Telegram: '
            '`{"keyboard": [[{"text": ...}, ...], ...], "resize_keyboard": True}`.',
  'starter': '',
  'hints': ['Удобно использовать вложенный генератор списков.', "Каждая кнопка — словарь {'text': текст}."],
  'solution': 'def keyboard(rows):\n    return {"keyboard": [[{"text": t} for t in row] for row in rows], "resize_keyboard": True}',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "assert keyboard([['Да', 'Нет'], ['Помощь']]) == {'keyboard': [[{'text': 'Да'}, {'text': 'Нет'}], [{'text': 'Помощь'}]], "
                       "'resize_keyboard': True}",
             'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert keyboard([]) == {'keyboard': [], 'resize_keyboard': True}", 'hidden': True}],
  'answer': None},
 {'id': 'l6_07_t7',
  'difficulty': 'medium',
  'kind': 'complete',
  'title': 'Безопасный HTML',
  'prompt': 'Сообщения с parse_mode=HTML ломаются, если в тексте пользователя есть `<` или `&`. Допишите функцию, которая экранирует текст и '
            'выделяет имя жирным.\n'
            '\n'
            'Замените каждый `___` на нужный код.',
  'starter': 'import html\n'
             '\n'
             'def render(name, text):\n'
             '    return f"<___>{html.escape(name)}</b>: {html.___(text)}"\n'
             '\n'
             'print(render("Аня", "2 < 3 & 5 > 4"))',
  'hints': ['Экранирование делает html.escape.', 'Жирный текст в HTML-разметке Telegram — тег <b>.'],
  'solution': 'import html\n'
              '\n'
              'def render(name, text):\n'
              '    return f"<b>{html.escape(name)}</b>: {html.escape(text)}"\n'
              '\n'
              'print(render("Аня", "2 < 3 & 5 > 4"))',
  'explanation': '',
  'tests': [{'stdin': '', 'expected': '<b>Аня</b>: 2 &lt; 3 &amp; 5 &gt; 4', 'assert': None, 'hidden': False}],
  'answer': None},
 {'id': 'l6_07_t8',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Защита от спама',
  'prompt': 'Напишите класс `RateLimiter(limit, window)`: метод `allow(chat_id, now)` возвращает True, если за последние window секунд (не включая '
            'момент now - window) от этого чата было меньше limit сообщений, и учитывает текущее. Иначе — False (и сообщение не учитывается).',
  'starter': '',
  'hints': ['План (скользящее окно из теории):\n'
            '- `self.hits = defaultdict(deque)`.\n'
            '- allow: q = hits[chat_id]; пока q не пуст и `q[0] <= now - window` — popleft.\n'
            '- len(q) ≥ limit → False (текущее не записываем).\n'
            '- Иначе q.append(now) → True.',
            'Для каждого чата храните очередь времён сообщений (deque).',
            'Перед проверкой удалите из начала очереди всё, что старше now - window.'],
  'solution': 'from collections import defaultdict, deque\n'
              '\n'
              'class RateLimiter:\n'
              '    def __init__(self, limit, window):\n'
              '        self.limit = limit\n'
              '        self.window = window\n'
              '        self.hits = defaultdict(deque)\n'
              '\n'
              '    def allow(self, chat_id, now):\n'
              '        q = self.hits[chat_id]\n'
              '        while q and q[0] <= now - self.window:\n'
              '            q.popleft()\n'
              '        if len(q) >= self.limit:\n'
              '            return False\n'
              '        q.append(now)\n'
              '        return True',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 'r = RateLimiter(2, 10)\n'
                       'assert r.allow(1, 0) and r.allow(1, 1)\n'
                       'assert not r.allow(1, 5)\n'
                       'assert r.allow(2, 5)\n'
                       'assert r.allow(1, 10)\n'
                       'assert not r.allow(1, 10.5)\n'
                       'assert r.allow(1, 11)',
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "r = RateLimiter(1, 60)\nassert r.allow('a', 100)\nassert not r.allow('a', 159)\nassert r.allow('a', 160)",
             'hidden': True}],
  'answer': None},
 {'id': 'l6_08_t1',
  'difficulty': 'easy',
  'kind': 'write',
  'title': 'Валидация заметки',
  'prompt': 'Напишите `validate_note(body)`: body — строка JSON. Вернуть текст заметки (str, без пробелов по краям). Ошибки → ValueError: '
            'некорректный JSON — `Некорректный JSON`, нет поля text или оно не строка/пустое — `Поле text обязательно`, длина больше 500 — `Слишком '
            'длинная заметка`.',
  'starter': '',
  'hints': ['json.loads внутри try.', 'isinstance(text, str).'],
  'solution': 'import json\n'
              '\n'
              'def validate_note(body):\n'
              '    try:\n'
              '        data = json.loads(body)\n'
              '    except (json.JSONDecodeError, TypeError):\n'
              "        raise ValueError('Некорректный JSON')\n"
              "    text = data.get('text') if isinstance(data, dict) else None\n"
              '    if not isinstance(text, str) or not text.strip():\n'
              "        raise ValueError('Поле text обязательно')\n"
              '    if len(text) > 500:\n'
              "        raise ValueError('Слишком длинная заметка')\n"
              '    return text.strip()',
  'explanation': '',
  'tests': [{'stdin': '', 'expected': None, 'assert': 'assert validate_note(\'{"text": "  Привет  "}\') == \'Привет\'', 'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': 'def msg(b):\n'
                       '    try:\n'
                       '        validate_note(b)\n'
                       '    except ValueError as e:\n'
                       '        return str(e)\n'
                       "assert msg('{плохо') == 'Некорректный JSON'\n"
                       "assert msg('{}') == 'Поле text обязательно'\n"
                       'assert msg(\'{"text": 5}\') == \'Поле text обязательно\'\n'
                       'assert msg(\'{"text": "\' + \'а\' * 501 + \'"}\') == \'Слишком длинная заметка\'\n'
                       "assert msg('[1]') == 'Поле text обязательно'",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_08_t2',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Хранилище',
  'prompt': 'Класс `NoteStore`: `create(text)` → заметка `{"id": N, "text": text}` (id с 1, без повторов даже после удаления), `get(id)` → заметка '
            'или None, `all()` → список по возрастанию id, `delete(id)` → True/False.',
  'starter': '',
  'hints': ['Счётчик next_id не уменьшается при удалении.'],
  'solution': 'class NoteStore:\n'
              '    def __init__(self):\n'
              '        self.notes = {}\n'
              '        self.next_id = 1\n'
              '    def create(self, text):\n'
              "        note = {'id': self.next_id, 'text': text}\n"
              '        self.notes[self.next_id] = note\n'
              '        self.next_id += 1\n'
              '        return note\n'
              '    def get(self, id):\n'
              '        return self.notes.get(id)\n'
              '    def all(self):\n'
              '        return [self.notes[k] for k in sorted(self.notes)]\n'
              '    def delete(self, id):\n'
              '        return self.notes.pop(id, None) is not None',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 's = NoteStore()\n'
                       "a = s.create('A'); b = s.create('B')\n"
                       "assert a == {'id': 1, 'text': 'A'} and s.get(2) == b\n"
                       'assert s.delete(1) and not s.delete(1)\n'
                       "assert s.create('C')['id'] == 3\n"
                       "assert [n['id'] for n in s.all()] == [2, 3]\n"
                       'assert s.get(1) is None',
             'hidden': False}],
  'answer': None},
 {'id': 'l6_08_t3',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Маршрутизатор',
  'prompt': 'Напишите `route(store, method, path, body)` → (status, payload):\n'
            '- `GET /notes` → 200, список; `GET /notes/ID` → 200 или 404 `{"error": "Нет заметки"}`;\n'
            '- `POST /notes` → 201, созданная заметка; ошибка валидации → 400 `{"error": сообщение}`;\n'
            '- `DELETE /notes/ID` → 204, None или 404;\n'
            '- ID не число → 400 `{"error": "Неверный id"}`; другой путь → 404 `{"error": "Не найдено"}`; другой метод → 405 `{"error": "Метод не '
            'поддерживается"}`.\n'
            'Включите в решение NoteStore и validate_note (из прошлых задач).',
  'starter': '',
  'hints': ['План:\n'
            '- Включите validate_note и NoteStore из прошлых задач.\n'
            '- parts = путь без "/" по краям, split("/"); не "notes" или частей > 2 → 404 «Не найдено».\n'
            '- Без id: GET → 200 список; POST → в try 201 и create(validate_note(body)), except ValueError → 400; иначе 405.\n'
            '- С id: не isdigit → 400 «Неверный id»; GET → 200/404; DELETE → 204/404; иначе 405.',
            'Сначала разберите путь, потом метод.',
            'parts[1].isdigit() — проверка id.'],
  'solution': 'import json\n'
              '\n'
              'def validate_note(body):\n'
              '    try:\n'
              '        data = json.loads(body)\n'
              '    except (json.JSONDecodeError, TypeError):\n'
              "        raise ValueError('Некорректный JSON')\n"
              "    text = data.get('text') if isinstance(data, dict) else None\n"
              '    if not isinstance(text, str) or not text.strip():\n'
              "        raise ValueError('Поле text обязательно')\n"
              '    if len(text) > 500:\n'
              "        raise ValueError('Слишком длинная заметка')\n"
              '    return text.strip()\n'
              '\n'
              'class NoteStore:\n'
              '    def __init__(self):\n'
              '        self.notes, self.next_id = {}, 1\n'
              '    def create(self, text):\n'
              "        n = {'id': self.next_id, 'text': text}\n"
              '        self.notes[self.next_id] = n\n'
              '        self.next_id += 1\n'
              '        return n\n'
              '    def get(self, id):\n'
              '        return self.notes.get(id)\n'
              '    def all(self):\n'
              '        return [self.notes[k] for k in sorted(self.notes)]\n'
              '    def delete(self, id):\n'
              '        return self.notes.pop(id, None) is not None\n'
              '\n'
              'def route(store, method, path, body):\n'
              "    parts = path.strip('/').split('/')\n"
              "    if parts[0] != 'notes' or len(parts) > 2:\n"
              "        return 404, {'error': 'Не найдено'}\n"
              '    if len(parts) == 1:\n'
              "        if method == 'GET':\n"
              '            return 200, store.all()\n'
              "        if method == 'POST':\n"
              '            try:\n'
              '                return 201, store.create(validate_note(body))\n'
              '            except ValueError as e:\n'
              "                return 400, {'error': str(e)}\n"
              "        return 405, {'error': 'Метод не поддерживается'}\n"
              '    if not parts[1].isdigit():\n'
              "        return 400, {'error': 'Неверный id'}\n"
              '    nid = int(parts[1])\n'
              "    if method == 'GET':\n"
              '        n = store.get(nid)\n'
              "        return (200, n) if n else (404, {'error': 'Нет заметки'})\n"
              "    if method == 'DELETE':\n"
              "        return (204, None) if store.delete(nid) else (404, {'error': 'Нет заметки'})\n"
              "    return 405, {'error': 'Метод не поддерживается'}",
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 's = NoteStore()\n'
                       "assert route(s, 'GET', '/notes', None) == (200, [])\n"
                       'assert route(s, \'POST\', \'/notes\', \'{"text": "Урок"}\') == (201, {\'id\': 1, \'text\': \'Урок\'})\n'
                       "assert route(s, 'POST', '/notes', '{}') == (400, {'error': 'Поле text обязательно'})\n"
                       "assert route(s, 'GET', '/notes/1', None) == (200, {'id': 1, 'text': 'Урок'})\n"
                       "assert route(s, 'GET', '/notes/abc', None) == (400, {'error': 'Неверный id'})\n"
                       "assert route(s, 'DELETE', '/notes/1', None) == (204, None)\n"
                       "assert route(s, 'DELETE', '/notes/1', None) == (404, {'error': 'Нет заметки'})\n"
                       "assert route(s, 'GET', '/users', None) == (404, {'error': 'Не найдено'})\n"
                       "assert route(s, 'PUT', '/notes', None) == (405, {'error': 'Метод не поддерживается'})",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_08_t4',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Формирование ответа',
  'prompt': 'Напишите `build_response(status, payload)` → кортеж (строка статуса, заголовки-словарь, тело-байты). Строка статуса — `HTTP/1.1 201 '
            'Created` (используйте `http.HTTPStatus(status).phrase`). Для payload None тело пустое и без Content-Type; иначе JSON '
            '(ensure_ascii=False, UTF-8), заголовки `Content-Type: application/json; charset=utf-8` и `Content-Length`.',
  'starter': '',
  'hints': ["HTTPStatus(404).phrase == 'Not Found'.", 'Content-Length — длина в байтах, не в символах.'],
  'solution': 'import json\n'
              'from http import HTTPStatus\n'
              '\n'
              'def build_response(status, payload):\n'
              "    line = f'HTTP/1.1 {status} {HTTPStatus(status).phrase}'\n"
              '    if payload is None:\n'
              "        return line, {'Content-Length': '0'}, b''\n"
              "    body = json.dumps(payload, ensure_ascii=False).encode('utf-8')\n"
              "    return line, {'Content-Type': 'application/json; charset=utf-8', 'Content-Length': str(len(body))}, body",
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "l, h, b = build_response(201, {'id': 1, 'text': 'Ок'})\n"
                       "assert l == 'HTTP/1.1 201 Created'\n"
                       "assert h['Content-Type'] == 'application/json; charset=utf-8'\n"
                       'assert b == \'{"id": 1, "text": "Ок"}\'.encode() and h[\'Content-Length\'] == str(len(b))',
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "assert build_response(204, None) == ('HTTP/1.1 204 No Content', {'Content-Length': '0'}, b'')",
             'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert build_response(404, {'error': 'x'})[0] == 'HTTP/1.1 404 Not Found'", 'hidden': False}],
  'answer': None},
 {'id': 'l6_08_t5',
  'difficulty': 'easy',
  'kind': 'predict',
  'title': 'Коды статуса',
  'prompt': 'Что выведет этот код? Впишите вывод точно (каждая строка вывода — с новой строки).',
  'starter': 'from http import HTTPStatus\nfor code in (200, 201, 400, 404, 405):\n    print(code, HTTPStatus(code).phrase)',
  'hints': ['HTTPStatus знает стандартные фразы.'],
  'solution': 'from http import HTTPStatus\nfor code in (200, 201, 400, 404, 405):\n    print(code, HTTPStatus(code).phrase)',
  'explanation': 'Это стандартные названия кодов HTTP.',
  'tests': [{'stdin': '',
             'expected': '200 OK\n201 Created\n400 Bad Request\n404 Not Found\n405 Method Not Allowed',
             'assert': None,
             'hidden': False}],
  'answer': '200 OK\n201 Created\n400 Bad Request\n404 Not Found\n405 Method Not Allowed'},
 {'id': 'l6_08_t6',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Разбор пути',
  'prompt': 'Напишите `parse_path(path)` → (ресурс, id): `/notes` → (`notes`, None), `/notes/12` → (`notes`, 12), строка запроса после `?` '
            'игнорируется. Если id не целое число — ValueError `Неверный id`.',
  'starter': '',
  'hints': ["Сначала отрежьте всё после ?: path.split('?')[0].", "strip('/') и split('/') дадут части пути."],
  'solution': 'def parse_path(path):\n'
              '    parts = path.split("?")[0].strip("/").split("/")\n'
              '    resource = parts[0]\n'
              '    if len(parts) == 1:\n'
              '        return resource, None\n'
              '    if not parts[1].isdigit():\n'
              '        raise ValueError("Неверный id")\n'
              '    return resource, int(parts[1])',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "assert parse_path('/notes') == ('notes', None)\n"
                       "assert parse_path('/notes/12') == ('notes', 12)\n"
                       "assert parse_path('/notes/7?full=1') == ('notes', 7)",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "try:\n    parse_path('/notes/abc')\n    assert False\nexcept ValueError as e:\n    assert str(e) == 'Неверный id'",
             'hidden': True}],
  'answer': None},
 {'id': 'l6_08_t7',
  'difficulty': 'medium',
  'kind': 'complete',
  'title': 'Пагинация',
  'prompt': 'Большие списки отдают страницами. Допишите `paginate(items, page, size)` → словарь с элементами страницы (нумерация с 1) и общим числом '
            'страниц.\n'
            '\n'
            'Замените каждый `___` на нужный код.',
  'starter': 'import math\n'
             '\n'
             'def paginate(items, page, size):\n'
             '    start = (page - ___) * size\n'
             '    return {"items": items[start:start + ___], "pages": math.___(len(items) / size)}\n'
             '\n'
             'print(paginate(list(range(1, 8)), 2, 3))\n'
             'print(paginate([], 1, 10))',
  'hints': ['Первый элемент страницы page: (page - 1) * size.', 'Число страниц с округлением вверх: math.ceil.'],
  'solution': 'import math\n'
              '\n'
              'def paginate(items, page, size):\n'
              '    start = (page - 1) * size\n'
              '    return {"items": items[start:start + size], "pages": math.ceil(len(items) / size)}\n'
              '\n'
              'print(paginate(list(range(1, 8)), 2, 3))\n'
              'print(paginate([], 1, 10))',
  'explanation': '',
  'tests': [{'stdin': '', 'expected': "{'items': [4, 5, 6], 'pages': 3}\n{'items': [], 'pages': 0}", 'assert': None, 'hidden': False}],
  'answer': None},
 {'id': 'l6_08_t8',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Фильтры в запросе',
  'prompt': 'Напишите `filter_notes(notes, query)`: notes — список `{"id", "text"}`, query — строка запроса вида `q=python&limit=2`. Параметр `q` '
            'оставляет заметки, где текст содержит q без учёта регистра; `limit` — максимум результатов. Оба параметра необязательны. Используйте '
            'urllib.parse.parse_qs.',
  'starter': '',
  'hints': ['План: params = parse_qs(query) → "q" есть → оставить заметки, где `q.lower()` входит в text.lower() → "limit" есть → срез `[:int(...)]` '
            '→ вернуть.',
            "parse_qs('q=a&limit=2') вернёт {'q': ['a'], 'limit': ['2']} — значения в списках.",
            'Сначала фильтр по q, затем срез по limit.'],
  'solution': 'from urllib.parse import parse_qs\n'
              '\n'
              'def filter_notes(notes, query):\n'
              '    params = parse_qs(query)\n'
              '    result = notes\n'
              '    if "q" in params:\n'
              '        q = params["q"][0].lower()\n'
              '        result = [n for n in result if q in n["text"].lower()]\n'
              '    if "limit" in params:\n'
              '        result = result[: int(params["limit"][0])]\n'
              '    return result',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "ns = [{'id': 1, 'text': 'Учить Python'}, {'id': 2, 'text': 'Купить хлеб'}, {'id': 3, 'text': 'python и SQL'}]\n"
                       "assert filter_notes(ns, 'q=PYTHON') == [ns[0], ns[2]]\n"
                       "assert filter_notes(ns, 'limit=1') == [ns[0]]\n"
                       "assert filter_notes(ns, '') == ns",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "ns = [{'id': i, 'text': 'a'} for i in range(5)]\nassert [n['id'] for n in filter_notes(ns, 'q=a&limit=2')] == [0, 1]",
             'hidden': True}],
  'answer': None},
 {'id': 'l6_09_t1',
  'difficulty': 'easy',
  'kind': 'write',
  'title': 'Серия дней',
  'prompt': 'Напишите `streak(days, today)`: days — список строк ISO-дат (могут повторяться, в любом порядке), today — строка. Верните текущую '
            'серию, как в примере.',
  'starter': '',
  'hints': ['date.fromisoformat', 'Множество убирает повторы.'],
  'solution': 'from datetime import date, timedelta\n'
              '\n'
              'def streak(days, today):\n'
              '    marked = {date.fromisoformat(d) for d in days}\n'
              '    t = date.fromisoformat(today)\n'
              '    d = t if t in marked else t - timedelta(days=1)\n'
              '    count = 0\n'
              '    while d in marked:\n'
              '        count += 1\n'
              '        d -= timedelta(days=1)\n'
              '    return count',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "assert streak(['2026-11-28', '2026-11-29', '2026-11-30'], '2026-11-30') == 3",
             'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert streak(['2026-11-29', '2026-11-28'], '2026-11-30') == 2", 'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "assert streak(['2026-11-27'], '2026-11-30') == 0 and streak([], '2026-11-30') == 0",
             'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert streak(['2026-02-28', '2026-03-01'], '2026-03-01') == 2", 'hidden': False},
            {'stdin': '', 'expected': None, 'assert': "assert streak(['2026-11-30', '2026-11-30'], '2026-11-30') == 1", 'hidden': True}],
  'answer': None},
 {'id': 'l6_09_t2',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Репозиторий',
  'prompt': 'Класс `Repo(conn)` создаёт таблицы (как в примере) и содержит методы:\n'
            '`add_user(name, token_hash)` → id; `user_by_token_hash(h)` → id или None; `add_habit(user_id, title)` → id; `habit_owner(habit_id)` → '
            'user_id или None; `add_check(habit_id, day)` → True, если добавлено, False, если уже было (ловите sqlite3.IntegrityError); '
            '`check_days(habit_id)` → список дней по возрастанию.',
  'starter': '',
  'hints': ['executescript выполняет несколько команд.', 'Повторная вставка первичного ключа вызывает sqlite3.IntegrityError.'],
  'solution': 'import sqlite3\n'
              '\n'
              'class Repo:\n'
              '    def __init__(self, conn):\n'
              '        self.c = conn\n'
              "        self.c.executescript('''\n"
              '        CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, token_hash TEXT UNIQUE);\n'
              '        CREATE TABLE IF NOT EXISTS habits (id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id), title TEXT NOT NULL);\n'
              '        CREATE TABLE IF NOT EXISTS checks (habit_id INTEGER REFERENCES habits(id), day TEXT, PRIMARY KEY (habit_id, day));\n'
              "        ''')\n"
              '    def add_user(self, name, token_hash):\n'
              '        with self.c:\n'
              "            return self.c.execute('INSERT INTO users (name, token_hash) VALUES (?, ?)', (name, token_hash)).lastrowid\n"
              '    def user_by_token_hash(self, h):\n'
              "        r = self.c.execute('SELECT id FROM users WHERE token_hash = ?', (h,)).fetchone()\n"
              '        return r[0] if r else None\n'
              '    def add_habit(self, user_id, title):\n'
              '        with self.c:\n'
              "            return self.c.execute('INSERT INTO habits (user_id, title) VALUES (?, ?)', (user_id, title)).lastrowid\n"
              '    def habit_owner(self, habit_id):\n'
              "        r = self.c.execute('SELECT user_id FROM habits WHERE id = ?', (habit_id,)).fetchone()\n"
              '        return r[0] if r else None\n'
              '    def add_check(self, habit_id, day):\n'
              '        try:\n'
              '            with self.c:\n'
              "                self.c.execute('INSERT INTO checks VALUES (?, ?)', (habit_id, day))\n"
              '            return True\n'
              '        except sqlite3.IntegrityError:\n'
              '            return False\n'
              '    def check_days(self, habit_id):\n'
              "        return [r[0] for r in self.c.execute('SELECT day FROM checks WHERE habit_id = ? ORDER BY day', (habit_id,))]",
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 'import sqlite3\n'
                       "r = Repo(sqlite3.connect(':memory:'))\n"
                       "u = r.add_user('Аня', 'h1')\n"
                       "assert r.user_by_token_hash('h1') == u and r.user_by_token_hash('x') is None\n"
                       "hb = r.add_habit(u, 'Python 30 минут')\n"
                       'assert r.habit_owner(hb) == u and r.habit_owner(99) is None\n'
                       "assert r.add_check(hb, '2026-11-30') is True\n"
                       "assert r.add_check(hb, '2026-11-30') is False\n"
                       "r.add_check(hb, '2026-11-29')\n"
                       "assert r.check_days(hb) == ['2026-11-29', '2026-11-30']",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_09_t3',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Сервис с авторизацией',
  'prompt': 'Класс `HabitService(repo)` (repo — объект с методами из прошлой задачи; включите Repo в решение):\n'
            '- `register(name)` → токен (`secrets.token_hex(16)`), в репозитории — sha256-хеш;\n'
            '- `auth(token)` → user_id или PermissionError `Неверный токен`;\n'
            '- `create_habit(token, title)` → id (пустое название — ValueError);\n'
            '- `check(token, habit_id, day)` → `{"added": bool, "streak": N}`; чужая или несуществующая привычка — PermissionError `Нет доступа`.\n'
            'Используйте streak из первой задачи.',
  'starter': '',
  'hints': ['План:\n'
            '- Включите Repo и функцию streak.\n'
            '- Помощник: хеш = sha256(token.encode()).hexdigest().\n'
            '- register: token_hex(16), сохранить хеш, вернуть токен.\n'
            '- auth: найти user_id по хешу, иначе PermissionError.\n'
            '- create_habit: auth → пустое название → ValueError → add_habit.\n'
            '- check: auth → владелец не совпал → PermissionError("Нет доступа") → add_check → {"added": …, "streak": streak(дни, day)}.',
            'Хеш: hashlib.sha256(token.encode()).hexdigest().',
            'Проверка владельца: repo.habit_owner(habit_id) == uid.'],
  'solution': 'import sqlite3, secrets, hashlib\n'
              'from datetime import date, timedelta\n'
              '\n'
              'class Repo:\n'
              '    def __init__(self, conn):\n'
              '        self.c = conn\n'
              "        self.c.executescript('''\n"
              '        CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, token_hash TEXT UNIQUE);\n'
              '        CREATE TABLE habits (id INTEGER PRIMARY KEY, user_id INTEGER, title TEXT NOT NULL);\n'
              '        CREATE TABLE checks (habit_id INTEGER, day TEXT, PRIMARY KEY (habit_id, day));\n'
              "        ''')\n"
              '    def add_user(self, name, h):\n'
              "        return self.c.execute('INSERT INTO users (name, token_hash) VALUES (?, ?)', (name, h)).lastrowid\n"
              '    def user_by_token_hash(self, h):\n'
              "        r = self.c.execute('SELECT id FROM users WHERE token_hash = ?', (h,)).fetchone()\n"
              '        return r[0] if r else None\n'
              '    def add_habit(self, uid, title):\n'
              "        return self.c.execute('INSERT INTO habits (user_id, title) VALUES (?, ?)', (uid, title)).lastrowid\n"
              '    def habit_owner(self, hid):\n'
              "        r = self.c.execute('SELECT user_id FROM habits WHERE id = ?', (hid,)).fetchone()\n"
              '        return r[0] if r else None\n'
              '    def add_check(self, hid, day):\n'
              '        try:\n'
              "            self.c.execute('INSERT INTO checks VALUES (?, ?)', (hid, day))\n"
              '            return True\n'
              '        except sqlite3.IntegrityError:\n'
              '            return False\n'
              '    def check_days(self, hid):\n'
              "        return [r[0] for r in self.c.execute('SELECT day FROM checks WHERE habit_id = ? ORDER BY day', (hid,))]\n"
              '\n'
              'def streak(days, today):\n'
              '    marked = {date.fromisoformat(d) for d in days}\n'
              '    t = date.fromisoformat(today)\n'
              '    d = t if t in marked else t - timedelta(days=1)\n'
              '    n = 0\n'
              '    while d in marked:\n'
              '        n += 1\n'
              '        d -= timedelta(days=1)\n'
              '    return n\n'
              '\n'
              'def _h(token):\n'
              '    return hashlib.sha256(token.encode()).hexdigest()\n'
              '\n'
              'class HabitService:\n'
              '    def __init__(self, repo):\n'
              '        self.repo = repo\n'
              '    def register(self, name):\n'
              '        token = secrets.token_hex(16)\n'
              '        self.repo.add_user(name, _h(token))\n'
              '        return token\n'
              '    def auth(self, token):\n'
              "        uid = self.repo.user_by_token_hash(_h(token or ''))\n"
              '        if uid is None:\n'
              "            raise PermissionError('Неверный токен')\n"
              '        return uid\n'
              '    def create_habit(self, token, title):\n'
              '        uid = self.auth(token)\n'
              '        if not title or not title.strip():\n'
              "            raise ValueError('Пустое название')\n"
              '        return self.repo.add_habit(uid, title.strip())\n'
              '    def check(self, token, habit_id, day):\n'
              '        uid = self.auth(token)\n'
              '        if self.repo.habit_owner(habit_id) != uid:\n'
              "            raise PermissionError('Нет доступа')\n"
              '        added = self.repo.add_check(habit_id, day)\n'
              "        return {'added': added, 'streak': streak(self.repo.check_days(habit_id), day)}",
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 'import sqlite3\n'
                       "repo = Repo(sqlite3.connect(':memory:'))\n"
                       's = HabitService(repo)\n'
                       "t1 = s.register('Аня'); t2 = s.register('Ян')\n"
                       'assert len(t1) == 32 and t1 != t2\n'
                       "assert repo.user_by_token_hash(t1) is None, 'В БД должен храниться хеш, а не токен'\n"
                       "h = s.create_habit(t1, 'Python')\n"
                       "assert s.check(t1, h, '2026-11-29') == {'added': True, 'streak': 1}\n"
                       "assert s.check(t1, h, '2026-11-30') == {'added': True, 'streak': 2}\n"
                       "assert s.check(t1, h, '2026-11-30') == {'added': False, 'streak': 2}",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': 'import sqlite3\n'
                       "s = HabitService(Repo(sqlite3.connect(':memory:')))\n"
                       "t1 = s.register('A'); t2 = s.register('B')\n"
                       "h = s.create_habit(t1, 'X')\n"
                       "for call, exc in ((lambda: s.check(t2, h, '2026-11-30'), PermissionError), (lambda: s.auth('fake'), PermissionError), "
                       "(lambda: s.create_habit(t1, '  '), ValueError), (lambda: s.check(t1, 999, '2026-11-30'), PermissionError)):\n"
                       '    try:\n'
                       '        call(); assert False\n'
                       '    except exc:\n'
                       '        pass',
             'hidden': False}],
  'answer': None},
 {'id': 'l6_09_t4',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Токен из заголовка',
  'prompt': 'Напишите `bearer_token(headers)`: headers — словарь (ключи в любом регистре). Вернуть токен из `Authorization: Bearer <токен>` или '
            'None, если заголовка нет или схема не Bearer.',
  'starter': '',
  'hints': ['Сравнивайте имя заголовка через lower().', "partition(' ') отделит схему от токена."],
  'solution': 'def bearer_token(headers):\n'
              '    for k, v in headers.items():\n'
              "        if k.lower() == 'authorization':\n"
              "            scheme, _, token = v.strip().partition(' ')\n"
              "            if scheme.lower() == 'bearer' and token.strip():\n"
              '                return token.strip()\n'
              '    return None',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "assert bearer_token({'Authorization': 'Bearer abc123'}) == 'abc123'\n"
                       "assert bearer_token({'authorization': 'bearer  xyz '}) == 'xyz'\n"
                       "assert bearer_token({'Authorization': 'Basic Zm9v'}) is None\n"
                       'assert bearer_token({}) is None\n'
                       "assert bearer_token({'Authorization': 'Bearer'}) is None",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_09_t5',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Статистика за неделю',
  'prompt': 'Напишите `week_stats(days, today)` → словарь: `done` — сколько из последних 7 дней (включая today) отмечены, `percent` — целый процент '
            'от 7, `calendar` — строка из 7 символов от самого раннего дня к сегодняшнему: `■` — отмечен, `□` — нет.',
  'starter': '',
  'hints': ['План: множество дат → список 7 дней от раннего к сегодня (`range(6, -1, -1)`) → строка из ■/□ → done = количество ■ → percent = done * '
            '100 // 7.',
            'Дни недели: today - timedelta(days=i) для i от 6 до 0.'],
  'solution': 'from datetime import date, timedelta\n'
              '\n'
              'def week_stats(days, today):\n'
              '    marked = {date.fromisoformat(d) for d in days}\n'
              '    t = date.fromisoformat(today)\n'
              '    week = [t - timedelta(days=i) for i in range(6, -1, -1)]\n'
              "    cal = ''.join('■' if d in marked else '□' for d in week)\n"
              "    done = cal.count('■')\n"
              "    return {'done': done, 'percent': done * 100 // 7, 'calendar': cal}",
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "r = week_stats(['2026-11-30', '2026-11-28', '2026-11-24', '2026-11-20'], '2026-11-30')\n"
                       "assert r == {'done': 3, 'percent': 42, 'calendar': '■□□□■□■'}, r",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "assert week_stats([], '2026-01-01') == {'done': 0, 'percent': 0, 'calendar': '□□□□□□□'}",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_09_t6',
  'difficulty': 'easy',
  'kind': 'complete',
  'title': 'Хранить хеш, а не токен',
  'prompt': 'В базе хранят не сам токен, а его хеш: при утечке базы токены не раскрываются. Допишите функцию.\n'
            '\n'
            'Замените каждый `___` на нужный код.',
  'starter': 'import hashlib\n'
             '\n'
             'def hash_token(token):\n'
             '    return hashlib.___(token.___("utf-8")).hexdigest()\n'
             '\n'
             'h = hash_token("abc")\n'
             'print(len(h))\n'
             'print(h[:16])',
  'hints': ['Нужен алгоритм sha256 из hashlib.', "Строку перед хешированием превращают в байты: encode('utf-8')."],
  'solution': 'import hashlib\n'
              '\n'
              'def hash_token(token):\n'
              '    return hashlib.sha256(token.encode("utf-8")).hexdigest()\n'
              '\n'
              'h = hash_token("abc")\n'
              'print(len(h))\n'
              'print(h[:16])',
  'explanation': '',
  'tests': [{'stdin': '', 'expected': '64\nba7816bf8f01cfea', 'assert': None, 'hidden': False}],
  'answer': None},
 {'id': 'l6_09_t7',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Проверка названия привычки',
  'prompt': 'Напишите `clean_title(title)`: убрать пробелы по краям и схлопнуть повторяющиеся пробелы внутри. Пустое название — ValueError `Название '
            'не может быть пустым`, длиннее 40 символов — ValueError `Слишком длинное название`.',
  'starter': '',
  'hints': ["' '.join(title.split()) убирает лишние пробелы везде.", 'Проверяйте длину уже очищенной строки.'],
  'solution': 'def clean_title(title):\n'
              '    t = " ".join(title.split())\n'
              '    if not t:\n'
              '        raise ValueError("Название не может быть пустым")\n'
              '    if len(t) > 40:\n'
              '        raise ValueError("Слишком длинное название")\n'
              '    return t',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "assert clean_title('  Читать   20 минут ') == 'Читать 20 минут'\n"
                       'try:\n'
                       "    clean_title('   ')\n"
                       '    assert False\n'
                       'except ValueError as e:\n'
                       "    assert str(e) == 'Название не может быть пустым'",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': 'try:\n'
                       "    clean_title('я' * 41)\n"
                       '    assert False\n'
                       'except ValueError as e:\n'
                       "    assert str(e) == 'Слишком длинное название'\n"
                       "assert clean_title('я' * 40) == 'я' * 40",
             'hidden': True}],
  'answer': None},
 {'id': 'l6_09_t8',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Лучшая серия',
  'prompt': 'Напишите `best_streak(days)`: days — список строк ISO-дат (могут повторяться, в любом порядке). Верните длину самой длинной серии '
            'подряд идущих дней.',
  'starter': '',
  'hints': ['План (таблица из теории): sorted(set дат) → для каждой: разница с предыдущей ровно 1 день → cur + 1, иначе 1 → best = max → вернуть '
            'best (для пустого — 0).',
            'Уберите повторы множеством и отсортируйте даты.',
            'Разница соседних дат (d - prev).days == 1 продолжает серию.'],
  'solution': 'from datetime import date\n'
              '\n'
              'def best_streak(days):\n'
              '    ds = sorted({date.fromisoformat(d) for d in days})\n'
              '    best = cur = 0\n'
              '    prev = None\n'
              '    for d in ds:\n'
              '        cur = cur + 1 if prev is not None and (d - prev).days == 1 else 1\n'
              '        best = max(best, cur)\n'
              '        prev = d\n'
              '    return best',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "assert best_streak(['2026-11-01', '2026-11-02', '2026-11-04', '2026-11-05', '2026-11-06', '2026-11-02']) == 3\n"
                       'assert best_streak([]) == 0',
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "assert best_streak(['2026-12-31', '2027-01-01']) == 2\nassert best_streak(['2026-02-28', '2026-03-01']) == 2",
             'hidden': True}],
  'answer': None},
 {'id': 'l6_10_t1',
  'difficulty': 'easy',
  'kind': 'write',
  'title': 'Модель книги',
  'prompt': 'Создайте класс `Book(title, author, pages, read_pages=0)` с методами `progress()` → целый процент прочитанного и `read(n)` (увеличивает '
            'read_pages, но не больше pages; n < 0 — ValueError).',
  'starter': '',
  'hints': ['min(self.pages, ...) не даст выйти за пределы.'],
  'solution': 'class Book:\n'
              '    def __init__(self, title, author, pages, read_pages=0):\n'
              '        self.title, self.author, self.pages, self.read_pages = title, author, pages, read_pages\n'
              '    def progress(self):\n'
              '        return self.read_pages * 100 // self.pages if self.pages else 0\n'
              '    def read(self, n):\n'
              '        if n < 0:\n'
              "            raise ValueError('Отрицательное число страниц')\n"
              '        self.read_pages = min(self.pages, self.read_pages + n)',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "b = Book('Изучаем Python', 'М. Лутц', 400)\n"
                       'b.read(100)\n'
                       'assert b.progress() == 25\n'
                       'b.read(1000)\n'
                       'assert b.read_pages == 400 and b.progress() == 100\n'
                       'try:\n'
                       '    b.read(-1); assert False\n'
                       'except ValueError:\n'
                       '    pass',
             'hidden': False}],
  'answer': None},
 {'id': 'l6_10_t2',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Библиотека и поиск',
  'prompt': 'Класс `Library`: `add(book)`, `find(query)` → книги, где query (без учёта регистра) входит в название или автора, `reading()` → книги с '
            'прогрессом от 1 до 99%, `finished()` → 100%. Книги возвращайте в порядке добавления. Включите класс Book.',
  'starter': '',
  'hints': ['Поиск без учёта регистра: lower() у обеих строк.'],
  'solution': 'class Book:\n'
              '    def __init__(self, title, author, pages, read_pages=0):\n'
              '        self.title, self.author, self.pages, self.read_pages = title, author, pages, read_pages\n'
              '    def progress(self):\n'
              '        return self.read_pages * 100 // self.pages if self.pages else 0\n'
              '\n'
              'class Library:\n'
              '    def __init__(self):\n'
              '        self.books = []\n'
              '    def add(self, book):\n'
              '        self.books.append(book)\n'
              '    def find(self, query):\n'
              '        q = query.lower()\n'
              '        return [b for b in self.books if q in b.title.lower() or q in b.author.lower()]\n'
              '    def reading(self):\n'
              '        return [b for b in self.books if 0 < b.progress() < 100]\n'
              '    def finished(self):\n'
              '        return [b for b in self.books if b.progress() == 100]',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 'lib = Library()\n'
                       "lib.add(Book('Python Crash Course', 'Эрик Мэтиз', 500, 100))\n"
                       "lib.add(Book('Чистый код', 'Роберт Мартин', 400, 400))\n"
                       "lib.add(Book('Грокаем алгоритмы', 'А. Бхаргава', 250))\n"
                       "assert [b.title for b in lib.find('PYTHON')] == ['Python Crash Course']\n"
                       "assert [b.title for b in lib.find('мартин')] == ['Чистый код']\n"
                       "assert [b.title for b in lib.reading()] == ['Python Crash Course']\n"
                       "assert [b.title for b in lib.finished()] == ['Чистый код']",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_10_t3',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Сохранение',
  'prompt': 'Напишите `save_library(books, path)` и `load_library(path)`: книги (объекты Book) ↔ JSON-список словарей. Повреждённый или '
            'отсутствующий файл → пустой список. Включите класс Book.',
  'starter': '',
  'hints': ['vars(obj) — словарь атрибутов объекта.', 'Book(**d) — распаковка словаря в аргументы.'],
  'solution': 'import json\n'
              '\n'
              'class Book:\n'
              '    def __init__(self, title, author, pages, read_pages=0):\n'
              '        self.title, self.author, self.pages, self.read_pages = title, author, pages, read_pages\n'
              '\n'
              'def save_library(books, path):\n'
              "    with open(path, 'w', encoding='utf-8') as f:\n"
              '        json.dump([vars(b) for b in books], f, ensure_ascii=False)\n'
              '\n'
              'def load_library(path):\n'
              '    try:\n'
              "        with open(path, encoding='utf-8') as f:\n"
              '            return [Book(**d) for d in json.load(f)]\n'
              '    except (OSError, ValueError, TypeError):\n'
              '        return []',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "save_library([Book('A', 'B', 10, 5)], 'lib.json')\n"
                       "bs = load_library('lib.json')\n"
                       "assert len(bs) == 1 and (bs[0].title, bs[0].author, bs[0].pages, bs[0].read_pages) == ('A', 'B', 10, 5)",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': 'open(\'bad.json\', \'w\').write(\'[{"x": 1}]\')\n'
                       "assert load_library('bad.json') == []\n"
                       "assert load_library('no.json') == []",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_10_t4',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Цель чтения',
  'prompt': 'Напишите `reading_plan(pages_left, days_left, pages_per_day_now)` → словарь:\n'
            '`need_per_day` — сколько страниц в день нужно (округление вверх), `on_track` — успевает ли при текущем темпе (True/False), '
            '`finish_in_days` — за сколько дней дочитает при текущем темпе (округление вверх; при темпе 0 — None).\n'
            'Если days_left <= 0 — ValueError.',
  'starter': '',
  'hints': ['План: days_left ≤ 0 → ValueError → need = ceil(pages_left / days_left) → finish = ceil(pages_left / темп), если темп > 0, иначе None → '
            'on_track = темп ≥ need → словарь.',
            'math.ceil — округление вверх.'],
  'solution': 'import math\n'
              '\n'
              'def reading_plan(pages_left, days_left, pages_per_day_now):\n'
              '    if days_left <= 0:\n'
              "        raise ValueError('Срок уже прошёл')\n"
              '    need = math.ceil(pages_left / days_left)\n'
              '    finish = math.ceil(pages_left / pages_per_day_now) if pages_per_day_now > 0 else None\n'
              "    return {'need_per_day': need, 'on_track': pages_per_day_now >= need, 'finish_in_days': finish}",
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "assert reading_plan(300, 10, 25) == {'need_per_day': 30, 'on_track': False, 'finish_in_days': 12}",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "assert reading_plan(100, 7, 20) == {'need_per_day': 15, 'on_track': True, 'finish_in_days': 5}",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': "assert reading_plan(50, 5, 0) == {'need_per_day': 10, 'on_track': False, 'finish_in_days': None}",
             'hidden': False},
            {'stdin': '',
             'expected': None,
             'assert': 'try:\n    reading_plan(1, 0, 1); assert False\nexcept ValueError:\n    pass',
             'hidden': False}],
  'answer': None},
 {'id': 'l6_10_t5',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Тесты к своему коду',
  'prompt': 'Напишите функцию `slugify(title)` (строка → нижний регистр, всё кроме латинских букв, цифр и кириллицы заменяется на `-`, повторные `-` '
            'схлопываются, по краям `-` убираются) и класс `TestSlugify(unittest.TestCase)` минимум с 5 тестами, включая граничные случаи (пустая '
            'строка, только символы).',
  'starter': '',
  'hints': ['План: slugify — re.sub из теории и strip("-") → TestSlugify(unittest.TestCase) с 5+ методами test_…: обычная фраза, кириллица, '
            'повторные символы, края, пустая строка, только символы.',
            "re.sub(r'[^a-z0-9а-яё]+', '-', ...)",
            "strip('-') убирает дефисы по краям."],
  'solution': 'import re\n'
              'import unittest\n'
              '\n'
              'def slugify(title):\n'
              "    s = re.sub(r'[^a-z0-9а-яё]+', '-', title.lower())\n"
              "    return s.strip('-')\n"
              '\n'
              'class TestSlugify(unittest.TestCase):\n'
              '    def test_simple(self):\n'
              "        self.assertEqual(slugify('Hello World'), 'hello-world')\n"
              '    def test_russian(self):\n'
              "        self.assertEqual(slugify('Мой Проект'), 'мой-проект')\n"
              '    def test_symbols(self):\n'
              "        self.assertEqual(slugify('a!!!b'), 'a-b')\n"
              '    def test_edges(self):\n'
              "        self.assertEqual(slugify('  --x--  '), 'x')\n"
              '    def test_empty(self):\n'
              "        self.assertEqual(slugify(''), '')\n"
              '    def test_only_symbols(self):\n'
              "        self.assertEqual(slugify('!!!'), '')",
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': 'import unittest, io\n'
                       'suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestSlugify)\n'
                       "assert suite.countTestCases() >= 5, 'Нужно минимум 5 тестов'\n"
                       "assert unittest.TextTestRunner(stream=io.StringIO()).run(suite).wasSuccessful(), 'Ваши тесты должны проходить'\n"
                       "assert slugify('Python Academy: финал!') == 'python-academy-финал'\n"
                       "assert slugify('') == '' and slugify('???') == ''",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_10_t6',
  'difficulty': 'medium',
  'kind': 'write',
  'title': 'Статистика чтения',
  'prompt': 'Книги — словари `{"title", "pages", "read"}`. Напишите `stats(books)` → словарь: `read` — всего прочитано страниц, `finished` — сколько '
            'книг дочитано, `avg` — средний процент прочитанного (целое число, округление вниз; для пустого списка 0).',
  'starter': '',
  'hints': ['Процент одной книги: read * 100 // pages.', 'Средний процент — сумма процентов, делённая на число книг.'],
  'solution': 'def stats(books):\n'
              '    if not books:\n'
              '        return {"read": 0, "finished": 0, "avg": 0}\n'
              '    read = sum(b["read"] for b in books)\n'
              '    finished = sum(1 for b in books if b["read"] >= b["pages"])\n'
              '    avg = sum(b["read"] * 100 // b["pages"] for b in books) // len(books)\n'
              '    return {"read": read, "finished": finished, "avg": avg}',
  'explanation': '',
  'tests': [{'stdin': '',
             'expected': None,
             'assert': "bs = [{'title': 'A', 'pages': 100, 'read': 100}, {'title': 'B', 'pages': 200, 'read': 50}]\n"
                       "assert stats(bs) == {'read': 150, 'finished': 1, 'avg': 62}\n"
                       "assert stats([]) == {'read': 0, 'finished': 0, 'avg': 0}",
             'hidden': False}],
  'answer': None},
 {'id': 'l6_10_t7',
  'difficulty': 'medium',
  'kind': 'complete',
  'title': 'Меню команд',
  'prompt': 'Вместо длинной цепочки if удобно хранить команды в словаре. Допишите диспетчер команд.\n\nЗамените каждый `___` на нужный код.',
  'starter': 'def cmd_help():\n'
             '    return "Команды: помощь, привет"\n'
             '\n'
             'def cmd_hello():\n'
             '    return "Привет!"\n'
             '\n'
             'COMMANDS = {"помощь": cmd_help, "привет": ___}\n'
             '\n'
             'for line in ["привет", "помощь", "пока"]:\n'
             '    handler = COMMANDS.___(line)\n'
             '    print(handler() if handler else "Неизвестная команда")',
  'hints': ['Функцию достаёт COMMANDS.get(line) — для неизвестной команды это None.', 'Чтобы получить ответ, функцию нужно вызвать: handler().'],
  'solution': 'def cmd_help():\n'
              '    return "Команды: помощь, привет"\n'
              '\n'
              'def cmd_hello():\n'
              '    return "Привет!"\n'
              '\n'
              'COMMANDS = {"помощь": cmd_help, "привет": cmd_hello}\n'
              '\n'
              'for line in ["привет", "помощь", "пока"]:\n'
              '    handler = COMMANDS.get(line)\n'
              '    print(handler() if handler else "Неизвестная команда")',
  'explanation': '',
  'tests': [{'stdin': '', 'expected': 'Привет!\nКоманды: помощь, привет\nНеизвестная команда', 'assert': None, 'hidden': False}],
  'answer': None},
 {'id': 'l6_10_t8',
  'difficulty': 'hard',
  'kind': 'practical',
  'title': 'Собираем всё вместе',
  'prompt': 'Напишите программу-трекер чтения. Она читает команды до строки `выход`:\n'
            '- `добавить Название;Страниц` → `Добавлена: Название`\n'
            '- `прочитать Название;N` → добавить N прочитанных страниц (не больше, чем есть в книге) и вывести `Название — P%`; если книги нет — '
            '`Нет книги: Название`\n'
            '- `список` → по строке `Название — P%` для каждой книги в порядке добавления (или `Список пуст`)\n'
            '- иначе → `Неизвестная команда`\n'
            'После `выход` выведите `Пока!`. P — целый процент, округление вниз.',
  'starter': '',
  'hints': ['План (как пример выше, только с вводом):\n'
            '- Словарь books: название → {"pages", "read"}.\n'
            '- Цикл: строка → «выход» → «Пока!» и break → `cmd, _, arg = line.partition(" ")`.\n'
            '- добавить: split(";") → сохранить → «Добавлена: …».\n'
            '- прочитать: нет книги → «Нет книги: …»; иначе min(...) и «Название — P%».\n'
            '- список: пусто → «Список пуст»; иначе строки в порядке добавления. Остальное → «Неизвестная команда».',
            "Команду от аргументов отделяет line.partition(' ').",
            "Аргументы разделены ';' — используйте split(';').",
            'Прочитанное ограничьте сверху: min(pages, read + n).'],
  'solution': 'books = {}\n'
              '\n'
              'def percent(name):\n'
              '    b = books[name]\n'
              '    return b["read"] * 100 // b["pages"]\n'
              '\n'
              'while True:\n'
              '    line = input().strip()\n'
              '    if line == "выход":\n'
              '        print("Пока!")\n'
              '        break\n'
              '    cmd, _, arg = line.partition(" ")\n'
              '    if cmd == "добавить":\n'
              '        name, pages = arg.split(";")\n'
              '        books[name] = {"pages": int(pages), "read": 0}\n'
              '        print("Добавлена:", name)\n'
              '    elif cmd == "прочитать":\n'
              '        name, n = arg.split(";")\n'
              '        if name not in books:\n'
              '            print("Нет книги:", name)\n'
              '            continue\n'
              '        b = books[name]\n'
              '        b["read"] = min(b["pages"], b["read"] + int(n))\n'
              '        print(f"{name} — {percent(name)}%")\n'
              '    elif line == "список":\n'
              '        if not books:\n'
              '            print("Список пуст")\n'
              '        for name in books:\n'
              '            print(f"{name} — {percent(name)}%")\n'
              '    else:\n'
              '        print("Неизвестная команда")',
  'explanation': '',
  'tests': [{'stdin': 'список\nдобавить Дюна;400\nпрочитать Дюна;100\nпрочитать Мастер;5\nпрочитать Дюна;500\nсписок\nпривет\nвыход',
             'expected': 'Список пуст\nДобавлена: Дюна\nДюна — 25%\nНет книги: Мастер\nДюна — 100%\nДюна — 100%\nНеизвестная команда\nПока!',
             'assert': None,
             'hidden': False},
            {'stdin': 'добавить A;3\nдобавить B;10\nпрочитать A;1\nсписок\nвыход',
             'expected': 'Добавлена: A\nДобавлена: B\nA — 33%\nA — 33%\nB — 0%\nПока!',
             'assert': None,
             'hidden': True}],
  'answer': None}]

TASKS = {t["id"]: t for t in _TASKS}

QUIZ = {'l6_01': [{'type': 'choice',
            'question': 'Зачем словарь операций вместо цепочки if?',
            'code': None,
            'options': ['Это быстрее печатать', 'Новую операцию легко добавить одной строкой', 'Без него не работает'],
            'correct': 1,
            'answer': None,
            'explanation': 'Код становится расширяемым.'},
           {'type': 'choice',
            'question': "Что вернёт calculate(*('2', '+')) при def calculate(a, op, b)?",
            'code': None,
            'options': ['Ошибку TypeError — не хватает аргумента', '2+', 'None'],
            'correct': 0,
            'answer': None,
            'explanation': 'Распаковка передала только два аргумента.'},
           {'type': 'choice',
            'question': 'Как обработать деление на ноль удобнее для пользователя?',
            'code': None,
            'options': ['Дать программе упасть', 'Поймать и вывести понятное сообщение', 'Вернуть 0'],
            'correct': 1,
            'answer': None,
            'explanation': 'Понятная ошибка лучше падения.'},
           {'type': 'text',
            'question': 'Что выведет код?',
            'code': 'import operator\nprint(operator.truediv(7, 2))',
            'options': [],
            'correct': -1,
            'answer': '3.5',
            'explanation': 'operator.truediv — обычное деление.',
            'verify': True}],
 'l6_02': [{'type': 'choice',
            'question': 'Какой модуль использовать для паролей?',
            'code': None,
            'options': ['random', 'secrets', 'math'],
            'correct': 1,
            'answer': None,
            'explanation': 'secrets — криптографически стойкий.'},
           {'type': 'choice',
            'question': 'Что сильнее увеличивает стойкость пароля?',
            'code': None,
            'options': ['Длина', 'Одна заглавная буква', 'Цифра в конце'],
            'correct': 0,
            'answer': None,
            'explanation': 'Энтропия растёт линейно с длиной.'},
           {'type': 'choice',
            'question': 'Сколько символов в string.digits?',
            'code': None,
            'options': ['9', '10', '62'],
            'correct': 1,
            'answer': None,
            'explanation': '0–9.'},
           {'type': 'text',
            'question': 'Что выведет код?',
            'code': 'print(True + True + True)',
            'options': [],
            'correct': -1,
            'answer': '3',
            'explanation': 'True + True + True = 3.',
            'verify': True}],
 'l6_03': [{'type': 'choice',
            'question': 'Зачем разделять приложение на слои?',
            'code': None,
            'options': ['Чтобы было больше файлов', 'Чтобы менять хранение или интерфейс, не трогая логику', 'Это требование Python'],
            'correct': 1,
            'answer': None,
            'explanation': 'Слои независимы.'},
           {'type': 'choice',
            'question': 'Что делает @classmethod?',
            'code': None,
            'options': ['Метод получает класс (cls), а не объект', 'Делает метод приватным', 'Ускоряет метод'],
            'correct': 0,
            'answer': None,
            'explanation': 'Удобно для альтернативных конструкторов вроде from_dict.'},
           {'type': 'choice',
            'question': "Что вернёт 'done 3'.partition(' ')?",
            'code': None,
            'options': ["['done', '3']", "('done', ' ', '3')", "('done', '3')"],
            'correct': 1,
            'answer': None,
            'explanation': 'partition возвращает кортеж из трёх частей.'},
           {'type': 'text',
            'question': 'Что выведет код?',
            'code': 'ids = [1, 3, 2]\nprint(max(ids, default=0) + 1)',
            'options': [],
            'correct': -1,
            'answer': '4',
            'explanation': 'Новый id = max + 1.',
            'verify': True}],
 'l6_04': [{'type': 'choice',
            'question': 'Почему стоит показывать дату курса?',
            'code': None,
            'options': ['Так красивее', 'Пользователь видит, насколько актуальны данные (особенно без сети)', 'Этого требует Python'],
            'correct': 1,
            'answer': None,
            'explanation': 'Курсы меняются, а кэш может устареть.'},
           {'type': 'choice',
            'question': 'Как посчитать EUR → RUB, если курсы даны к USD?',
            'code': None,
            'options': ["amount * rates['EUR'] * rates['RUB']", "amount / rates['EUR'] * rates['RUB']", "amount * rates['RUB']"],
            'correct': 1,
            'answer': None,
            'explanation': 'Сначала в USD, потом в RUB.'},
           {'type': 'choice',
            'question': 'Что делать, если API недоступен?',
            'code': None,
            'options': ['Показать ошибку и закрыться', 'Использовать последние сохранённые курсы и предупредить', 'Выдумать курс'],
            'correct': 1,
            'answer': None,
            'explanation': 'Оффлайн-режим с честным предупреждением.'},
           {'type': 'choice',
            'question': 'Какое исключение-родитель покрывает URLError и TimeoutError?',
            'code': None,
            'options': ['ValueError', 'OSError', 'KeyError'],
            'correct': 1,
            'answer': None,
            'explanation': 'Оба наследуют OSError.'}],
 'l6_05': [{'type': 'choice',
            'question': 'Что означает \\d в регулярном выражении?',
            'code': None,
            'options': ['Буква', 'Цифра', 'Пробел'],
            'correct': 1,
            'answer': None,
            'explanation': '\\d — digit.'},
           {'type': 'choice',
            'question': 'Что вернёт re.findall, если в шаблоне есть одна группа ( )?',
            'code': None,
            'options': ['Полные совпадения', 'Содержимое группы', 'Количество совпадений'],
            'correct': 1,
            'answer': None,
            'explanation': 'findall возвращает группы.'},
           {'type': 'choice',
            'question': 'Что нужно проверить перед парсингом сайта?',
            'code': None,
            'options': ['Цвет сайта', 'Условия использования и robots.txt', 'Ничего'],
            'correct': 1,
            'answer': None,
            'explanation': 'Парсинг должен быть законным и бережным.'},
           {'type': 'text',
            'question': 'Что выведет код?',
            'code': "import re\nprint(re.findall(r'\\d+', 'a12b7'))",
            'options': [],
            'correct': -1,
            'answer': "['12', '7']",
            'explanation': '\\d+ — последовательности цифр.',
            'verify': True}],
 'l6_06': [{'type': 'choice',
            'question': "Что вернёт Path('a/b.txt').suffix?",
            'code': None,
            'options': ['b', '.txt', 'a/b'],
            'correct': 1,
            'answer': None,
            'explanation': 'suffix — расширение с точкой.'},
           {'type': 'choice',
            'question': 'Зачем dry run?',
            'code': None,
            'options': ['Ускорить программу', 'Показать план изменений до реального перемещения файлов', 'Удалить файлы'],
            'correct': 1,
            'answer': None,
            'explanation': 'Безопасность прежде всего.'},
           {'type': 'choice',
            'question': 'Как найти дубликаты с разными именами?',
            'code': None,
            'options': ['Сравнить имена', 'Сравнить хеши содержимого', 'Сравнить даты'],
            'correct': 1,
            'answer': None,
            'explanation': 'Одинаковое содержимое — одинаковый хеш.'},
           {'type': 'text',
            'question': 'Что выведет код?',
            'code': "from pathlib import Path\nprint(Path('docs/report.pdf').stem)",
            'options': [],
            'correct': -1,
            'answer': 'report',
            'explanation': 'stem — имя без расширения.',
            'verify': True}],
 'l6_07': [{'type': 'choice',
            'question': 'Где получить токен бота?',
            'code': None,
            'options': ['В настройках Telegram', 'У @BotFather', 'На сайте Python'],
            'correct': 1,
            'answer': None,
            'explanation': 'BotFather создаёт ботов и выдаёт токены.'},
           {'type': 'choice',
            'question': 'Зачем передавать offset в getUpdates?',
            'code': None,
            'options': ['Чтобы не получать уже обработанные обновления', 'Для скорости', 'Для авторизации'],
            'correct': 0,
            'answer': None,
            'explanation': 'offset = последний update_id + 1.'},
           {'type': 'choice',
            'question': 'Какой метод отправляет сообщение?',
            'code': None,
            'options': ['postMessage', 'sendMessage', 'reply'],
            'correct': 1,
            'answer': None,
            'explanation': 'sendMessage(chat_id, text).'},
           {'type': 'choice',
            'question': 'Почему логику бота выносят в отдельную функцию?',
            'code': None,
            'options': ['Так короче', 'Её можно тестировать без сети и токена', 'Telegram этого требует'],
            'correct': 1,
            'answer': None,
            'explanation': 'Разделение транспорта и логики.'}],
 'l6_08': [{'type': 'choice',
            'question': 'Какой код вернуть при некорректных данных в POST?',
            'code': None,
            'options': ['200', '400', '500'],
            'correct': 1,
            'answer': None,
            'explanation': '400 Bad Request.'},
           {'type': 'choice',
            'question': 'Зачем выделять route в чистую функцию?',
            'code': None,
            'options': ['Так быстрее работает сервер', 'Её можно тестировать без запуска сервера', 'Так требует http.server'],
            'correct': 1,
            'answer': None,
            'explanation': 'Логика отделена от сети.'},
           {'type': 'choice',
            'question': 'Какой фреймворк используют для API в реальных проектах?',
            'code': None,
            'options': ['FastAPI или Flask', 'Tkinter', 'pandas'],
            'correct': 0,
            'answer': None,
            'explanation': 'FastAPI, Flask, Django.'},
           {'type': 'choice',
            'question': 'Что означает 405?',
            'code': None,
            'options': ['Не найдено', 'Метод не поддерживается для ресурса', 'Нет доступа'],
            'correct': 1,
            'answer': None,
            'explanation': '405 Method Not Allowed.'}],
 'l6_09': [{'type': 'choice',
            'question': 'Какой слой работает с SQL?',
            'code': None,
            'options': ['API', 'Service', 'Repository'],
            'correct': 2,
            'answer': None,
            'explanation': 'Репозиторий изолирует работу с БД.'},
           {'type': 'choice',
            'question': 'Почему в БД хранят хеш токена?',
            'code': None,
            'options': ['Он короче', 'Утечка БД не раскроет действующие токены', 'Так быстрее искать'],
            'correct': 1,
            'answer': None,
            'explanation': 'Как с паролями: хранится только хеш.'},
           {'type': 'choice',
            'question': 'Где проверять, что привычка принадлежит пользователю?',
            'code': None,
            'options': ['В Repository', 'В Service (бизнес-логика)', 'Нигде'],
            'correct': 1,
            'answer': None,
            'explanation': 'Правила доступа — бизнес-логика.'},
           {'type': 'choice',
            'question': 'Почему даты хранят в ISO-формате ГГГГ-ММ-ДД?',
            'code': None,
            'options': ['Так принято в России', 'Их можно правильно сортировать и сравнивать как строки', 'Это короче'],
            'correct': 1,
            'answer': None,
            'explanation': 'Порядок символов совпадает с порядком дат.'}],
 'l6_10': [{'type': 'choice',
            'question': 'С чего начинать проект?',
            'code': None,
            'options': ['Сразу писать код', 'С описания задачи и списка функций', 'С выбора цвета интерфейса'],
            'correct': 1,
            'answer': None,
            'explanation': 'План экономит время.'},
           {'type': 'choice',
            'question': 'Что обязательно должно быть в README?',
            'code': None,
            'options': ['Пароли', 'Что это за проект и как его запустить', 'Весь код'],
            'correct': 1,
            'answer': None,
            'explanation': 'README объясняет проект людям.'},
           {'type': 'choice',
            'question': 'Что лучше: законченный маленький проект или брошенный большой?',
            'code': None,
            'options': ['Законченный маленький', 'Брошенный большой'],
            'correct': 0,
            'answer': None,
            'explanation': 'Законченный проект — реальный опыт и портфолио.'},
           {'type': 'choice',
            'question': 'Что нельзя публиковать на GitHub?',
            'code': None,
            'options': ['README', 'Тесты', 'Токены и пароли'],
            'correct': 2,
            'answer': None,
            'explanation': 'Секреты храните в переменных окружения.'}]}

SOURCES = {'l6_01': [{'title': 'operator — Standard operators as functions',
            'url': 'https://docs.python.org/3/library/operator.html',
            'license': 'Документация Python © Python Software Foundation, PSF License; примеры кода — Zero-Clause BSD'}],
 'l6_02': [{'title': 'secrets — Generate secure random numbers',
            'url': 'https://docs.python.org/3/library/secrets.html',
            'license': 'Документация Python © Python Software Foundation, PSF License; примеры кода — Zero-Clause BSD'},
           {'title': 'string — Common string operations',
            'url': 'https://docs.python.org/3/library/string.html',
            'license': 'Документация Python © Python Software Foundation, PSF License; примеры кода — Zero-Clause BSD'}],
 'l6_03': [{'title': 'json',
            'url': 'https://docs.python.org/3/library/json.html',
            'license': 'Документация Python © Python Software Foundation, PSF License; примеры кода — Zero-Clause BSD'},
           {'title': 'Class and Instance Variables',
            'url': 'https://docs.python.org/3/tutorial/classes.html#class-and-instance-variables',
            'license': 'Документация Python © Python Software Foundation, PSF License; примеры кода — Zero-Clause BSD'}],
 'l6_04': [{'title': 'Frankfurter API — документация', 'url': 'https://frankfurter.dev/', 'license': 'Открытый API, данные ЕЦБ'},
           {'title': 'decimal — Decimal fixed point arithmetic',
            'url': 'https://docs.python.org/3/library/decimal.html',
            'license': 'Документация Python © Python Software Foundation, PSF License; примеры кода — Zero-Clause BSD'}],
 'l6_05': [{'title': 're — Regular expression operations',
            'url': 'https://docs.python.org/3/library/re.html',
            'license': 'Документация Python © Python Software Foundation, PSF License; примеры кода — Zero-Clause BSD'},
           {'title': 'Regular Expression HOWTO',
            'url': 'https://docs.python.org/3/howto/regex.html',
            'license': 'Документация Python © Python Software Foundation, PSF License; примеры кода — Zero-Clause BSD'},
           {'title': 'html.parser',
            'url': 'https://docs.python.org/3/library/html.parser.html',
            'license': 'Документация Python © Python Software Foundation, PSF License; примеры кода — Zero-Clause BSD'}],
 'l6_06': [{'title': 'pathlib — Object-oriented filesystem paths',
            'url': 'https://docs.python.org/3/library/pathlib.html',
            'license': 'Документация Python © Python Software Foundation, PSF License; примеры кода — Zero-Clause BSD'},
           {'title': 'shutil',
            'url': 'https://docs.python.org/3/library/shutil.html',
            'license': 'Документация Python © Python Software Foundation, PSF License; примеры кода — Zero-Clause BSD'},
           {'title': 'hashlib',
            'url': 'https://docs.python.org/3/library/hashlib.html',
            'license': 'Документация Python © Python Software Foundation, PSF License; примеры кода — Zero-Clause BSD'}],
 'l6_07': [{'title': 'Telegram Bot API', 'url': 'https://core.telegram.org/bots/api', 'license': '© Telegram'},
           {'title': 'Telegram: Bots — An introduction for developers', 'url': 'https://core.telegram.org/bots', 'license': '© Telegram'}],
 'l6_08': [{'title': 'http.server — HTTP servers',
            'url': 'https://docs.python.org/3/library/http.server.html',
            'license': 'Документация Python © Python Software Foundation, PSF License; примеры кода — Zero-Clause BSD'},
           {'title': 'http.HTTPStatus',
            'url': 'https://docs.python.org/3/library/http.html#http.HTTPStatus',
            'license': 'Документация Python © Python Software Foundation, PSF License; примеры кода — Zero-Clause BSD'},
           {'title': 'FastAPI documentation', 'url': 'https://fastapi.tiangolo.com/', 'license': 'MIT License'}],
 'l6_09': [{'title': 'sqlite3',
            'url': 'https://docs.python.org/3/library/sqlite3.html',
            'license': 'Документация Python © Python Software Foundation, PSF License; примеры кода — Zero-Clause BSD'},
           {'title': 'secrets',
            'url': 'https://docs.python.org/3/library/secrets.html',
            'license': 'Документация Python © Python Software Foundation, PSF License; примеры кода — Zero-Clause BSD'},
           {'title': 'datetime',
            'url': 'https://docs.python.org/3/library/datetime.html',
            'license': 'Документация Python © Python Software Foundation, PSF License; примеры кода — Zero-Clause BSD'}],
 'l6_10': [{'title': 'GitHub Docs: Creating a repository',
            'url': 'https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository',
            'license': '© GitHub, CC-BY 4.0'},
           {'title': 'Make a README', 'url': 'https://www.makeareadme.com/', 'license': 'MIT License'}]}
