from course_lib import *

LEVEL = {
    "id": 6,
    "title": "Реальные проекты",
    "description": "Десять проектов от калькулятора до backend-сервиса. Каждый проект собирается по шагам — задания проверяются автоматически.",
    "lessons": [],
}
L = LEVEL["lessons"]

PROJECT_TIP = """
## Как работать над проектом
1. Прочитайте план проекта и примеры.
2. Решайте задания по порядку: каждое — часть будущей программы.
3. После всех шагов соберите программу целиком в редакторе и сохраните её в «Мои программы».
4. Перепишите конспект — в нём архитектура проекта.
"""

L.append(lesson(
    "l6_01", "Проект 1. Калькулятор", 30, project=True,
    summary="Консольный калькулятор: разбор выражения, операции, обработка ошибок.",
    theory="""
    ## Что строим
    Калькулятор, который читает строки вида `12 * 3` и выводит результат. Поддерживает `+ - * / // % **`, сообщает об ошибках и работает в цикле до команды `выход`.

    ## Что повторим
    input/print, преобразование типов, условия, функции, словари, исключения, цикл while.

    ## Архитектура
    - `parse(line)` → (a, op, b): разбор строки на число, оператор, число.
    - `calculate(a, op, b)` → результат: выбор операции через словарь функций.
    - `format_number(x)` — красивый вывод: `6.0` → `6`.
    - `main()` — цикл: ввод, разбор, вычисление, вывод, обработка ошибок.

    ## Словарь операций вместо цепочки if
    ```
    import operator
    OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv}
    ```
    Добавить новую операцию — одна строка в словаре.
    """ + PROJECT_TIP,
    examples=[
        ex("Словарь операций",
           """
           import operator
           OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv}
           a, op, b = "8 / 2".split()
           print(OPS[op](float(a), float(b)))
           """,
           ["Модуль с функциями-операторами.", "Оператор → функция.", "Разбиваем строку на три части.", "Выбираем функцию по символу и вызываем."],
           "4.0",
           "operator.truediv(8, 2) — то же, что 8 / 2. Словарь заменяет длинную цепочку if/elif."),
        ex("Главный цикл",
           """
           def main():
               while True:
                   line = input("> ").strip()
                   if line == "выход":
                       print("Пока!")
                       break
                   print("Вы ввели:", line)

           main()
           """,
           ["Главная функция.", "Цикл до команды выхода.", "Читаем строку.", "Команда выхода…", "…прощаемся…", "…и выходим.", "Пока просто повторяем ввод.", "Запуск."],
           """
           > 2 + 2
           Вы ввели: 2 + 2
           > выход
           Пока!
           """,
           "Это каркас программы: позже вместо эха будет вычисление.",
           stdin="2 + 2\nвыход"),
    ],
    note=note(
        "Проект: калькулятор",
        "Консольный калькулятор разбирает строку «число оператор число» и вычисляет результат.",
        ["parse(line) → (a, op, b).",
         "OPS = {\"+\": operator.add, ...} — словарь операций.",
         "calculate(a, op, b) с проверкой деления на 0.",
         "format_number: 6.0 → 6.",
         "main(): while True + try/except."],
        """
        def main():
            while True:
                line = input()
                if line == "выход": break
                try:
                    print(calculate(*parse(line)))
                except ValueError as e:
                    print("Ошибка:", e)
        """,
        """
        import operator
        OPS = {"+": operator.add, "*": operator.mul}
        print(OPS["*"](6, 7))
        """,
        "42",
        ["Сообщения об ошибках — понятные пользователю.", "Новая операция — новая строка в словаре."]),
    tasks=[
        task("l6_01_t1", "easy", "write", "Шаг 1. Разбор выражения",
             "Напишите `parse(line)`, возвращающую кортеж (a, op, b), где a и b — float. Числа и оператор разделены пробелами. Если частей не три или числа некорректны — ValueError с сообщением `Формат: число оператор число`.",
             'def parse(line):\n    parts = line.split()\n    if len(parts) != 3:\n        raise ValueError("Формат: число оператор число")\n    a, op, b = parts\n    try:\n        return float(a), op, float(b)\n    except ValueError:\n        raise ValueError("Формат: число оператор число")',
             [asrt("assert parse('2 + 3') == (2.0, '+', 3.0)"), asrt("assert parse(' 1.5  *  -2 ') == (1.5, '*', -2.0)"),
              asrt("for bad in ('2 +', 'a + 1', '1 + 2 + 3'):\n    try:\n        parse(bad)\n        assert False, bad\n    except ValueError as e:\n        assert str(e) == 'Формат: число оператор число'")],
             ["split() без аргументов игнорирует лишние пробелы.", "float() внутри try."]),
        task("l6_01_t2", "medium", "write", "Шаг 2. Вычисление",
             "Напишите `calculate(a, op, b)` для операторов `+ - * / // % **` через словарь. Неизвестный оператор — ValueError `Неизвестная операция: op`; деление (/, //, %) на 0 — ValueError `Деление на ноль`.",
             'import operator\n\nOPS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv,\n       "//": operator.floordiv, "%": operator.mod, "**": operator.pow}\n\ndef calculate(a, op, b):\n    if op not in OPS:\n        raise ValueError(f"Неизвестная операция: {op}")\n    if op in ("/", "//", "%") and b == 0:\n        raise ValueError("Деление на ноль")\n    return OPS[op](a, b)',
             [asrt("assert calculate(2, '+', 3) == 5 and calculate(7, '//', 2) == 3 and calculate(2, '**', 10) == 1024 and calculate(7, '%', 3) == 1"),
              asrt("try:\n    calculate(1, '/', 0); assert False\nexcept ValueError as e:\n    assert str(e) == 'Деление на ноль'"),
              asrt("try:\n    calculate(1, '^', 2); assert False\nexcept ValueError as e:\n    assert str(e) == 'Неизвестная операция: ^'")],
             ["Словарь оператор → функция из модуля operator.", "Проверьте делитель до вызова."]),
        task("l6_01_t3", "easy", "write", "Шаг 3. Красивое число",
             "Напишите `format_number(x)`: целые значения выводятся без `.0` (`6.0` → `6`), дробные — округляются до 6 знаков и без лишних нулей (`0.1 + 0.2` → `0.3`, `2.5` → `2.5`). Возвращайте строку.",
             "def format_number(x):\n    x = round(x, 6)\n    if x == int(x):\n        return str(int(x))\n    return f\"{x:.6f}\".rstrip('0').rstrip('.')",
             [asrt("assert format_number(6.0) == '6'"), asrt("assert format_number(0.1 + 0.2) == '0.3'"), asrt("assert format_number(2.5) == '2.5'"), asrt("assert format_number(-4.0) == '-4'"), asrt("assert format_number(1/3) == '0.333333'", hidden=True)],
             ["round(x, 6) уберёт хвосты вроде 0.30000000000000004.", "x == int(x) — целое ли значение."]),
        task("l6_01_t4", "hard", "practical", "Шаг 4. Программа целиком",
             """
             Соберите калькулятор: читайте строки до `выход`. Для каждой выводите результат (через format_number) или `Ошибка: СООБЩЕНИЕ`. После `выход` выведите `Пока!`. Пустые строки пропускайте.
             Функции parse, calculate, format_number напишите заново (или скопируйте из прошлых шагов).
             """,
             'import operator\n\nOPS = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv,\n       "//": operator.floordiv, "%": operator.mod, "**": operator.pow}\n\ndef parse(line):\n    parts = line.split()\n    if len(parts) != 3:\n        raise ValueError("Формат: число оператор число")\n    a, op, b = parts\n    try:\n        return float(a), op, float(b)\n    except ValueError:\n        raise ValueError("Формат: число оператор число")\n\ndef calculate(a, op, b):\n    if op not in OPS:\n        raise ValueError(f"Неизвестная операция: {op}")\n    if op in ("/", "//", "%") and b == 0:\n        raise ValueError("Деление на ноль")\n    return OPS[op](a, b)\n\ndef format_number(x):\n    x = round(x, 6)\n    if x == int(x):\n        return str(int(x))\n    return f"{x:.6f}".rstrip("0").rstrip(".")\n\ndef main():\n    while True:\n        line = input().strip()\n        if line == "выход":\n            print("Пока!")\n            break\n        if not line:\n            continue\n        try:\n            print(format_number(calculate(*parse(line))))\n        except ValueError as e:\n            print("Ошибка:", e)\n\nmain()',
             [{"stdin": "2 + 2\n10 / 4\n\n1 / 0\n2 ^ 3\nабв\nвыход", "expected": "4\n2.5\nОшибка: Деление на ноль\nОшибка: Неизвестная операция: ^\nОшибка: Формат: число оператор число\nПока!", "assert": None, "hidden": False},
              io("2 ** 0.5\nвыход", "1.414214\nПока!", hidden=True)],
             ["Цикл while True, внутри try/except ValueError.", "calculate(*parse(line)) — распаковка кортежа в аргументы."]),
        task("l6_01_t5", "medium", "practical", "Шаг 5. История вычислений",
             "Добавьте класс `History` с методами `add(expr, result)`, `last(n)` — последние n записей строками `expr = result` от новых к старым, и `clear()`.",
             'class History:\n    def __init__(self):\n        self.items = []\n    def add(self, expr, result):\n        self.items.append(f"{expr} = {result}")\n    def last(self, n):\n        return self.items[::-1][:n]\n    def clear(self):\n        self.items = []',
             [asrt("h = History()\nh.add('2 + 2', '4'); h.add('3 * 3', '9'); h.add('1 - 5', '-4')\nassert h.last(2) == ['1 - 5 = -4', '3 * 3 = 9']\nh.clear()\nassert h.last(5) == []")],
             ["Храните строки в списке.", "Последние n в обратном порядке: [::-1][:n]."]),
    ],
    quiz=[
        q("Зачем словарь операций вместо цепочки if?", ["Это быстрее печатать", "Новую операцию легко добавить одной строкой", "Без него не работает"], 1, "Код становится расширяемым."),
        q("Что вернёт calculate(*('2', '+')) при def calculate(a, op, b)?", ["Ошибку TypeError — не хватает аргумента", "2+", "None"], 0, "Распаковка передала только два аргумента."),
        q("Как обработать деление на ноль удобнее для пользователя?", ["Дать программе упасть", "Поймать и вывести понятное сообщение", "Вернуть 0"], 1, "Понятная ошибка лучше падения."),
        qt("Что выведет код?", "3.5", "operator.truediv — обычное деление.", code="import operator\nprint(operator.truediv(7, 2))"),
    ],
    sources=[docs("operator — Standard operators as functions", "library/operator.html")],
))

L.append(lesson(
    "l6_02", "Проект 2. Генератор паролей", 25, project=True,
    summary="Надёжные пароли модулем secrets, настройки и оценка стойкости.",
    theory="""
    ## Что строим
    Генератор паролей с настройками: длина, наличие цифр, символов, заглавных; гарантия, что в пароле есть символ каждого выбранного типа; оценка надёжности.

    ## Важно: secrets, а не random
    Модуль `random` предсказуем и не годится для паролей. Для безопасности используйте **`secrets`**: `secrets.choice(alphabet)`, `secrets.token_urlsafe()`.

    ## Архитектура
    - `build_alphabet(digits, symbols, upper)` — набор символов.
    - `generate(length, ...)` — пароль с гарантией категорий.
    - `strength(password)` — оценка: слабый / средний / надёжный.
    - `entropy_bits(length, alphabet_size)` — энтропия ≈ length · log2(alphabet_size).

    ## Модуль string
    `string.ascii_lowercase`, `string.ascii_uppercase`, `string.digits`, `string.punctuation`.
    """ + PROJECT_TIP,
    examples=[
        ex("Пароль модулем secrets",
           """
           import secrets
           import string
           alphabet = string.ascii_letters + string.digits
           password = "".join(secrets.choice(alphabet) for _ in range(12))
           print(len(password), all(c in alphabet for c in password))
           """,
           ["Криптографически стойкие случайные числа.", "Наборы символов.", "Буквы и цифры.", "12 случайных символов.", "Проверяем длину и допустимость символов."],
           "12 True",
           "Сам пароль каждый раз разный, поэтому выводим только его свойства."),
        ex("Энтропия пароля",
           """
           import math
           for size, length in [(10, 4), (26, 8), (62, 12)]:
               bits = length * math.log2(size)
               print(f"алфавит {size}, длина {length}: {bits:.0f} бит")
           """,
           ["Модуль математики.", "Разные алфавиты и длины.", "Энтропия = длина · log2(размер алфавита).", "Выводим."],
           """
           алфавит 10, длина 4: 13 бит
           алфавит 26, длина 8: 38 бит
           алфавит 62, длина 12: 71 бит
           """,
           "PIN из 4 цифр — 13 бит (10 000 вариантов). 12 символов из букв и цифр — около 71 бита: перебрать практически невозможно."),
    ],
    note=note(
        "Проект: генератор паролей",
        "Генератор создаёт криптографически стойкие пароли с выбранными типами символов.",
        ["Только secrets, не random.",
         "string.ascii_letters, digits, punctuation.",
         "Гарантия: хотя бы один символ каждой категории.",
         "Энтропия = длина · log2(алфавит).",
         "Перемешивание: secrets.SystemRandom().shuffle()."],
        'secrets.choice(alphabet)\n"".join(... for _ in range(n))',
        """
        import string
        print(len(string.ascii_letters + string.digits))
        """,
        "62",
        ["random — предсказуем!", "Длина важнее сложности."]),
    tasks=[
        task("l6_02_t1", "easy", "write", "Шаг 1. Алфавит",
             "Напишите `build_alphabet(digits=True, symbols=False, upper=True)`: строчные латинские буквы всегда, плюс заглавные/цифры/`string.punctuation` по флагам.",
             "import string\n\ndef build_alphabet(digits=True, symbols=False, upper=True):\n    a = string.ascii_lowercase\n    if upper:\n        a += string.ascii_uppercase\n    if digits:\n        a += string.digits\n    if symbols:\n        a += string.punctuation\n    return a",
             [asrt("assert len(build_alphabet()) == 62"), asrt("assert build_alphabet(False, False, False) == 'abcdefghijklmnopqrstuvwxyz'"), asrt("import string\nassert set(string.punctuation) <= set(build_alphabet(symbols=True))")],
             ["Начните со string.ascii_lowercase и добавляйте наборы."]),
        task("l6_02_t2", "medium", "write", "Шаг 2. Генерация с гарантией",
             "Напишите `generate(length, digits=True, symbols=False, upper=True)`: пароль из secrets, в котором точно есть хотя бы одна строчная, и по одной из каждой включённой категории. Если length меньше числа категорий — ValueError.",
             "import secrets\nimport string\n\ndef generate(length, digits=True, symbols=False, upper=True):\n    groups = [string.ascii_lowercase]\n    if upper:\n        groups.append(string.ascii_uppercase)\n    if digits:\n        groups.append(string.digits)\n    if symbols:\n        groups.append(string.punctuation)\n    if length < len(groups):\n        raise ValueError('Слишком короткий пароль')\n    chars = [secrets.choice(g) for g in groups]\n    alphabet = ''.join(groups)\n    chars += [secrets.choice(alphabet) for _ in range(length - len(chars))]\n    secrets.SystemRandom().shuffle(chars)\n    return ''.join(chars)",
             [asrt("import string\nfor _ in range(50):\n    p = generate(8)\n    assert len(p) == 8\n    assert any(c.islower() for c in p) and any(c.isupper() for c in p) and any(c.isdigit() for c in p), p"),
              asrt("import string\nfor _ in range(30):\n    p = generate(4, symbols=True)\n    assert any(c in string.punctuation for c in p), p"),
              asrt("try:\n    generate(2, symbols=True)\n    assert False\nexcept ValueError:\n    pass")],
             ["Сначала возьмите по одному символу из каждой группы.", "Остальное — из общего алфавита, затем перемешайте."]),
        task("l6_02_t3", "medium", "write", "Шаг 3. Оценка стойкости",
             """
             Напишите `strength(p)`: баллы — +1 за длину ≥ 8, +1 за длину ≥ 12, +1 за строчные, +1 за заглавные, +1 за цифры, +1 за другие символы. 0–2 → `слабый`, 3–4 → `средний`, 5–6 → `надёжный`.
             """,
             "def strength(p):\n    score = (len(p) >= 8) + (len(p) >= 12)\n    score += any(c.islower() for c in p)\n    score += any(c.isupper() for c in p)\n    score += any(c.isdigit() for c in p)\n    score += any(not c.isalnum() for c in p)\n    if score <= 2:\n        return 'слабый'\n    if score <= 4:\n        return 'средний'\n    return 'надёжный'",
             [asrt("assert strength('1234') == 'слабый'"), asrt("assert strength('password1') == 'средний'"), asrt("assert strength('Pa55word!') == 'надёжный'"), asrt("assert strength('Tr0ub4dor&3x!') == 'надёжный'", hidden=True)],
             ["True + True = 2 — логические значения складываются как числа."]),
        predict("l6_02_t4", "easy", "Энтропия", "import math\nprint(round(8 * math.log2(26)), round(16 * math.log2(26)))", "38 75",
                ["Длина в 2 раза больше — энтропия в 2 раза больше."], "8 · 4.7 ≈ 38, 16 · 4.7 ≈ 75."),
        task("l6_02_t5", "hard", "practical", "Шаг 4. Парольная фраза",
             "Напишите `passphrase(words, n, sep='-')`: n случайных слов из списка words через secrets, соединённых sep, первая буква каждого слова заглавная, в конце — случайная цифра. Если слов в списке меньше 2 — ValueError.",
             "import secrets\n\ndef passphrase(words, n, sep='-'):\n    if len(words) < 2:\n        raise ValueError('Нужно больше слов')\n    chosen = [secrets.choice(words).capitalize() for _ in range(n)]\n    return sep.join(chosen) + str(secrets.randbelow(10))",
             [asrt("w = ['кот', 'луна', 'река', 'зима', 'кофе']\nfor _ in range(20):\n    p = passphrase(w, 3)\n    parts = p[:-1].split('-')\n    assert len(parts) == 3 and all(x.lower() in w and x[0].isupper() for x in parts), p\n    assert p[-1].isdigit()"),
              asrt("try:\n    passphrase(['один'], 3)\n    assert False\nexcept ValueError:\n    pass")],
             ["secrets.choice(words)", "secrets.randbelow(10) — цифра 0–9."]),
    ],
    quiz=[
        q("Какой модуль использовать для паролей?", ["random", "secrets", "math"], 1, "secrets — криптографически стойкий."),
        q("Что сильнее увеличивает стойкость пароля?", ["Длина", "Одна заглавная буква", "Цифра в конце"], 0, "Энтропия растёт линейно с длиной."),
        q("Сколько символов в string.digits?", ["9", "10", "62"], 1, "0–9."),
        qt("Что выведет код?", "3", "True + True + True = 3.", code="print(True + True + True)"),
    ],
    sources=[docs("secrets — Generate secure random numbers", "library/secrets.html"), docs("string — Common string operations", "library/string.html")],
))

L.append(lesson(
    "l6_03", "Проект 3. To-do приложение", 35, project=True,
    summary="Менеджер задач: классы, JSON-хранилище, команды, фильтры.",
    theory="""
    ## Что строим
    Консольный менеджер задач с командами: `add`, `done`, `list`, `delete`, `stats`. Задачи сохраняются в JSON-файл и не теряются между запусками.

    ## Что повторим
    Классы, списки словарей, JSON, файлы, исключения, разбор команд.

    ## Архитектура (слои)
    - **Модель**: класс `Task` (id, title, done, priority).
    - **Хранилище**: `TaskRepository` — загрузка/сохранение JSON.
    - **Логика**: `TodoService` — добавить, выполнить, удалить, отфильтровать.
    - **Интерфейс**: функция `handle(command)` разбирает текст команды и вызывает сервис.

    Разделение на слои позволяет заменить JSON на SQLite или консоль на Telegram-бота, не трогая логику.
    """ + PROJECT_TIP,
    examples=[
        ex("Модель задачи",
           """
           class Task:
               def __init__(self, id, title, done=False):
                   self.id = id
                   self.title = title
                   self.done = done
               def to_dict(self):
                   return {"id": self.id, "title": self.title, "done": self.done}
               def __str__(self):
                   return f"[{'x' if self.done else ' '}] {self.id}. {self.title}"

           t = Task(1, "Выучить классы")
           print(t)
           t.done = True
           print(t, t.to_dict())
           """,
           ["Класс задачи.", "Конструктор.", "Номер.", "Название.", "Статус.", "Преобразование в словарь для JSON.", "Словарь.", "Строка для вывода…", "…с галочкой.", "Создаём задачу.", "Выводим.", "Отмечаем.", "Снова выводим."],
           """
           [ ] 1. Выучить классы
           [x] 1. Выучить классы {'id': 1, 'title': 'Выучить классы', 'done': True}
           """,
           "to_dict готовит объект к сохранению в JSON, __str__ — к показу пользователю."),
        ex("Разбор команды",
           """
           line = "add Купить тетрадь для конспектов"
           cmd, _, arg = line.partition(" ")
           print(cmd, "|", arg)
           """,
           ["Команда пользователя.", "partition делит по первому пробелу.", "Команда и аргумент."],
           "add | Купить тетрадь для конспектов",
           "partition возвращает (до, разделитель, после) — удобно для команд с текстом."),
    ],
    note=note(
        "Проект: To-do",
        "Менеджер задач с хранением в JSON и слоями модель — хранилище — логика — интерфейс.",
        ["Task: id, title, done, to_dict().",
         "Repository: load()/save() JSON.",
         "Service: add, complete, delete, filter.",
         "handle(line): cmd, _, arg = line.partition(\" \").",
         "Новый id = max(id) + 1."],
        """
        class TodoService:
            def add(self, title): ...
            def complete(self, id): ...
            def pending(self): ...
        """,
        """
        cmd, _, arg = "done 3".partition(" ")
        print(cmd, int(arg) + 1)
        """,
        "done 4",
        ["Слои можно менять независимо.", "Проверяйте несуществующий id."]),
    tasks=[
        task("l6_03_t1", "easy", "write", "Шаг 1. Модель Task",
             "Создайте класс `Task(id, title, done=False)` с методами `to_dict()` и классовым методом `from_dict(d)` (`@classmethod`), а также `__str__` как в примере: `[ ] 1. Название` / `[x] 1. Название`.",
             "class Task:\n    def __init__(self, id, title, done=False):\n        self.id = id\n        self.title = title\n        self.done = done\n    def to_dict(self):\n        return {'id': self.id, 'title': self.title, 'done': self.done}\n    @classmethod\n    def from_dict(cls, d):\n        return cls(d['id'], d['title'], d.get('done', False))\n    def __str__(self):\n        return f\"[{'x' if self.done else ' '}] {self.id}. {self.title}\"",
             [asrt("t = Task(2, 'Тест')\nassert str(t) == '[ ] 2. Тест'\nt.done = True\nassert str(t) == '[x] 2. Тест'"),
              asrt("d = {'id': 5, 'title': 'A', 'done': True}\nt = Task.from_dict(d)\nassert t.to_dict() == d")],
             ["@classmethod получает cls вместо self.", "return cls(...)"]),
        task("l6_03_t2", "medium", "write", "Шаг 2. Сервис задач",
             """
             Класс `TodoService` (задачи в списке `self.tasks` объектов Task):
             - `add(title)` → Task с новым id (max+1, первая — 1). Пустое название — ValueError;
             - `complete(id)` → True/False (нашлась ли);
             - `delete(id)` → True/False;
             - `pending()` и `completed()` — списки задач;
             - `stats()` → `(всего, выполнено, процент_целым_числом)`.
             Класс Task напишите сами (как в шаге 1).
             """,
             "class Task:\n    def __init__(self, id, title, done=False):\n        self.id, self.title, self.done = id, title, done\n\nclass TodoService:\n    def __init__(self):\n        self.tasks = []\n    def add(self, title):\n        title = title.strip()\n        if not title:\n            raise ValueError('Пустое название')\n        t = Task(max((t.id for t in self.tasks), default=0) + 1, title)\n        self.tasks.append(t)\n        return t\n    def _find(self, id):\n        return next((t for t in self.tasks if t.id == id), None)\n    def complete(self, id):\n        t = self._find(id)\n        if t:\n            t.done = True\n        return t is not None\n    def delete(self, id):\n        t = self._find(id)\n        if t:\n            self.tasks.remove(t)\n        return t is not None\n    def pending(self):\n        return [t for t in self.tasks if not t.done]\n    def completed(self):\n        return [t for t in self.tasks if t.done]\n    def stats(self):\n        total = len(self.tasks)\n        done = len(self.completed())\n        return total, done, (done * 100 // total if total else 0)",
             [asrt("s = TodoService()\na = s.add('Урок'); b = s.add('Конспект'); c = s.add('Тест')\nassert (a.id, b.id, c.id) == (1, 2, 3)\nassert s.complete(2) and not s.complete(9)\nassert [t.title for t in s.pending()] == ['Урок', 'Тест']\nassert s.stats() == (3, 1, 33)"),
              asrt("s = TodoService()\ns.add('a'); s.add('b')\nassert s.delete(1) and not s.delete(1)\nassert s.add('c').id == 3\ntry:\n    s.add('   ')\n    assert False\nexcept ValueError:\n    pass\nassert TodoService().stats() == (0, 0, 0)")],
             ["max(..., default=0) + 1 для нового id.", "next(генератор, None) — найти первый подходящий элемент."]),
        task("l6_03_t3", "medium", "write", "Шаг 3. JSON-хранилище",
             "Напишите функции `save_tasks(tasks, path)` (список словарей → JSON с ensure_ascii=False) и `load_tasks(path)` (возвращает список словарей; при отсутствии файла или ошибке JSON — пустой список).",
             "import json\n\ndef save_tasks(tasks, path):\n    with open(path, 'w', encoding='utf-8') as f:\n        json.dump(tasks, f, ensure_ascii=False, indent=2)\n\ndef load_tasks(path):\n    try:\n        with open(path, encoding='utf-8') as f:\n            return json.load(f)\n    except (FileNotFoundError, json.JSONDecodeError):\n        return []",
             [asrt("data = [{'id': 1, 'title': 'Урок', 'done': False}]\nsave_tasks(data, 'todo.json')\nassert load_tasks('todo.json') == data\nassert 'Урок' in open('todo.json', encoding='utf-8').read()"),
              asrt("assert load_tasks('нет_такого_файла.json') == []")],
             ["json.dump / json.load.", "Ловите FileNotFoundError и json.JSONDecodeError."]),
        task("l6_03_t4", "hard", "practical", "Шаг 4. Командный интерфейс",
             """
             Напишите программу, читающую команды до `exit`:
             - `add ТЕКСТ` → `Добавлено: N`
             - `done N` → `Готово: N` или `Нет задачи N`
             - `del N` → `Удалено: N` или `Нет задачи N`
             - `list` → все задачи (`[ ] 1. Текст`), или `Список пуст`
             - `stats` → `Всего: A, выполнено: B (C%)`
             - иначе → `Неизвестная команда`
             Номер, который не является числом, — `Нужен номер задачи`.
             """,
             "class Task:\n    def __init__(self, id, title):\n        self.id, self.title, self.done = id, title, False\n    def __str__(self):\n        return f\"[{'x' if self.done else ' '}] {self.id}. {self.title}\"\n\ntasks = []\n\ndef find(n):\n    return next((t for t in tasks if t.id == n), None)\n\nwhile True:\n    line = input().strip()\n    if line == 'exit':\n        break\n    cmd, _, arg = line.partition(' ')\n    if cmd == 'add' and arg:\n        t = Task(max((t.id for t in tasks), default=0) + 1, arg)\n        tasks.append(t)\n        print('Добавлено:', t.id)\n    elif cmd in ('done', 'del'):\n        if not arg.isdigit():\n            print('Нужен номер задачи')\n            continue\n        t = find(int(arg))\n        if t is None:\n            print('Нет задачи', arg)\n        elif cmd == 'done':\n            t.done = True\n            print('Готово:', t.id)\n        else:\n            tasks.remove(t)\n            print('Удалено:', t.id)\n    elif cmd == 'list':\n        if not tasks:\n            print('Список пуст')\n        for t in tasks:\n            print(t)\n    elif cmd == 'stats':\n        done = sum(t.done for t in tasks)\n        pct = done * 100 // len(tasks) if tasks else 0\n        print(f'Всего: {len(tasks)}, выполнено: {done} ({pct}%)')\n    else:\n        print('Неизвестная команда')",
             [io("list\nadd Урок по классам\nadd Переписать конспект\ndone 1\nlist\nstats\ndone 7\ndel x\nfly\nexit",
                 "Список пуст\nДобавлено: 1\nДобавлено: 2\nГотово: 1\n[x] 1. Урок по классам\n[ ] 2. Переписать конспект\nВсего: 2, выполнено: 1 (50%)\nНет задачи 7\nНужен номер задачи\nНеизвестная команда"),
              io("add a\ndel 1\nadd b\nlist\nexit", "Добавлено: 1\nУдалено: 1\nДобавлено: 1\n[ ] 1. b", hidden=True)],
             ["line.partition(' ') делит команду и аргумент.", "arg.isdigit() — проверка номера.", "Новый id: max(id) + 1."]),
        task("l6_03_t5", "medium", "practical", "Шаг 5. Приоритеты и сортировка",
             "Напишите `sort_tasks(tasks)`, сортирующую список словарей `{title, priority, done}`: сначала невыполненные, внутри — по приоритету (`high`, `medium`, `low`), затем по названию. Возвращайте список названий.",
             "ORDER = {'high': 0, 'medium': 1, 'low': 2}\n\ndef sort_tasks(tasks):\n    return [t['title'] for t in sorted(tasks, key=lambda t: (t['done'], ORDER[t['priority']], t['title']))]",
             [asrt("ts = [\n {'title': 'в', 'priority': 'low', 'done': False},\n {'title': 'а', 'priority': 'high', 'done': True},\n {'title': 'б', 'priority': 'high', 'done': False},\n {'title': 'г', 'priority': 'medium', 'done': False},\n]\nassert sort_tasks(ts) == ['б', 'г', 'в', 'а'], sort_tasks(ts)")],
             ["Ключ сортировки — кортеж (done, приоритет, название).", "False < True, поэтому невыполненные будут первыми."]),
    ],
    quiz=[
        q("Зачем разделять приложение на слои?", ["Чтобы было больше файлов", "Чтобы менять хранение или интерфейс, не трогая логику", "Это требование Python"], 1, "Слои независимы."),
        q("Что делает @classmethod?", ["Метод получает класс (cls), а не объект", "Делает метод приватным", "Ускоряет метод"], 0, "Удобно для альтернативных конструкторов вроде from_dict."),
        q("Что вернёт 'done 3'.partition(' ')?", ["['done', '3']", "('done', ' ', '3')", "('done', '3')"], 1, "partition возвращает кортеж из трёх частей."),
        qt("Что выведет код?", "4", "Новый id = max + 1.", code="ids = [1, 3, 2]\nprint(max(ids, default=0) + 1)"),
    ],
    sources=[docs("json", "library/json.html"), docs("Class and Instance Variables", "tutorial/classes.html#class-and-instance-variables")],
))

L.append(lesson(
    "l6_04", "Проект 4. Конвертер валют с API", 35, project=True,
    summary="Курсы валют из открытого API Frankfurter, кэш, оффлайн-режим.",
    theory="""
    ## Что строим
    Конвертер валют, который получает актуальные курсы из открытого API **Frankfurter** (данные Европейского центрального банка, ключ не нужен), кэширует их и работает без интернета на последних сохранённых курсах.

    ## API
    Запрос: `GET https://api.frankfurter.dev/v1/latest?base=USD&symbols=EUR,GBP`
    Ответ (JSON):
    ```
    {"amount": 1.0, "base": "USD", "date": "2026-11-27", "rates": {"EUR": 0.86, "GBP": 0.75}}
    ```
    Курсы обновляются по рабочим дням. Перед использованием любого API читайте его документацию и условия.

    ## Архитектура
    - `fetch_rates(base, opener)` — запрос к API (opener можно подменить в тестах).
    - `RatesCache` — сохранение последнего ответа в JSON-файл с датой.
    - `convert(amount, src, dst, rates, base)` — пересчёт, в том числе **кросс-курс** через базовую валюту.
    - Интерфейс: ввод суммы и валют, вывод результата и даты курса.

    ## Кросс-курс
    Если известны курсы к USD: 1 USD = 0.86 EUR и 1 USD = 80 RUB, то 1 EUR = 80 / 0.86 RUB.

    ## Деньги и float
    Для денег лучше `decimal.Decimal` или округление до копеек при выводе: `round(x, 2)`.
    """ + PROJECT_TIP,
    examples=[
        ex("Запрос к Frankfurter API (нужен интернет)",
           """
           from urllib.request import urlopen, Request
           import json
           url = "https://api.frankfurter.dev/v1/latest?base=USD&symbols=EUR,GBP"
           with urlopen(Request(url, headers={"User-Agent": "PythonAcademy"}), timeout=10) as r:
               data = json.loads(r.read().decode())
           print(data["base"], data["date"], data["rates"])
           """,
           ["Функции запроса.", "JSON.", "Эндпоинт: курсы к доллару.", "GET-запрос с тайм-аутом.", "Разбор ответа.", "База, дата и курсы."],
           "USD 2026-11-27 {'EUR': ..., 'GBP': ...}",
           "Реальные значения зависят от дня. Запустите пример в редакторе с интернетом."),
        ex("Кросс-курс",
           """
           rates = {"EUR": 0.86, "RUB": 80.0}
           def convert(amount, src, dst, rates, base="USD"):
               in_base = amount if src == base else amount / rates[src]
               return in_base if dst == base else in_base * rates[dst]
           print(round(convert(100, "EUR", "RUB", rates), 2))
           print(round(convert(50, "USD", "EUR", rates), 2))
           """,
           ["Курсы к доллару.", "Функция пересчёта.", "Сначала переводим сумму в базовую валюту…", "…затем в целевую.", "100 EUR → RUB через USD.", "50 USD → EUR напрямую."],
           """
           9302.33
           43.0
           """,
           "100 EUR = 100 / 0.86 ≈ 116.28 USD = 116.28 · 80 ≈ 9302.33 RUB."),
    ],
    note=note(
        "Проект: конвертер валют",
        "Конвертер получает курсы из API Frankfurter, кэширует их и пересчитывает суммы, в том числе через кросс-курс.",
        ["GET /v1/latest?base=USD&symbols=EUR.",
         "Ответ: base, date, rates.",
         "Кросс-курс: amount / rates[src] * rates[dst].",
         "Кэш в JSON + дата курса.",
         "Нет сети → последние сохранённые курсы."],
        "https://api.frankfurter.dev/v1/latest?base=USD",
        """
        rates = {"EUR": 0.5}
        print(10 / rates["EUR"])
        """,
        "20.0",
        ["timeout и обработка ошибок обязательны.", "Показывайте пользователю дату курса."]),
    tasks=[
        task("l6_04_t1", "easy", "write", "Шаг 1. URL запроса",
             "Напишите `rates_url(base, symbols)`: возвращает `https://api.frankfurter.dev/v1/latest?base=BASE&symbols=A,B` (символы через запятую, в верхнем регистре). Если symbols пуст — без параметра symbols.",
             "def rates_url(base, symbols):\n    url = f'https://api.frankfurter.dev/v1/latest?base={base.upper()}'\n    if symbols:\n        url += '&symbols=' + ','.join(s.upper() for s in symbols)\n    return url",
             [asrt("assert rates_url('usd', ['eur', 'gbp']) == 'https://api.frankfurter.dev/v1/latest?base=USD&symbols=EUR,GBP'"), asrt("assert rates_url('EUR', []) == 'https://api.frankfurter.dev/v1/latest?base=EUR'")],
             ["','.join(...)", "upper()"]),
        task("l6_04_t2", "medium", "write", "Шаг 2. Конвертация",
             "Напишите `convert(amount, src, dst, rates, base)` с кросс-курсом (rates — курсы к base). Неизвестная валюта — ValueError `Неизвестная валюта: XXX`. Результат округлите до 2 знаков.",
             "def convert(amount, src, dst, rates, base):\n    def rate(c):\n        if c == base:\n            return 1.0\n        if c not in rates:\n            raise ValueError(f'Неизвестная валюта: {c}')\n        return rates[c]\n    return round(amount / rate(src) * rate(dst), 2)",
             [asrt("r = {'EUR': 0.86, 'RUB': 80.0}\nassert convert(100, 'USD', 'RUB', r, 'USD') == 8000.0\nassert convert(100, 'EUR', 'RUB', r, 'USD') == 9302.33\nassert convert(5, 'EUR', 'EUR', r, 'USD') == 5.0"),
              asrt("try:\n    convert(1, 'USD', 'XYZ', {}, 'USD')\n    assert False\nexcept ValueError as e:\n    assert str(e) == 'Неизвестная валюта: XYZ'")],
             ["Курс базовой валюты к самой себе = 1.", "amount / rate(src) * rate(dst)."]),
        task("l6_04_t3", "medium", "write", "Шаг 3. Получение курсов",
             "Напишите `fetch_rates(base, opener)`: opener(url) возвращает строку JSON-ответа (в приложении это urlopen, в тесте — имитация). Верните кортеж (date, rates). Если в ответе нет `rates` — ValueError.",
             "import json\n\ndef fetch_rates(base, opener):\n    data = json.loads(opener(f'https://api.frankfurter.dev/v1/latest?base={base}'))\n    if 'rates' not in data:\n        raise ValueError('Некорректный ответ API')\n    return data.get('date'), data['rates']",
             [asrt("seen = []\ndef op(url):\n    seen.append(url)\n    return '{\"amount\": 1.0, \"base\": \"USD\", \"date\": \"2026-11-27\", \"rates\": {\"EUR\": 0.86}}'\nassert fetch_rates('USD', op) == ('2026-11-27', {'EUR': 0.86})\nassert 'base=USD' in seen[0]"),
              asrt("try:\n    fetch_rates('USD', lambda url: '{\"message\": \"not found\"}')\n    assert False\nexcept ValueError:\n    pass")],
             ["json.loads(opener(url))"]),
        task("l6_04_t4", "hard", "practical", "Шаг 4. Кэш и оффлайн",
             """
             Класс `RatesService(opener, path)`: метод `get(base)` пытается загрузить свежие курсы (opener может бросить `OSError` при отсутствии сети), сохраняет их в JSON-файл path вместе с датой и base и возвращает `(date, rates, "online")`. Если сети нет — возвращает последние сохранённые курсы `(date, rates, "offline")`. Если и кэша нет — RuntimeError `Нет сети и сохранённых курсов`.
             """,
             "import json\n\nclass RatesService:\n    def __init__(self, opener, path):\n        self.opener = opener\n        self.path = path\n    def get(self, base):\n        try:\n            data = json.loads(self.opener(f'https://api.frankfurter.dev/v1/latest?base={base}'))\n            with open(self.path, 'w', encoding='utf-8') as f:\n                json.dump({'base': base, 'date': data['date'], 'rates': data['rates']}, f)\n            return data['date'], data['rates'], 'online'\n        except OSError:\n            try:\n                with open(self.path, encoding='utf-8') as f:\n                    c = json.load(f)\n                return c['date'], c['rates'], 'offline'\n            except (OSError, ValueError, KeyError):\n                raise RuntimeError('Нет сети и сохранённых курсов')",
             [asrt("import os\nif os.path.exists('rates.json'): os.remove('rates.json')\nnet = {'on': True}\ndef op(url):\n    if not net['on']:\n        raise OSError('нет сети')\n    return '{\"date\": \"2026-11-27\", \"rates\": {\"EUR\": 0.86}}'\ns = RatesService(op, 'rates.json')\nassert s.get('USD') == ('2026-11-27', {'EUR': 0.86}, 'online')\nnet['on'] = False\nassert s.get('USD') == ('2026-11-27', {'EUR': 0.86}, 'offline')"),
              asrt("import os\nif os.path.exists('none.json'): os.remove('none.json')\ndef op(url):\n    raise OSError\ntry:\n    RatesService(op, 'none.json').get('USD')\n    assert False\nexcept RuntimeError as e:\n    assert 'Нет сети' in str(e)")],
             ["URLError и TimeoutError — наследники OSError.", "Сначала try сети, в except — чтение кэша."]),
        task("l6_04_t5", "medium", "practical", "Шаг 5. Форматирование результата",
             "Напишите `format_result(amount, src, result, dst, date, mode)` → строка `100 USD = 8000.00 RUB (курс на 2026-11-27)`, а для mode == 'offline' добавьте в конце ` — без сети, сохранённый курс`. Суммы — с двумя знаками и пробелами между тысячами: `1 234.50`.",
             "def money(x):\n    return f'{x:,.2f}'.replace(',', ' ')\n\ndef format_result(amount, src, result, dst, date, mode):\n    s = f'{money(amount)} {src} = {money(result)} {dst} (курс на {date})'\n    if mode == 'offline':\n        s += ' — без сети, сохранённый курс'\n    return s",
             [asrt("assert format_result(100, 'USD', 8000, 'RUB', '2026-11-27', 'online') == '100.00 USD = 8 000.00 RUB (курс на 2026-11-27)'"),
              asrt("assert format_result(1234.5, 'EUR', 99.1, 'GBP', '2026-11-26', 'offline') == '1 234.50 EUR = 99.10 GBP (курс на 2026-11-26) — без сети, сохранённый курс'")],
             ["f\"{x:,.2f}\" даёт 1,234.50 — замените запятую на пробел."]),
    ],
    quiz=[
        q("Почему стоит показывать дату курса?", ["Так красивее", "Пользователь видит, насколько актуальны данные (особенно без сети)", "Этого требует Python"], 1, "Курсы меняются, а кэш может устареть."),
        q("Как посчитать EUR → RUB, если курсы даны к USD?", ["amount * rates['EUR'] * rates['RUB']", "amount / rates['EUR'] * rates['RUB']", "amount * rates['RUB']"], 1, "Сначала в USD, потом в RUB."),
        q("Что делать, если API недоступен?", ["Показать ошибку и закрыться", "Использовать последние сохранённые курсы и предупредить", "Выдумать курс"], 1, "Оффлайн-режим с честным предупреждением."),
        q("Какое исключение-родитель покрывает URLError и TimeoutError?", ["ValueError", "OSError", "KeyError"], 1, "Оба наследуют OSError."),
    ],
    sources=[src("Frankfurter API — документация", "https://frankfurter.dev/", "Открытый API, данные ЕЦБ"), docs("decimal — Decimal fixed point arithmetic", "library/decimal.html")],
))
L[-1]["examples"][0]["noRun"] = True

L.append(lesson(
    "l6_05", "Проект 5. Парсер данных", 30, project=True,
    summary="Извлечение данных из текста и HTML: re, html.parser, отчёты.",
    theory="""
    ## Что строим
    Парсер, который извлекает структурированные данные из «сырого» текста: email и телефоны из текста, ссылки и заголовки из HTML-страницы, и формирует отчёт в CSV/JSON.

    ## Инструменты стандартной библиотеки
    - **re** — регулярные выражения для поиска шаблонов в тексте.
    - **html.parser.HTMLParser** — разбор HTML по тегам.
    - csv/json — сохранение результата.

    ## Регулярные выражения — минимум
    - `\\d` — цифра, `\\w` — буква/цифра/_, `\\s` — пробел.
    - `+` — один и более, `*` — ноль и более, `?` — необязательно, `{2,4}` — от 2 до 4.
    - `[abc]` — один из символов, `( )` — группа.
    - `re.findall(шаблон, текст)` — все совпадения; `re.search` — первое; `re.sub` — замена.
    - Пишите шаблоны в сырых строках: `r"\\d+"`.

    ## Этика и законность парсинга сайтов
    - Проверяйте условия использования сайта и файл `robots.txt`.
    - Не перегружайте сервер: паузы между запросами.
    - Если есть официальный API — используйте его.
    - Не собирайте персональные данные без законных оснований.
    """ + PROJECT_TIP,
    examples=[
        ex("Регулярные выражения",
           """
           import re
           text = "Пишите: anna@mail.ru или support@python-academy.dev, тел. +7 900 123-45-67"
           emails = re.findall(r"[\\w.-]+@[\\w-]+\\.[a-z]+", text)
           digits = re.sub(r"\\D", "", text.split("тел.")[1])
           print(emails)
           print(digits)
           """,
           ["Модуль регулярных выражений.", "Исходный текст.", "Ищем все email.", "Убираем всё, кроме цифр, из части с телефоном.", "Найденные адреса.", "Только цифры телефона."],
           """
           ['anna@mail.ru', 'support@python-academy.dev']
           79001234567
           """,
           "\\D — любой символ, кроме цифры; re.sub заменил их на пустую строку."),
        ex("Разбор HTML",
           """
           from html.parser import HTMLParser

           class LinkParser(HTMLParser):
               def __init__(self):
                   super().__init__()
                   self.links = []
               def handle_starttag(self, tag, attrs):
                   if tag == "a":
                       self.links.append(dict(attrs).get("href"))

           p = LinkParser()
           p.feed('<p>Читать: <a href="https://docs.python.org">доки</a>, <a href="/news">новости</a></p>')
           print(p.links)
           """,
           ["Встроенный парсер HTML.", "Свой парсер на его основе.", "Конструктор…", "…вызываем родителя…", "…список ссылок.", "Вызывается на каждый открывающий тег.", "Если это ссылка…", "…сохраняем атрибут href.", "Создаём парсер.", "Передаём HTML.", "Результат."],
           "['https://docs.python.org', '/news']",
           "HTMLParser вызывает handle_starttag для каждого тега; attrs — список пар (имя, значение)."),
    ],
    note=note(
        "Проект: парсер",
        "Парсер извлекает структурированные данные из текста и HTML.",
        ["re.findall(r\"шаблон\", текст).",
         "\\d цифра, \\w буква, + один и более.",
         "HTMLParser: handle_starttag, handle_data.",
         "Результат — в CSV или JSON.",
         "Соблюдайте robots.txt и условия сайта."],
        'import re\nre.findall(r"\\d+", text)',
        """
        import re
        print(re.findall(r"\\d+", "в 2026 году 12 месяцев"))
        """,
        "['2026', '12']",
        ["Пишите шаблоны в r\"...\".", "Есть API — используйте API."]),
    tasks=[
        task("l6_05_t1", "easy", "write", "Шаг 1. Все числа",
             "Напишите `numbers(text)`, возвращающую список целых чисел (int), найденных в тексте, включая отрицательные (`-5`).",
             "import re\n\ndef numbers(text):\n    return [int(x) for x in re.findall(r'-?\\d+', text)]",
             [asrt("assert numbers('было 5, стало -3, всего 120') == [5, -3, 120]"), asrt("assert numbers('нет чисел') == []")], ["Шаблон r'-?\\d+'."]),
        task("l6_05_t2", "medium", "write", "Шаг 2. Email и домены",
             "Напишите `email_domains(text)` — словарь домен → количество адресов с этим доменом (адреса в любом регистре; домен приводите к нижнему). Порядок — по первому появлению.",
             "import re\n\ndef email_domains(text):\n    res = {}\n    for email in re.findall(r'[\\w.+-]+@([\\w-]+(?:\\.[\\w-]+)+)', text):\n        d = email.lower()\n        res[d] = res.get(d, 0) + 1\n    return res",
             [asrt("t = 'a@mail.ru, B@Mail.ru; c.d@gmail.com и e@sub.example.org'\nassert email_domains(t) == {'mail.ru': 2, 'gmail.com': 1, 'sub.example.org': 1}, email_domains(t)")],
             ["Группа ( ) в шаблоне — findall вернёт только её содержимое.", "Домен: части через точку."]),
        task("l6_05_t3", "medium", "write", "Шаг 3. Заголовки HTML",
             "Напишите класс `HeadingParser(HTMLParser)`, собирающий текст всех заголовков h1–h3 в список `self.headings` как пары (`h1`, `Текст`). Функция `headings(html)` возвращает этот список.",
             "from html.parser import HTMLParser\n\nclass HeadingParser(HTMLParser):\n    def __init__(self):\n        super().__init__()\n        self.headings = []\n        self.current = None\n    def handle_starttag(self, tag, attrs):\n        if tag in ('h1', 'h2', 'h3'):\n            self.current = [tag, '']\n    def handle_data(self, data):\n        if self.current:\n            self.current[1] += data\n    def handle_endtag(self, tag):\n        if self.current and tag == self.current[0]:\n            self.headings.append((tag, self.current[1].strip()))\n            self.current = None\n\ndef headings(html):\n    p = HeadingParser()\n    p.feed(html)\n    return p.headings",
             [asrt("h = '<h1>Python Academy</h1><p>текст</p><h2>Урок <b>1</b></h2><h4>нет</h4><h3> Итоги </h3>'\nassert headings(h) == [('h1', 'Python Academy'), ('h2', 'Урок 1'), ('h3', 'Итоги')], headings(h)")],
             ["Запоминайте текущий заголовок в handle_starttag.", "Накапливайте текст в handle_data, сохраняйте в handle_endtag."]),
        task("l6_05_t4", "hard", "practical", "Шаг 4. Парсер логов",
             """
             Строки лога: `2026-11-30 10:15:02 ERROR [db] Нет соединения`. Напишите `parse_log(text)` → список словарей `{"date", "time", "level", "module", "message"}` для корректных строк (некорректные пропускать), и `summary(entries)` → словарь уровень → количество, отсортированный по убыванию количества (при равенстве — по алфавиту уровня).
             """,
             "import re\n\nPATTERN = re.compile(r'^(\\d{4}-\\d{2}-\\d{2}) (\\d{2}:\\d{2}:\\d{2}) (\\w+) \\[(\\w+)\\] (.+)$')\n\ndef parse_log(text):\n    res = []\n    for line in text.splitlines():\n        m = PATTERN.match(line.strip())\n        if m:\n            d, t, lvl, mod, msg = m.groups()\n            res.append({'date': d, 'time': t, 'level': lvl, 'module': mod, 'message': msg})\n    return res\n\ndef summary(entries):\n    c = {}\n    for e in entries:\n        c[e['level']] = c.get(e['level'], 0) + 1\n    return dict(sorted(c.items(), key=lambda kv: (-kv[1], kv[0])))",
             [asrt("log = '''2026-11-30 10:15:02 ERROR [db] Нет соединения\nмусор\n2026-11-30 10:15:05 INFO [web] Запрос /\n2026-11-30 10:16:00 ERROR [web] Тайм-аут\n2026-11-30 10:17:00 WARNING [db] Медленно'''\ne = parse_log(log)\nassert len(e) == 4\nassert e[0] == {'date': '2026-11-30', 'time': '10:15:02', 'level': 'ERROR', 'module': 'db', 'message': 'Нет соединения'}\nassert list(summary(e).items()) == [('ERROR', 2), ('INFO', 1), ('WARNING', 1)]")],
             ["re.compile для шаблона с группами.", "m.groups() возвращает кортеж групп."]),
        task("l6_05_t5", "medium", "practical", "Шаг 5. Отчёт в CSV",
             "Напишите `to_csv(entries, path)`: записать список словарей в CSV с заголовком из ключей первого словаря (DictWriter). Для пустого списка — создать пустой файл. Верните число записанных строк данных.",
             "import csv\n\ndef to_csv(entries, path):\n    with open(path, 'w', newline='', encoding='utf-8') as f:\n        if not entries:\n            return 0\n        w = csv.DictWriter(f, fieldnames=list(entries[0]))\n        w.writeheader()\n        w.writerows(entries)\n    return len(entries)",
             [asrt("n = to_csv([{'a': 1, 'b': 'x'}, {'a': 2, 'b': 'y, z'}], 'r.csv')\nassert n == 2\nassert open('r.csv', encoding='utf-8').read().splitlines() == ['a,b', '1,x', '2,\"y, z\"']"),
              asrt("assert to_csv([], 'e.csv') == 0 and open('e.csv').read() == ''")],
             ["csv.DictWriter(f, fieldnames=...)", "writeheader(), writerows()."]),
    ],
    quiz=[
        q("Что означает \\d в регулярном выражении?", ["Буква", "Цифра", "Пробел"], 1, "\\d — digit."),
        q("Что вернёт re.findall, если в шаблоне есть одна группа ( )?", ["Полные совпадения", "Содержимое группы", "Количество совпадений"], 1, "findall возвращает группы."),
        q("Что нужно проверить перед парсингом сайта?", ["Цвет сайта", "Условия использования и robots.txt", "Ничего"], 1, "Парсинг должен быть законным и бережным."),
        qt("Что выведет код?", "['12', '7']", "\\d+ — последовательности цифр.", code="import re\nprint(re.findall(r'\\d+', 'a12b7'))"),
    ],
    sources=[docs("re — Regular expression operations", "library/re.html"), docs("Regular Expression HOWTO", "howto/regex.html"), docs("html.parser", "library/html.parser.html")],
))

L.append(lesson(
    "l6_06", "Проект 6. Приложение для работы с файлами", 30, project=True,
    summary="Органайзер файлов: pathlib, сортировка по типам, отчёт о размерах.",
    theory="""
    ## Что строим
    «Органайзер папки загрузок»: сканирует папку, раскладывает файлы по подпапкам по типу (Изображения, Документы, Архивы…), находит дубликаты по содержимому и показывает отчёт о занятом месте.

    ## pathlib — современная работа с путями
    ```
    from pathlib import Path
    p = Path("downloads")
    p.mkdir(exist_ok=True)               # создать папку
    for f in p.iterdir():                # содержимое
        print(f.name, f.suffix, f.stat().st_size)
    (p / "notes.txt").write_text("привет", encoding="utf-8")
    ```
    - `p / "имя"` — склейка путей.
    - `.name`, `.stem`, `.suffix` — имя, имя без расширения, расширение.
    - `.exists()`, `.is_file()`, `.is_dir()`.
    - `.rglob("*.txt")` — рекурсивный поиск.
    - `shutil.move`, `shutil.copy` — перемещение и копирование.

    ## Дубликаты
    Одинаковое содержимое — одинаковый хеш: `hashlib.sha256(data).hexdigest()`.

    ## Безопасность
    - Сначала «пробный запуск» (dry run): показать, что будет сделано, и только потом менять файлы.
    - Не перезаписывайте существующие файлы молча: добавляйте суффикс `(1)`.
    - В приложении все операции выполняются в песочнице.
    """ + PROJECT_TIP,
    examples=[
        ex("Создание и обход файлов",
           """
           from pathlib import Path
           root = Path("demo_files")
           root.mkdir(exist_ok=True)
           for name in ["photo.jpg", "report.pdf", "notes.txt"]:
               (root / name).write_text("данные " + name, encoding="utf-8")
           for f in sorted(root.iterdir()):
               print(f.name, f.suffix, f.stat().st_size > 0)
           """,
           ["Модуль путей.", "Путь к папке.", "Создаём папку (без ошибки, если есть).", "Для трёх имён…", "…создаём файл с текстом.", "Обходим содержимое по алфавиту…", "…имя, расширение и непустой ли файл."],
           """
           notes.txt .txt True
           photo.jpg .jpg True
           report.pdf .pdf True
           """,
           "Path / имя склеивает путь, write_text создаёт файл, iterdir перебирает содержимое папки."),
        ex("Хеш содержимого",
           """
           import hashlib
           a = hashlib.sha256("один и тот же текст".encode()).hexdigest()
           b = hashlib.sha256("один и тот же текст".encode()).hexdigest()
           c = hashlib.sha256("другой текст".encode()).hexdigest()
           print(a == b, a == c, len(a))
           """,
           ["Модуль хеширования.", "Хеш строки.", "Тот же текст.", "Другой текст.", "Сравниваем; длина хеша."],
           "True False 64",
           "Одинаковые данные дают одинаковый хеш — так находят дубликаты, даже если у файлов разные имена."),
    ],
    note=note(
        "Проект: файловый органайзер",
        "Органайзер сортирует файлы по типам, ищет дубликаты и считает занятое место.",
        ["from pathlib import Path.",
         "p / \"имя\", .name, .suffix, .stem.",
         "iterdir(), rglob(\"*\"), mkdir(exist_ok=True).",
         "shutil.move(src, dst).",
         "Дубликаты: hashlib.sha256(bytes).hexdigest().",
         "Сначала dry run!"],
        """
        for f in Path("папка").iterdir():
            if f.is_file():
                ...
        """,
        """
        from pathlib import Path
        p = Path("docs/report.final.pdf")
        print(p.name, p.stem, p.suffix, p.parent)
        """,
        "report.final.pdf report.final .pdf docs",
        ["Не перезаписывайте файлы молча.", "Размер: f.stat().st_size."]),
    tasks=[
        task("l6_06_t1", "easy", "write", "Шаг 1. Категория файла",
             "Напишите `category(filename)`: `.jpg .jpeg .png .gif` → `Изображения`, `.pdf .docx .txt .md` → `Документы`, `.zip .rar .7z` → `Архивы`, `.mp3 .wav` → `Музыка`, иначе `Другое`. Регистр расширения не важен.",
             "from pathlib import Path\n\nCATS = {\n    'Изображения': {'.jpg', '.jpeg', '.png', '.gif'},\n    'Документы': {'.pdf', '.docx', '.txt', '.md'},\n    'Архивы': {'.zip', '.rar', '.7z'},\n    'Музыка': {'.mp3', '.wav'},\n}\n\ndef category(filename):\n    ext = Path(filename).suffix.lower()\n    for name, exts in CATS.items():\n        if ext in exts:\n            return name\n    return 'Другое'",
             [asrt("assert category('IMG_001.JPG') == 'Изображения'\nassert category('отчёт.pdf') == 'Документы'\nassert category('backup.7z') == 'Архивы'\nassert category('song.mp3') == 'Музыка'\nassert category('setup.exe') == 'Другое'\nassert category('README') == 'Другое'")],
             ["Path(filename).suffix.lower()", "Словарь категория → множество расширений."]),
        task("l6_06_t2", "medium", "write", "Шаг 2. Человекочитаемый размер",
             "Напишите `human_size(n)`: байты → строка с единицами `Б, КБ, МБ, ГБ` (основание 1024), одна цифра после точки для КБ и больше: 500 → `500 Б`, 1536 → `1.5 КБ`, 1048576 → `1.0 МБ`.",
             "def human_size(n):\n    units = ['Б', 'КБ', 'МБ', 'ГБ', 'ТБ']\n    if n < 1024:\n        return f'{n} Б'\n    size = float(n)\n    i = 0\n    while size >= 1024 and i < len(units) - 1:\n        size /= 1024\n        i += 1\n    return f'{size:.1f} {units[i]}'",
             [asrt("assert human_size(500) == '500 Б'\nassert human_size(1536) == '1.5 КБ'\nassert human_size(1048576) == '1.0 МБ'\nassert human_size(3 * 1024 ** 3) == '3.0 ГБ'\nassert human_size(0) == '0 Б'")],
             ["Делите на 1024, пока размер ≥ 1024."]),
        task("l6_06_t3", "medium", "write", "Шаг 3. План сортировки (dry run)",
             "Напишите `plan(folder)`: для каждого файла (не папки) в folder возвращает пару (имя_файла, категория) — список, отсортированный по имени. Ничего не перемещайте. Функцию category напишите тоже (как в шаге 1, достаточно категорий Изображения/Документы/Другое).",
             "from pathlib import Path\n\ndef category(name):\n    ext = Path(name).suffix.lower()\n    if ext in ('.jpg', '.jpeg', '.png', '.gif'):\n        return 'Изображения'\n    if ext in ('.pdf', '.docx', '.txt', '.md'):\n        return 'Документы'\n    return 'Другое'\n\ndef plan(folder):\n    return sorted((f.name, category(f.name)) for f in Path(folder).iterdir() if f.is_file())",
             [asrt("from pathlib import Path\nimport shutil\nshutil.rmtree('plan_demo', ignore_errors=True)\nd = Path('plan_demo'); d.mkdir()\nfor n in ['b.png', 'a.txt', 'c.bin']:\n    (d / n).write_text('x')\n(d / 'sub').mkdir()\nassert plan('plan_demo') == [('a.txt', 'Документы'), ('b.png', 'Изображения'), ('c.bin', 'Другое')]\nassert sorted(p.name for p in d.iterdir()) == ['a.txt', 'b.png', 'c.bin', 'sub'], 'Файлы не должны перемещаться'")],
             ["Path(folder).iterdir() и f.is_file()."]),
        task("l6_06_t4", "hard", "practical", "Шаг 4. Сортировка файлов",
             "Напишите `organize(folder)`: переместить каждый файл в подпапку своей категории (создавая её). Если файл с таким именем уже есть в подпапке — добавить суффикс ` (1)`, ` (2)`… перед расширением. Вернуть словарь категория → число перемещённых файлов.",
             "from pathlib import Path\nimport shutil\n\ndef category(name):\n    ext = Path(name).suffix.lower()\n    if ext in ('.jpg', '.jpeg', '.png', '.gif'):\n        return 'Изображения'\n    if ext in ('.pdf', '.docx', '.txt', '.md'):\n        return 'Документы'\n    return 'Другое'\n\ndef unique_path(dst):\n    if not dst.exists():\n        return dst\n    i = 1\n    while True:\n        cand = dst.with_name(f'{dst.stem} ({i}){dst.suffix}')\n        if not cand.exists():\n            return cand\n        i += 1\n\ndef organize(folder):\n    folder = Path(folder)\n    counts = {}\n    for f in list(folder.iterdir()):\n        if not f.is_file():\n            continue\n        cat = category(f.name)\n        target_dir = folder / cat\n        target_dir.mkdir(exist_ok=True)\n        shutil.move(str(f), str(unique_path(target_dir / f.name)))\n        counts[cat] = counts.get(cat, 0) + 1\n    return counts",
             [asrt("from pathlib import Path\nimport shutil\nshutil.rmtree('org', ignore_errors=True)\nd = Path('org'); d.mkdir()\nfor n in ['a.jpg', 'b.pdf', 'c.txt', 'x.bin']:\n    (d / n).write_text(n)\n(d / 'Документы').mkdir()\n(d / 'Документы' / 'b.pdf').write_text('old')\nr = organize('org')\nassert r == {'Изображения': 1, 'Документы': 2, 'Другое': 1}, r\nassert (d / 'Документы' / 'b (1).pdf').read_text() == 'b.pdf'\nassert (d / 'Документы' / 'b.pdf').read_text() == 'old'\nassert sorted(p.name for p in d.iterdir() if p.is_file()) == []")],
             ["list(folder.iterdir()) — фиксируем список до перемещений.", "dst.with_name(f'{stem} ({i}){suffix}')."]),
        task("l6_06_t5", "hard", "practical", "Шаг 5. Поиск дубликатов",
             "Напишите `duplicates(folder)`: рекурсивно найти файлы с одинаковым содержимым (sha256). Вернуть список групп — каждая группа список имён файлов (относительных путей с `/`), отсортированный; группы отсортированы по первому имени. Группы из одного файла не включать.",
             "from pathlib import Path\nimport hashlib\n\ndef duplicates(folder):\n    folder = Path(folder)\n    groups = {}\n    for f in folder.rglob('*'):\n        if f.is_file():\n            h = hashlib.sha256(f.read_bytes()).hexdigest()\n            groups.setdefault(h, []).append(f.relative_to(folder).as_posix())\n    return sorted(sorted(g) for g in groups.values() if len(g) > 1)",
             [asrt("from pathlib import Path\nimport shutil\nshutil.rmtree('dup', ignore_errors=True)\nd = Path('dup'); (d / 'sub').mkdir(parents=True)\n(d / 'a.txt').write_text('X')\n(d / 'b.txt').write_text('Y')\n(d / 'sub' / 'copy_of_a.txt').write_text('X')\n(d / 'c.txt').write_text('Y')\n(d / 'u.txt').write_text('уникальный')\nassert duplicates('dup') == [['a.txt', 'sub/copy_of_a.txt'], ['b.txt', 'c.txt']], duplicates('dup')")],
             ["rglob('*') обходит папку рекурсивно.", "relative_to(folder).as_posix() — путь с /."]),
    ],
    quiz=[
        q("Что вернёт Path('a/b.txt').suffix?", ["b", ".txt", "a/b"], 1, "suffix — расширение с точкой."),
        q("Зачем dry run?", ["Ускорить программу", "Показать план изменений до реального перемещения файлов", "Удалить файлы"], 1, "Безопасность прежде всего."),
        q("Как найти дубликаты с разными именами?", ["Сравнить имена", "Сравнить хеши содержимого", "Сравнить даты"], 1, "Одинаковое содержимое — одинаковый хеш."),
        qt("Что выведет код?", "report", "stem — имя без расширения.", code="from pathlib import Path\nprint(Path('docs/report.pdf').stem)"),
    ],
    sources=[docs("pathlib — Object-oriented filesystem paths", "library/pathlib.html"), docs("shutil", "library/shutil.html"), docs("hashlib", "library/hashlib.html")],
))

L.append(lesson(
    "l6_07", "Проект 7. Telegram-бот", 35, project=True,
    summary="Бот на Telegram Bot API: getUpdates, sendMessage, команды и состояние.",
    theory="""
    ## Что строим
    Telegram-бот «Помощник по Python»: отвечает на команды `/start`, `/help`, `/tip` (совет дня), `/quiz` (вопрос с проверкой ответа) и хранит прогресс пользователя.

    ## Как работает Telegram Bot API
    1. Создайте бота у **@BotFather** в Telegram — он выдаст **токен**. Токен — секрет: храните его в переменной окружения, не публикуйте.
    2. Все методы вызываются HTTPS-запросами: `https://api.telegram.org/bot<ТОКЕН>/МЕТОД`.
    3. **getUpdates** — получить новые сообщения (long polling, параметры `offset`, `timeout`).
    4. **sendMessage** — отправить ответ (`chat_id`, `text`).

    Пример ответа getUpdates:
    ```
    {"ok": true, "result": [{"update_id": 101,
      "message": {"chat": {"id": 555}, "text": "/start", "from": {"first_name": "Аня"}}}]}
    ```
    После обработки обновления следующий запрос делают с `offset = update_id + 1`, чтобы не получать его снова.

    ## Архитектура
    - **Транспорт**: функции `get_updates(offset)` и `send_message(chat_id, text)` — HTTP.
    - **Логика**: `handle_message(text, user_state)` → текст ответа. Логика не знает про HTTP — её легко тестировать.
    - **Состояние**: словарь chat_id → данные пользователя (в реальном боте — SQLite).
    - **Цикл**: получить обновления → обработать → отправить ответы → сдвинуть offset.

    На компьютере для ботов часто используют библиотеки python-telegram-bot или aiogram, но принцип тот же.
    """ + PROJECT_TIP,
    examples=[
        ex("Транспорт: запросы к Bot API (нужны интернет и токен)",
           """
           import json, os
           from urllib.request import urlopen
           from urllib.parse import urlencode
           TOKEN = os.environ.get("BOT_TOKEN", "")
           API = f"https://api.telegram.org/bot{TOKEN}/"
           def call(method, **params):
               with urlopen(API + method + "?" + urlencode(params), timeout=35) as r:
                   return json.loads(r.read().decode())
           def send_message(chat_id, text):
               return call("sendMessage", chat_id=chat_id, text=text)
           def get_updates(offset):
               return call("getUpdates", offset=offset, timeout=30)["result"]
           """,
           ["Модули.", "Запрос.", "Кодирование параметров.", "Токен — только из переменной окружения.", "Базовый адрес API.", "Универсальный вызов метода…", "…GET-запрос с параметрами…", "…разбор JSON.", "Отправка сообщения.", "Метод sendMessage.", "Получение обновлений…", "…long polling до 30 секунд."],
           "",
           "Этот код — «транспорт». Запускайте его на компьютере с настоящим токеном от @BotFather."),
        ex("Логика без сети",
           """
           def handle_message(text, state):
               if text == "/start":
                   state["score"] = 0
                   return "Привет! Я помогу учить Python. /help — команды"
               if text == "/help":
                   return "/tip — совет, /quiz — вопрос"
               return "Не понимаю. Напишите /help"

           st = {}
           for msg in ["/start", "/help", "привет"]:
               print(handle_message(msg, st))
           print(st)
           """,
           ["Обработчик принимает текст и состояние пользователя.", "Команда /start…", "…сбрасывает счёт…", "…и приветствует.", "Команда /help…", "…список команд.", "Остальное.", "Состояние одного пользователя.", "Имитируем три сообщения…", "…и выводим ответы.", "Состояние изменилось."],
           """
           Привет! Я помогу учить Python. /help — команды
           /tip — совет, /quiz — вопрос
           Не понимаю. Напишите /help
           {'score': 0}
           """,
           "Логика отделена от HTTP, поэтому её можно проверить без интернета и токена."),
    ],
    note=note(
        "Проект: Telegram-бот",
        "Telegram-бот получает сообщения методом getUpdates и отвечает методом sendMessage Bot API.",
        ["Токен от @BotFather — в переменной окружения.",
         "https://api.telegram.org/bot<TOKEN>/МЕТОД.",
         "getUpdates(offset, timeout) — long polling.",
         "offset = последний update_id + 1.",
         "sendMessage(chat_id, text).",
         "Логика отдельно от транспорта."],
        """
        offset = 0
        while True:
            for upd in get_updates(offset):
                offset = upd["update_id"] + 1
                ...
        """,
        """
        upd = {"update_id": 7, "message": {"chat": {"id": 1}, "text": "/start"}}
        print(upd["message"]["chat"]["id"], upd["update_id"] + 1)
        """,
        "1 8",
        ["Токен не публикуйте!", "Обрабатывайте сообщения без text (фото, стикеры)."]),
    tasks=[
        task("l6_07_t1", "easy", "write", "Шаг 1. Разбор обновления",
             "Напишите `extract(update)` → кортеж (chat_id, text, first_name) из словаря обновления Telegram. Если нет message или text — вернуть None.",
             "def extract(update):\n    msg = update.get('message')\n    if not msg or 'text' not in msg:\n        return None\n    return msg['chat']['id'], msg['text'], msg.get('from', {}).get('first_name', '')",
             [asrt("u = {'update_id': 1, 'message': {'chat': {'id': 555}, 'text': '/start', 'from': {'first_name': 'Аня'}}}\nassert extract(u) == (555, '/start', 'Аня')"),
              asrt("assert extract({'update_id': 2, 'message': {'chat': {'id': 1}, 'sticker': {}}}) is None\nassert extract({'update_id': 3, 'edited_message': {}}) is None")],
             ["update.get('message')", "Стикеры и фото не имеют поля text."]),
        task("l6_07_t2", "medium", "write", "Шаг 2. Команды",
             """
             Напишите `parse_command(text)` → (команда, аргументы-строка) для текста, начинающегося с `/`: `/tip python` → (`tip`, `python`), `/start@MyBot` → (`start`, ``). Для обычного текста → (None, text).
             """,
             "def parse_command(text):\n    if not text.startswith('/'):\n        return None, text\n    head, _, args = text.partition(' ')\n    cmd = head[1:].split('@')[0].lower()\n    return cmd, args.strip()",
             [asrt("assert parse_command('/tip python') == ('tip', 'python')\nassert parse_command('/start@MyBot') == ('start', '')\nassert parse_command('привет') == (None, 'привет')\nassert parse_command('/HELP  ') == ('help', '')")],
             ["partition(' ') отделяет команду от аргументов.", "split('@')[0] убирает имя бота."]),
        task("l6_07_t3", "hard", "practical", "Шаг 3. Логика бота с викториной",
             """
             Напишите `handle(text, state)` → ответ бота. state — словарь пользователя.
             - `/start` → сбросить `state` в `{"score": 0, "quiz": None}`, ответ `Привет! /quiz — вопрос, /score — счёт`;
             - `/quiz` → задать вопрос `Сколько будет 2 ** 3?`, запомнить ответ `8` в state["quiz"], ответ — текст вопроса;
             - `/score` → `Счёт: N`;
             - любой другой текст при активном вопросе: правильный → `Верно! +1`, score += 1; неправильный → `Неверно, правильно: 8`; вопрос закрывается;
             - иначе → `Не понимаю. /quiz — вопрос`.
             """,
             "def handle(text, state):\n    if text == '/start':\n        state.clear()\n        state.update({'score': 0, 'quiz': None})\n        return 'Привет! /quiz — вопрос, /score — счёт'\n    state.setdefault('score', 0)\n    state.setdefault('quiz', None)\n    if text == '/quiz':\n        state['quiz'] = '8'\n        return 'Сколько будет 2 ** 3?'\n    if text == '/score':\n        return f\"Счёт: {state['score']}\"\n    if state['quiz'] is not None:\n        right = state['quiz']\n        state['quiz'] = None\n        if text.strip() == right:\n            state['score'] += 1\n            return 'Верно! +1'\n        return f'Неверно, правильно: {right}'\n    return 'Не понимаю. /quiz — вопрос'",
             [asrt("s = {}\nassert handle('/start', s).startswith('Привет')\nassert handle('/quiz', s) == 'Сколько будет 2 ** 3?'\nassert handle('8', s) == 'Верно! +1'\nassert handle('/quiz', s) and handle('6', s) == 'Неверно, правильно: 8'\nassert handle('/score', s) == 'Счёт: 1'\nassert handle('что?', s) == 'Не понимаю. /quiz — вопрос'"),
              asrt("s = {}\nassert handle('/score', s) == 'Счёт: 0'", hidden=True)],
             ["Храните ожидаемый ответ в state['quiz'].", "После ответа закрывайте вопрос: state['quiz'] = None."]),
        task("l6_07_t4", "hard", "practical", "Шаг 4. Цикл обработки",
             """
             Напишите `process(updates, states, send)`: для каждого обновления (список словарей Telegram) извлечь chat_id и text (пропускать без текста), получить ответ функцией `reply(text, state)` (напишите простую: `/start` → `Привет, ИМЯ!`, иначе эхо `Вы написали: TEXT`), вызвать `send(chat_id, ответ)`. У каждого chat_id — своё состояние в словаре states. Вернуть новый offset (максимальный update_id + 1, или None, если обновлений нет).
             """,
             "def reply(text, name, state):\n    state['count'] = state.get('count', 0) + 1\n    if text == '/start':\n        return f'Привет, {name}!'\n    return f'Вы написали: {text}'\n\ndef process(updates, states, send):\n    offset = None\n    for u in updates:\n        offset = u['update_id'] + 1 if offset is None else max(offset, u['update_id'] + 1)\n        msg = u.get('message')\n        if not msg or 'text' not in msg:\n            continue\n        chat_id = msg['chat']['id']\n        name = msg.get('from', {}).get('first_name', '')\n        state = states.setdefault(chat_id, {})\n        send(chat_id, reply(msg['text'], name, state))\n    return offset",
             [asrt("sent = []\nups = [\n {'update_id': 10, 'message': {'chat': {'id': 1}, 'text': '/start', 'from': {'first_name': 'Аня'}}},\n {'update_id': 11, 'message': {'chat': {'id': 2}, 'sticker': {}}},\n {'update_id': 12, 'message': {'chat': {'id': 1}, 'text': 'урок', 'from': {'first_name': 'Аня'}}},\n]\nst = {}\nassert process(ups, st, lambda c, t: sent.append((c, t))) == 13\nassert sent == [(1, 'Привет, Аня!'), (1, 'Вы написали: урок')]\nassert st[1]['count'] == 2 and 2 not in st"),
              asrt("assert process([], {}, print) is None")],
             ["states.setdefault(chat_id, {}) — состояние пользователя.", "offset = max(update_id) + 1."]),
        task("l6_07_t5", "medium", "fix", "Шаг 5. Токен в коде",
             "Функция `api_url(method)` строит адрес Bot API, но токен записан прямо в коде. Перепишите: брать токен из `os.environ['BOT_TOKEN']`; если его нет — RuntimeError `Не задан BOT_TOKEN`.",
             "import os\n\ndef api_url(method):\n    token = os.environ.get('BOT_TOKEN')\n    if not token:\n        raise RuntimeError('Не задан BOT_TOKEN')\n    return f'https://api.telegram.org/bot{token}/{method}'",
             [asrt("import os\nos.environ['BOT_TOKEN'] = '123:ABC'\nassert api_url('getMe') == 'https://api.telegram.org/bot123:ABC/getMe'"),
              asrt("import os\nos.environ.pop('BOT_TOKEN', None)\ntry:\n    api_url('getMe')\n    assert False\nexcept RuntimeError as e:\n    assert str(e) == 'Не задан BOT_TOKEN'")],
             ["os.environ.get('BOT_TOKEN')"],
             starter="def api_url(method):\n    token = '123456:ABC-SECRET'\n    return f'https://api.telegram.org/bot{token}/{method}'"),
    ],
    quiz=[
        q("Где получить токен бота?", ["В настройках Telegram", "У @BotFather", "На сайте Python"], 1, "BotFather создаёт ботов и выдаёт токены."),
        q("Зачем передавать offset в getUpdates?", ["Чтобы не получать уже обработанные обновления", "Для скорости", "Для авторизации"], 0, "offset = последний update_id + 1."),
        q("Какой метод отправляет сообщение?", ["postMessage", "sendMessage", "reply"], 1, "sendMessage(chat_id, text)."),
        q("Почему логику бота выносят в отдельную функцию?", ["Так короче", "Её можно тестировать без сети и токена", "Telegram этого требует"], 1, "Разделение транспорта и логики."),
    ],
    sources=[src("Telegram Bot API", "https://core.telegram.org/bots/api", "© Telegram"), src("Telegram: Bots — An introduction for developers", "https://core.telegram.org/bots", "© Telegram")],
))
L[-1]["examples"][0]["noRun"] = True

L.append(lesson(
    "l6_08", "Проект 8. REST API на Python", 35, project=True,
    summary="Собственный REST API на http.server: маршруты, JSON, коды ответов.",
    theory="""
    ## Что строим
    REST API «Заметки» на стандартной библиотеке (`http.server`): `GET /notes`, `GET /notes/ID`, `POST /notes`, `DELETE /notes/ID`, ответы в JSON с правильными кодами статуса и валидацией данных.

    ## Почему http.server
    Он есть везде и показывает, как всё устроено «внутри». В реальных проектах используют фреймворки **FastAPI**, **Flask**, **Django** — они делают то же самое удобнее, но принцип тот же: маршрут → обработчик → ответ.

    ## Архитектура
    - **Хранилище**: `NoteStore` — словарь заметок (позже — SQLite).
    - **Маршрутизатор**: `route(method, path, body)` → (status, payload). Чистая функция без сети — её легко тестировать.
    - **HTTP-слой**: класс `Handler(BaseHTTPRequestHandler)` читает запрос, вызывает route, пишет JSON-ответ.

    ## Валидация
    Проверяйте входные данные: тело — корректный JSON, обязательные поля есть, типы верные, длина в пределах. Ошибка → 400 с понятным описанием: `{"error": "Поле text обязательно"}`.

    ## Запуск на компьютере
    ```
    python server.py
    curl http://localhost:8000/notes
    curl -X POST -d '{"text": "Привет"}' http://localhost:8000/notes
    ```
    """ + PROJECT_TIP,
    examples=[
        ex("HTTP-слой (запускается на компьютере)",
           """
           import json
           from http.server import BaseHTTPRequestHandler, HTTPServer
           class Handler(BaseHTTPRequestHandler):
               def _send(self, status, payload):
                   body = json.dumps(payload, ensure_ascii=False).encode()
                   self.send_response(status)
                   self.send_header("Content-Type", "application/json; charset=utf-8")
                   self.end_headers()
                   self.wfile.write(body)
               def do_GET(self):
                   self._send(*route("GET", self.path, None))
               def do_POST(self):
                   raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
                   self._send(*route("POST", self.path, raw.decode()))
           HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
           """,
           ["JSON.", "Классы встроенного HTTP-сервера.", "Обработчик запросов.", "Вспомогательный метод ответа…", "…тело — JSON-байты…", "…код статуса…", "…заголовок типа…", "…конец заголовков…", "…тело.", "GET-запрос…", "…передаём маршрутизатору.", "POST-запрос…", "…читаем тело по Content-Length…", "…и передаём маршрутизатору.", "Запускаем сервер на порту 8000."],
           "",
           "Это HTTP-слой: он только переводит запросы в вызов route и обратно. В учебной песочнице сервер не запускаем — выполните код на компьютере."),
        ex("Маршрутизатор как чистая функция",
           """
           import json
           notes = {1: {"id": 1, "text": "Первая"}}
           def route(method, path, body):
               parts = path.strip("/").split("/")
               if parts[0] != "notes":
                   return 404, {"error": "Не найдено"}
               if method == "GET" and len(parts) == 1:
                   return 200, list(notes.values())
               if method == "GET":
                   n = notes.get(int(parts[1]))
                   return (200, n) if n else (404, {"error": "Нет заметки"})
               return 405, {"error": "Метод не поддерживается"}
           print(route("GET", "/notes", None))
           print(route("GET", "/notes/7", None))
           """,
           ["JSON.", "Хранилище.", "Маршрутизатор.", "Части пути.", "Неизвестный ресурс…", "…404.", "Список…", "…200.", "Одна заметка…", "…200 или 404.", "Остальное…", "…405.", "Проверяем.", "Несуществующая заметка."],
           """
           (200, [{'id': 1, 'text': 'Первая'}])
           (404, {'error': 'Нет заметки'})
           """,
           "route не зависит от сети: возвращает код и данные. HTTP-слой превращает их в ответ."),
    ],
    note=note(
        "Проект: REST API",
        "REST API — сервер, обрабатывающий HTTP-запросы к ресурсам и отвечающий JSON с кодами статуса.",
        ["Маршрут: метод + путь → обработчик.",
         "route(method, path, body) → (status, payload).",
         "BaseHTTPRequestHandler: do_GET, do_POST.",
         "Ответ: send_response, send_header, wfile.write.",
         "Валидация → 400 {\"error\": ...}.",
         "FastAPI/Flask — то же, удобнее."],
        """
        def do_GET(self):
            status, data = route("GET", self.path, None)
            self._send(status, data)
        """,
        """
        import json
        print(json.dumps({"error": "Поле text обязательно"}, ensure_ascii=False))
        """,
        '{"error": "Поле text обязательно"}',
        ["Не доверяйте входным данным.", "Сервер слушает 127.0.0.1 — только локально."]),
    tasks=[
        task("l6_08_t1", "easy", "write", "Шаг 1. Валидация заметки",
             "Напишите `validate_note(body)`: body — строка JSON. Вернуть текст заметки (str, без пробелов по краям). Ошибки → ValueError: некорректный JSON — `Некорректный JSON`, нет поля text или оно не строка/пустое — `Поле text обязательно`, длина больше 500 — `Слишком длинная заметка`.",
             "import json\n\ndef validate_note(body):\n    try:\n        data = json.loads(body)\n    except (json.JSONDecodeError, TypeError):\n        raise ValueError('Некорректный JSON')\n    text = data.get('text') if isinstance(data, dict) else None\n    if not isinstance(text, str) or not text.strip():\n        raise ValueError('Поле text обязательно')\n    if len(text) > 500:\n        raise ValueError('Слишком длинная заметка')\n    return text.strip()",
             [asrt("assert validate_note('{\"text\": \"  Привет  \"}') == 'Привет'"),
              asrt("def msg(b):\n    try:\n        validate_note(b)\n    except ValueError as e:\n        return str(e)\nassert msg('{плохо') == 'Некорректный JSON'\nassert msg('{}') == 'Поле text обязательно'\nassert msg('{\"text\": 5}') == 'Поле text обязательно'\nassert msg('{\"text\": \"' + 'а' * 501 + '\"}') == 'Слишком длинная заметка'\nassert msg('[1]') == 'Поле text обязательно'")],
             ["json.loads внутри try.", "isinstance(text, str)."]),
        task("l6_08_t2", "medium", "write", "Шаг 2. Хранилище",
             "Класс `NoteStore`: `create(text)` → заметка `{\"id\": N, \"text\": text}` (id с 1, без повторов даже после удаления), `get(id)` → заметка или None, `all()` → список по возрастанию id, `delete(id)` → True/False.",
             "class NoteStore:\n    def __init__(self):\n        self.notes = {}\n        self.next_id = 1\n    def create(self, text):\n        note = {'id': self.next_id, 'text': text}\n        self.notes[self.next_id] = note\n        self.next_id += 1\n        return note\n    def get(self, id):\n        return self.notes.get(id)\n    def all(self):\n        return [self.notes[k] for k in sorted(self.notes)]\n    def delete(self, id):\n        return self.notes.pop(id, None) is not None",
             [asrt("s = NoteStore()\na = s.create('A'); b = s.create('B')\nassert a == {'id': 1, 'text': 'A'} and s.get(2) == b\nassert s.delete(1) and not s.delete(1)\nassert s.create('C')['id'] == 3\nassert [n['id'] for n in s.all()] == [2, 3]\nassert s.get(1) is None")],
             ["Счётчик next_id не уменьшается при удалении."]),
        task("l6_08_t3", "hard", "practical", "Шаг 3. Маршрутизатор",
             """
             Напишите `route(store, method, path, body)` → (status, payload):
             - `GET /notes` → 200, список; `GET /notes/ID` → 200 или 404 `{"error": "Нет заметки"}`;
             - `POST /notes` → 201, созданная заметка; ошибка валидации → 400 `{"error": сообщение}`;
             - `DELETE /notes/ID` → 204, None или 404;
             - ID не число → 400 `{"error": "Неверный id"}`; другой путь → 404 `{"error": "Не найдено"}`; другой метод → 405 `{"error": "Метод не поддерживается"}`.
             Включите в решение NoteStore и validate_note (из шагов 1–2).
             """,
             "import json\n\ndef validate_note(body):\n    try:\n        data = json.loads(body)\n    except (json.JSONDecodeError, TypeError):\n        raise ValueError('Некорректный JSON')\n    text = data.get('text') if isinstance(data, dict) else None\n    if not isinstance(text, str) or not text.strip():\n        raise ValueError('Поле text обязательно')\n    if len(text) > 500:\n        raise ValueError('Слишком длинная заметка')\n    return text.strip()\n\nclass NoteStore:\n    def __init__(self):\n        self.notes, self.next_id = {}, 1\n    def create(self, text):\n        n = {'id': self.next_id, 'text': text}\n        self.notes[self.next_id] = n\n        self.next_id += 1\n        return n\n    def get(self, id):\n        return self.notes.get(id)\n    def all(self):\n        return [self.notes[k] for k in sorted(self.notes)]\n    def delete(self, id):\n        return self.notes.pop(id, None) is not None\n\ndef route(store, method, path, body):\n    parts = path.strip('/').split('/')\n    if parts[0] != 'notes' or len(parts) > 2:\n        return 404, {'error': 'Не найдено'}\n    if len(parts) == 1:\n        if method == 'GET':\n            return 200, store.all()\n        if method == 'POST':\n            try:\n                return 201, store.create(validate_note(body))\n            except ValueError as e:\n                return 400, {'error': str(e)}\n        return 405, {'error': 'Метод не поддерживается'}\n    if not parts[1].isdigit():\n        return 400, {'error': 'Неверный id'}\n    nid = int(parts[1])\n    if method == 'GET':\n        n = store.get(nid)\n        return (200, n) if n else (404, {'error': 'Нет заметки'})\n    if method == 'DELETE':\n        return (204, None) if store.delete(nid) else (404, {'error': 'Нет заметки'})\n    return 405, {'error': 'Метод не поддерживается'}",
             [asrt("s = NoteStore()\nassert route(s, 'GET', '/notes', None) == (200, [])\nassert route(s, 'POST', '/notes', '{\"text\": \"Урок\"}') == (201, {'id': 1, 'text': 'Урок'})\nassert route(s, 'POST', '/notes', '{}') == (400, {'error': 'Поле text обязательно'})\nassert route(s, 'GET', '/notes/1', None) == (200, {'id': 1, 'text': 'Урок'})\nassert route(s, 'GET', '/notes/abc', None) == (400, {'error': 'Неверный id'})\nassert route(s, 'DELETE', '/notes/1', None) == (204, None)\nassert route(s, 'DELETE', '/notes/1', None) == (404, {'error': 'Нет заметки'})\nassert route(s, 'GET', '/users', None) == (404, {'error': 'Не найдено'})\nassert route(s, 'PUT', '/notes', None) == (405, {'error': 'Метод не поддерживается'})")],
             ["Сначала разберите путь, потом метод.", "parts[1].isdigit() — проверка id."]),
        task("l6_08_t4", "medium", "write", "Шаг 4. Формирование ответа",
             "Напишите `build_response(status, payload)` → кортеж (строка статуса, заголовки-словарь, тело-байты). Строка статуса — `HTTP/1.1 201 Created` (используйте `http.HTTPStatus(status).phrase`). Для payload None тело пустое и без Content-Type; иначе JSON (ensure_ascii=False, UTF-8), заголовки `Content-Type: application/json; charset=utf-8` и `Content-Length`.",
             "import json\nfrom http import HTTPStatus\n\ndef build_response(status, payload):\n    line = f'HTTP/1.1 {status} {HTTPStatus(status).phrase}'\n    if payload is None:\n        return line, {'Content-Length': '0'}, b''\n    body = json.dumps(payload, ensure_ascii=False).encode('utf-8')\n    return line, {'Content-Type': 'application/json; charset=utf-8', 'Content-Length': str(len(body))}, body",
             [asrt("l, h, b = build_response(201, {'id': 1, 'text': 'Ок'})\nassert l == 'HTTP/1.1 201 Created'\nassert h['Content-Type'] == 'application/json; charset=utf-8'\nassert b == '{\"id\": 1, \"text\": \"Ок\"}'.encode() and h['Content-Length'] == str(len(b))"),
              asrt("assert build_response(204, None) == ('HTTP/1.1 204 No Content', {'Content-Length': '0'}, b'')"),
              asrt("assert build_response(404, {'error': 'x'})[0] == 'HTTP/1.1 404 Not Found'")],
             ["HTTPStatus(404).phrase == 'Not Found'.", "Content-Length — длина в байтах, не в символах."]),
        predict("l6_08_t5", "easy", "Коды статуса", "from http import HTTPStatus\nfor code in (200, 201, 400, 404, 405):\n    print(code, HTTPStatus(code).phrase)",
                "200 OK\n201 Created\n400 Bad Request\n404 Not Found\n405 Method Not Allowed", ["HTTPStatus знает стандартные фразы."], "Это стандартные названия кодов HTTP."),
    ],
    quiz=[
        q("Какой код вернуть при некорректных данных в POST?", ["200", "400", "500"], 1, "400 Bad Request."),
        q("Зачем выделять route в чистую функцию?", ["Так быстрее работает сервер", "Её можно тестировать без запуска сервера", "Так требует http.server"], 1, "Логика отделена от сети."),
        q("Какой фреймворк используют для API в реальных проектах?", ["FastAPI или Flask", "Tkinter", "pandas"], 0, "FastAPI, Flask, Django."),
        q("Что означает 405?", ["Не найдено", "Метод не поддерживается для ресурса", "Нет доступа"], 1, "405 Method Not Allowed."),
    ],
    sources=[docs("http.server — HTTP servers", "library/http.server.html"), docs("http.HTTPStatus", "library/http.html#http.HTTPStatus"), src("FastAPI documentation", "https://fastapi.tiangolo.com/", "MIT License")],
))
L[-1]["examples"][0]["noRun"] = True

L.append(lesson(
    "l6_09", "Проект 9. Простой Backend", 40, project=True,
    summary="Backend сервиса привычек: слои, SQLite, бизнес-логика, авторизация по токену.",
    theory="""
    ## Что строим
    Backend трекера привычек: пользователи, привычки, отметки выполнения, статистика и серия дней — как огонёк 🔥 в этом приложении. Данные — в SQLite, доступ — по токену.

    ## Слоистая архитектура (как в настоящих проектах)
    1. **Repository (данные)** — SQL-запросы к SQLite. Только он знает про базу данных.
    2. **Service (бизнес-логика)** — правила: нельзя отметить привычку дважды за день, расчёт серии, проверка владельца.
    3. **API (интерфейс)** — маршруты/обработчики. Проверяет токен, вызывает сервис, формирует ответ.

    Зависимости направлены внутрь: API → Service → Repository. Сервис можно тестировать с базой в памяти (`:memory:`).

    ## Авторизация по токену
    При регистрации пользователь получает случайный токен (`secrets.token_hex(16)`). Каждый запрос передаёт его в заголовке `Authorization: Bearer <токен>`. Сервер находит пользователя по токену. В БД хранят **хеш** токена, а не сам токен.

    ## Расчёт серии
    Серия — количество подряд идущих дней с отметкой, заканчивающихся сегодня или вчера. Если вчера пропущен и сегодня не отмечено — серия 0.

    ## Даты
    Храните даты в формате ISO `ГГГГ-ММ-ДД` — их удобно сравнивать и сортировать как строки.
    """ + PROJECT_TIP,
    examples=[
        ex("Схема базы данных",
           """
           import sqlite3
           db = sqlite3.connect(":memory:")
           db.executescript('''
           CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, token_hash TEXT UNIQUE);
           CREATE TABLE habits (id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id), title TEXT NOT NULL);
           CREATE TABLE checks (habit_id INTEGER REFERENCES habits(id), day TEXT, PRIMARY KEY (habit_id, day));
           ''')
           print([r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")])
           """,
           ["Модуль.", "БД в памяти.", "Несколько команд сразу…", "…пользователи (хеш токена уникален)…", "…привычки пользователя…", "…отметки: пара (привычка, день) уникальна…", "…конец скрипта.", "Список таблиц."],
           "['checks', 'habits', 'users']",
           "PRIMARY KEY (habit_id, day) не даст отметить одну привычку дважды в один день — правило защищено на уровне БД."),
        ex("Расчёт серии",
           """
           from datetime import date, timedelta
           def streak(days, today):
               marked = set(days)
               d = today if today in marked else today - timedelta(days=1)
               count = 0
               while d in marked:
                   count += 1
                   d -= timedelta(days=1)
               return count
           t = date(2026, 11, 30)
           print(streak([date(2026, 11, 28), date(2026, 11, 29)], t))
           print(streak([date(2026, 11, 27)], t))
           """,
           ["Даты.", "Функция серии.", "Множество отмеченных дней.", "Начинаем с сегодня или со вчера.", "Счётчик.", "Пока день отмечен…", "…считаем…", "…и идём назад.", "Результат.", "Сегодня.", "Вчера и позавчера отмечены, сегодня ещё нет — серия 2.", "Последняя отметка 3 дня назад — серия прервана."],
           """
           2
           0
           """,
           "Если сегодня ещё не занимались, серия не сгорает, пока не прошёл весь день — поэтому начинаем со вчерашнего дня."),
    ],
    note=note(
        "Проект: Backend",
        "Backend — серверная часть с хранением данных, бизнес-логикой и API.",
        ["Слои: API → Service → Repository.",
         "Repository — только SQL.",
         "Service — правила и проверки.",
         "Токен: secrets.token_hex, в БД — sha256-хеш.",
         "Даты — ISO-строки ГГГГ-ММ-ДД.",
         "Серия — подряд дни до сегодня/вчера."],
        """
        class HabitService:
            def __init__(self, repo):
                self.repo = repo
            def check(self, user_id, habit_id, day): ...
        """,
        """
        import hashlib
        h = hashlib.sha256("токен".encode()).hexdigest()
        print(len(h))
        """,
        "64",
        ["Не храните токены в открытом виде.", "Проверяйте, что привычка принадлежит пользователю."]),
    tasks=[
        task("l6_09_t1", "easy", "write", "Шаг 1. Серия дней",
             "Напишите `streak(days, today)`: days — список строк ISO-дат (могут повторяться, в любом порядке), today — строка. Верните текущую серию, как в примере.",
             "from datetime import date, timedelta\n\ndef streak(days, today):\n    marked = {date.fromisoformat(d) for d in days}\n    t = date.fromisoformat(today)\n    d = t if t in marked else t - timedelta(days=1)\n    count = 0\n    while d in marked:\n        count += 1\n        d -= timedelta(days=1)\n    return count",
             [asrt("assert streak(['2026-11-28', '2026-11-29', '2026-11-30'], '2026-11-30') == 3"), asrt("assert streak(['2026-11-29', '2026-11-28'], '2026-11-30') == 2"),
              asrt("assert streak(['2026-11-27'], '2026-11-30') == 0 and streak([], '2026-11-30') == 0"), asrt("assert streak(['2026-02-28', '2026-03-01'], '2026-03-01') == 2"), asrt("assert streak(['2026-11-30', '2026-11-30'], '2026-11-30') == 1", hidden=True)],
             ["date.fromisoformat", "Множество убирает повторы."]),
        task("l6_09_t2", "medium", "write", "Шаг 2. Репозиторий",
             """
             Класс `Repo(conn)` создаёт таблицы (как в примере) и содержит методы:
             `add_user(name, token_hash)` → id; `user_by_token_hash(h)` → id или None; `add_habit(user_id, title)` → id; `habit_owner(habit_id)` → user_id или None; `add_check(habit_id, day)` → True, если добавлено, False, если уже было (ловите sqlite3.IntegrityError); `check_days(habit_id)` → список дней по возрастанию.
             """,
             "import sqlite3\n\nclass Repo:\n    def __init__(self, conn):\n        self.c = conn\n        self.c.executescript('''\n        CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, token_hash TEXT UNIQUE);\n        CREATE TABLE IF NOT EXISTS habits (id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(id), title TEXT NOT NULL);\n        CREATE TABLE IF NOT EXISTS checks (habit_id INTEGER REFERENCES habits(id), day TEXT, PRIMARY KEY (habit_id, day));\n        ''')\n    def add_user(self, name, token_hash):\n        with self.c:\n            return self.c.execute('INSERT INTO users (name, token_hash) VALUES (?, ?)', (name, token_hash)).lastrowid\n    def user_by_token_hash(self, h):\n        r = self.c.execute('SELECT id FROM users WHERE token_hash = ?', (h,)).fetchone()\n        return r[0] if r else None\n    def add_habit(self, user_id, title):\n        with self.c:\n            return self.c.execute('INSERT INTO habits (user_id, title) VALUES (?, ?)', (user_id, title)).lastrowid\n    def habit_owner(self, habit_id):\n        r = self.c.execute('SELECT user_id FROM habits WHERE id = ?', (habit_id,)).fetchone()\n        return r[0] if r else None\n    def add_check(self, habit_id, day):\n        try:\n            with self.c:\n                self.c.execute('INSERT INTO checks VALUES (?, ?)', (habit_id, day))\n            return True\n        except sqlite3.IntegrityError:\n            return False\n    def check_days(self, habit_id):\n        return [r[0] for r in self.c.execute('SELECT day FROM checks WHERE habit_id = ? ORDER BY day', (habit_id,))]",
             [asrt("import sqlite3\nr = Repo(sqlite3.connect(':memory:'))\nu = r.add_user('Аня', 'h1')\nassert r.user_by_token_hash('h1') == u and r.user_by_token_hash('x') is None\nhb = r.add_habit(u, 'Python 30 минут')\nassert r.habit_owner(hb) == u and r.habit_owner(99) is None\nassert r.add_check(hb, '2026-11-30') is True\nassert r.add_check(hb, '2026-11-30') is False\nr.add_check(hb, '2026-11-29')\nassert r.check_days(hb) == ['2026-11-29', '2026-11-30']")],
             ["executescript выполняет несколько команд.", "Повторная вставка первичного ключа вызывает sqlite3.IntegrityError."]),
        task("l6_09_t3", "hard", "practical", "Шаг 3. Сервис с авторизацией",
             """
             Класс `HabitService(repo)` (repo — объект с методами из шага 2; включите Repo в решение):
             - `register(name)` → токен (`secrets.token_hex(16)`), в репозитории — sha256-хеш;
             - `auth(token)` → user_id или PermissionError `Неверный токен`;
             - `create_habit(token, title)` → id (пустое название — ValueError);
             - `check(token, habit_id, day)` → `{"added": bool, "streak": N}`; чужая или несуществующая привычка — PermissionError `Нет доступа`.
             Используйте streak из шага 1.
             """,
             "import sqlite3, secrets, hashlib\nfrom datetime import date, timedelta\n\nclass Repo:\n    def __init__(self, conn):\n        self.c = conn\n        self.c.executescript('''\n        CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, token_hash TEXT UNIQUE);\n        CREATE TABLE habits (id INTEGER PRIMARY KEY, user_id INTEGER, title TEXT NOT NULL);\n        CREATE TABLE checks (habit_id INTEGER, day TEXT, PRIMARY KEY (habit_id, day));\n        ''')\n    def add_user(self, name, h):\n        return self.c.execute('INSERT INTO users (name, token_hash) VALUES (?, ?)', (name, h)).lastrowid\n    def user_by_token_hash(self, h):\n        r = self.c.execute('SELECT id FROM users WHERE token_hash = ?', (h,)).fetchone()\n        return r[0] if r else None\n    def add_habit(self, uid, title):\n        return self.c.execute('INSERT INTO habits (user_id, title) VALUES (?, ?)', (uid, title)).lastrowid\n    def habit_owner(self, hid):\n        r = self.c.execute('SELECT user_id FROM habits WHERE id = ?', (hid,)).fetchone()\n        return r[0] if r else None\n    def add_check(self, hid, day):\n        try:\n            self.c.execute('INSERT INTO checks VALUES (?, ?)', (hid, day))\n            return True\n        except sqlite3.IntegrityError:\n            return False\n    def check_days(self, hid):\n        return [r[0] for r in self.c.execute('SELECT day FROM checks WHERE habit_id = ? ORDER BY day', (hid,))]\n\ndef streak(days, today):\n    marked = {date.fromisoformat(d) for d in days}\n    t = date.fromisoformat(today)\n    d = t if t in marked else t - timedelta(days=1)\n    n = 0\n    while d in marked:\n        n += 1\n        d -= timedelta(days=1)\n    return n\n\ndef _h(token):\n    return hashlib.sha256(token.encode()).hexdigest()\n\nclass HabitService:\n    def __init__(self, repo):\n        self.repo = repo\n    def register(self, name):\n        token = secrets.token_hex(16)\n        self.repo.add_user(name, _h(token))\n        return token\n    def auth(self, token):\n        uid = self.repo.user_by_token_hash(_h(token or ''))\n        if uid is None:\n            raise PermissionError('Неверный токен')\n        return uid\n    def create_habit(self, token, title):\n        uid = self.auth(token)\n        if not title or not title.strip():\n            raise ValueError('Пустое название')\n        return self.repo.add_habit(uid, title.strip())\n    def check(self, token, habit_id, day):\n        uid = self.auth(token)\n        if self.repo.habit_owner(habit_id) != uid:\n            raise PermissionError('Нет доступа')\n        added = self.repo.add_check(habit_id, day)\n        return {'added': added, 'streak': streak(self.repo.check_days(habit_id), day)}",
             [asrt("import sqlite3\nrepo = Repo(sqlite3.connect(':memory:'))\ns = HabitService(repo)\nt1 = s.register('Аня'); t2 = s.register('Ян')\nassert len(t1) == 32 and t1 != t2\nassert repo.user_by_token_hash(t1) is None, 'В БД должен храниться хеш, а не токен'\nh = s.create_habit(t1, 'Python')\nassert s.check(t1, h, '2026-11-29') == {'added': True, 'streak': 1}\nassert s.check(t1, h, '2026-11-30') == {'added': True, 'streak': 2}\nassert s.check(t1, h, '2026-11-30') == {'added': False, 'streak': 2}"),
              asrt("import sqlite3\ns = HabitService(Repo(sqlite3.connect(':memory:')))\nt1 = s.register('A'); t2 = s.register('B')\nh = s.create_habit(t1, 'X')\nfor call, exc in ((lambda: s.check(t2, h, '2026-11-30'), PermissionError), (lambda: s.auth('fake'), PermissionError), (lambda: s.create_habit(t1, '  '), ValueError), (lambda: s.check(t1, 999, '2026-11-30'), PermissionError)):\n    try:\n        call(); assert False\n    except exc:\n        pass")],
             ["Хеш: hashlib.sha256(token.encode()).hexdigest().", "Проверка владельца: repo.habit_owner(habit_id) == uid."]),
        task("l6_09_t4", "medium", "write", "Шаг 4. Токен из заголовка",
             "Напишите `bearer_token(headers)`: headers — словарь (ключи в любом регистре). Вернуть токен из `Authorization: Bearer <токен>` или None, если заголовка нет или схема не Bearer.",
             "def bearer_token(headers):\n    for k, v in headers.items():\n        if k.lower() == 'authorization':\n            scheme, _, token = v.strip().partition(' ')\n            if scheme.lower() == 'bearer' and token.strip():\n                return token.strip()\n    return None",
             [asrt("assert bearer_token({'Authorization': 'Bearer abc123'}) == 'abc123'\nassert bearer_token({'authorization': 'bearer  xyz '}) == 'xyz'\nassert bearer_token({'Authorization': 'Basic Zm9v'}) is None\nassert bearer_token({}) is None\nassert bearer_token({'Authorization': 'Bearer'}) is None")],
             ["Сравнивайте имя заголовка через lower().", "partition(' ') отделит схему от токена."]),
        task("l6_09_t5", "hard", "practical", "Шаг 5. Статистика за неделю",
             "Напишите `week_stats(days, today)` → словарь: `done` — сколько из последних 7 дней (включая today) отмечены, `percent` — целый процент от 7, `calendar` — строка из 7 символов от самого раннего дня к сегодняшнему: `■` — отмечен, `□` — нет.",
             "from datetime import date, timedelta\n\ndef week_stats(days, today):\n    marked = {date.fromisoformat(d) for d in days}\n    t = date.fromisoformat(today)\n    week = [t - timedelta(days=i) for i in range(6, -1, -1)]\n    cal = ''.join('■' if d in marked else '□' for d in week)\n    done = cal.count('■')\n    return {'done': done, 'percent': done * 100 // 7, 'calendar': cal}",
             [asrt("r = week_stats(['2026-11-30', '2026-11-28', '2026-11-24', '2026-11-20'], '2026-11-30')\nassert r == {'done': 3, 'percent': 42, 'calendar': '■□□□■□■'}, r"),
              asrt("assert week_stats([], '2026-01-01') == {'done': 0, 'percent': 0, 'calendar': '□□□□□□□'}")],
             ["Дни недели: today - timedelta(days=i) для i от 6 до 0."]),
    ],
    quiz=[
        q("Какой слой работает с SQL?", ["API", "Service", "Repository"], 2, "Репозиторий изолирует работу с БД."),
        q("Почему в БД хранят хеш токена?", ["Он короче", "Утечка БД не раскроет действующие токены", "Так быстрее искать"], 1, "Как с паролями: хранится только хеш."),
        q("Где проверять, что привычка принадлежит пользователю?", ["В Repository", "В Service (бизнес-логика)", "Нигде"], 1, "Правила доступа — бизнес-логика."),
        q("Почему даты хранят в ISO-формате ГГГГ-ММ-ДД?", ["Так принято в России", "Их можно правильно сортировать и сравнивать как строки", "Это короче"], 1, "Порядок символов совпадает с порядком дат."),
    ],
    sources=[docs("sqlite3", "library/sqlite3.html"), docs("secrets", "library/secrets.html"), docs("datetime", "library/datetime.html")],
))

L.append(lesson(
    "l6_10", "Проект 10. Финальный самостоятельный проект", 60, project=True,
    summary="Ваш собственный проект: планирование, реализация, тесты и публикация на GitHub.",
    theory="""
    ## Ваш проект
    Поздравляем — вы прошли весь путь от `print("Привет")` до backend-сервиса! Финальный проект вы делаете **самостоятельно**: выбираете идею, планируете, пишете код, тестируете и публикуете.

    ## Выберите идею (или придумайте свою)
    - **Автоматизация**: переименование фотографий по дате, отчёт по расходам из CSV, напоминалка.
    - **Backend**: API для списка книг, сервис коротких ссылок, учёт тренировок.
    - **Данные**: анализ своих покупок, статистика чтения, парсер расписания.
    - **Бот**: Telegram-бот с викториной по вашей теме, бот-дневник.
    - **Игра**: «Виселица», «Крестики-нолики» с компьютером, текстовый квест.

    ## План (выполните по шагам)
    1. **Описание** в 3–5 предложениях: что делает программа и для кого.
    2. **Функции** — список возможностей (минимум 5).
    3. **Данные**: что хранится и где (JSON, SQLite).
    4. **Структура**: модули, классы и функции.
    5. **Реализация** небольшими шагами, с запуском после каждого.
    6. **Тесты**: минимум 5 тестов на ключевые функции.
    7. **README**: что это, как установить и запустить, примеры.
    8. **Публикация** на GitHub — первое портфолио!

    ## Критерии хорошего проекта
    - Программа решает реальную задачу.
    - Ошибки ввода обрабатываются, программа не «падает».
    - Код разбит на функции/классы с понятными именами.
    - Есть тесты.
    - Нет секретов в коде.

    ## Задания этого урока
    Задания ниже — «разминка» перед самостоятельной работой: мини-проект «Трекер чтения книг», собирающий все навыки курса. После них переходите к собственной идее и отметьте урок завершённым.
    """,
    examples=[
        ex("Шаблон структуры проекта",
           """
           structure = {
               "README.md": "описание и запуск",
               "requirements.txt": "зависимости",
               "app/models.py": "классы данных",
               "app/storage.py": "JSON/SQLite",
               "app/service.py": "бизнес-логика",
               "app/main.py": "интерфейс",
               "tests/test_service.py": "тесты",
           }
           for path, purpose in structure.items():
               print(f"{path:<24}{purpose}")
           """,
           ["Структура проекта…", "…описание…", "…зависимости…", "…модели…", "…хранилище…", "…логика…", "…точка входа…", "…тесты.", "Конец словаря.", "Выводим таблицей…", "…:<24 выравнивает по левому краю на 24 символа."],
           """
           README.md               описание и запуск
           requirements.txt        зависимости
           app/models.py           классы данных
           app/storage.py          JSON/SQLite
           app/service.py          бизнес-логика
           app/main.py             интерфейс
           tests/test_service.py   тесты
           """,
           "Такая структура понятна любому разработчику и легко расширяется."),
        ex("Шаблон README",
           """
           name = "Трекер чтения"
           readme = f\"\"\"# {name}
           Помогает отслеживать прочитанные книги и цели.

           ## Запуск
           python -m app.main
           \"\"\"
           print(readme.splitlines()[0], len(readme.splitlines()))
           """,
           ["Название.", "Многострочная f-строка…", "…описание…", "…раздел запуска…", "…команда…", "…конец строки.", "Первая строка и число строк."],
           "# Трекер чтения 5",
           "README — лицо проекта на GitHub: что это, зачем и как запустить."),
    ],
    note=note(
        "Финальный проект",
        "Финальный проект — самостоятельная программа, решающая реальную задачу, с тестами и README.",
        ["Идея → описание → функции → данные → структура.",
         "Реализация маленькими шагами.",
         "Минимум 5 тестов.",
         "README: что, зачем, как запустить.",
         "Публикация на GitHub, без секретов."],
        """
        project/
          README.md
          app/main.py
          tests/
        """,
        """
        steps = ["план", "код", "тесты", "README", "GitHub"]
        print(" → ".join(steps))
        """,
        "план → код → тесты → README → GitHub",
        ["Начните с маленькой версии и улучшайте.", "Лучше законченный маленький проект, чем брошенный большой."]),
    tasks=[
        task("l6_10_t1", "easy", "write", "Разминка 1. Модель книги",
             "Создайте класс `Book(title, author, pages, read_pages=0)` с методами `progress()` → целый процент прочитанного и `read(n)` (увеличивает read_pages, но не больше pages; n < 0 — ValueError).",
             "class Book:\n    def __init__(self, title, author, pages, read_pages=0):\n        self.title, self.author, self.pages, self.read_pages = title, author, pages, read_pages\n    def progress(self):\n        return self.read_pages * 100 // self.pages if self.pages else 0\n    def read(self, n):\n        if n < 0:\n            raise ValueError('Отрицательное число страниц')\n        self.read_pages = min(self.pages, self.read_pages + n)",
             [asrt("b = Book('Изучаем Python', 'М. Лутц', 400)\nb.read(100)\nassert b.progress() == 25\nb.read(1000)\nassert b.read_pages == 400 and b.progress() == 100\ntry:\n    b.read(-1); assert False\nexcept ValueError:\n    pass")],
             ["min(self.pages, ...) не даст выйти за пределы."]),
        task("l6_10_t2", "medium", "write", "Разминка 2. Библиотека и поиск",
             "Класс `Library`: `add(book)`, `find(query)` → книги, где query (без учёта регистра) входит в название или автора, `reading()` → книги с прогрессом от 1 до 99%, `finished()` → 100%. Книги возвращайте в порядке добавления. Включите класс Book.",
             "class Book:\n    def __init__(self, title, author, pages, read_pages=0):\n        self.title, self.author, self.pages, self.read_pages = title, author, pages, read_pages\n    def progress(self):\n        return self.read_pages * 100 // self.pages if self.pages else 0\n\nclass Library:\n    def __init__(self):\n        self.books = []\n    def add(self, book):\n        self.books.append(book)\n    def find(self, query):\n        q = query.lower()\n        return [b for b in self.books if q in b.title.lower() or q in b.author.lower()]\n    def reading(self):\n        return [b for b in self.books if 0 < b.progress() < 100]\n    def finished(self):\n        return [b for b in self.books if b.progress() == 100]",
             [asrt("lib = Library()\nlib.add(Book('Python Crash Course', 'Эрик Мэтиз', 500, 100))\nlib.add(Book('Чистый код', 'Роберт Мартин', 400, 400))\nlib.add(Book('Грокаем алгоритмы', 'А. Бхаргава', 250))\nassert [b.title for b in lib.find('PYTHON')] == ['Python Crash Course']\nassert [b.title for b in lib.find('мартин')] == ['Чистый код']\nassert [b.title for b in lib.reading()] == ['Python Crash Course']\nassert [b.title for b in lib.finished()] == ['Чистый код']")],
             ["Поиск без учёта регистра: lower() у обеих строк."]),
        task("l6_10_t3", "medium", "write", "Разминка 3. Сохранение",
             "Напишите `save_library(books, path)` и `load_library(path)`: книги (объекты Book) ↔ JSON-список словарей. Повреждённый или отсутствующий файл → пустой список. Включите класс Book.",
             "import json\n\nclass Book:\n    def __init__(self, title, author, pages, read_pages=0):\n        self.title, self.author, self.pages, self.read_pages = title, author, pages, read_pages\n\ndef save_library(books, path):\n    with open(path, 'w', encoding='utf-8') as f:\n        json.dump([vars(b) for b in books], f, ensure_ascii=False)\n\ndef load_library(path):\n    try:\n        with open(path, encoding='utf-8') as f:\n            return [Book(**d) for d in json.load(f)]\n    except (OSError, ValueError, TypeError):\n        return []",
             [asrt("save_library([Book('A', 'B', 10, 5)], 'lib.json')\nbs = load_library('lib.json')\nassert len(bs) == 1 and (bs[0].title, bs[0].author, bs[0].pages, bs[0].read_pages) == ('A', 'B', 10, 5)"),
              asrt("open('bad.json', 'w').write('[{\"x\": 1}]')\nassert load_library('bad.json') == []\nassert load_library('no.json') == []")],
             ["vars(obj) — словарь атрибутов объекта.", "Book(**d) — распаковка словаря в аргументы."]),
        task("l6_10_t4", "hard", "practical", "Разминка 4. Цель чтения",
             """
             Напишите `reading_plan(pages_left, days_left, pages_per_day_now)` → словарь:
             `need_per_day` — сколько страниц в день нужно (округление вверх), `on_track` — успевает ли при текущем темпе (True/False), `finish_in_days` — за сколько дней дочитает при текущем темпе (округление вверх; при темпе 0 — None).
             Если days_left <= 0 — ValueError.
             """,
             "import math\n\ndef reading_plan(pages_left, days_left, pages_per_day_now):\n    if days_left <= 0:\n        raise ValueError('Срок уже прошёл')\n    need = math.ceil(pages_left / days_left)\n    finish = math.ceil(pages_left / pages_per_day_now) if pages_per_day_now > 0 else None\n    return {'need_per_day': need, 'on_track': pages_per_day_now >= need, 'finish_in_days': finish}",
             [asrt("assert reading_plan(300, 10, 25) == {'need_per_day': 30, 'on_track': False, 'finish_in_days': 12}"), asrt("assert reading_plan(100, 7, 20) == {'need_per_day': 15, 'on_track': True, 'finish_in_days': 5}"),
              asrt("assert reading_plan(50, 5, 0) == {'need_per_day': 10, 'on_track': False, 'finish_in_days': None}"), asrt("try:\n    reading_plan(1, 0, 1); assert False\nexcept ValueError:\n    pass")],
             ["math.ceil — округление вверх."]),
        task("l6_10_t5", "hard", "practical", "Разминка 5. Тесты к своему коду",
             "Напишите функцию `slugify(title)` (строка → нижний регистр, всё кроме латинских букв, цифр и кириллицы заменяется на `-`, повторные `-` схлопываются, по краям `-` убираются) и класс `TestSlugify(unittest.TestCase)` минимум с 5 тестами, включая граничные случаи (пустая строка, только символы).",
             "import re\nimport unittest\n\ndef slugify(title):\n    s = re.sub(r'[^a-z0-9а-яё]+', '-', title.lower())\n    return s.strip('-')\n\nclass TestSlugify(unittest.TestCase):\n    def test_simple(self):\n        self.assertEqual(slugify('Hello World'), 'hello-world')\n    def test_russian(self):\n        self.assertEqual(slugify('Мой Проект'), 'мой-проект')\n    def test_symbols(self):\n        self.assertEqual(slugify('a!!!b'), 'a-b')\n    def test_edges(self):\n        self.assertEqual(slugify('  --x--  '), 'x')\n    def test_empty(self):\n        self.assertEqual(slugify(''), '')\n    def test_only_symbols(self):\n        self.assertEqual(slugify('!!!'), '')",
             [asrt("import unittest, io\nsuite = unittest.defaultTestLoader.loadTestsFromTestCase(TestSlugify)\nassert suite.countTestCases() >= 5, 'Нужно минимум 5 тестов'\nassert unittest.TextTestRunner(stream=io.StringIO()).run(suite).wasSuccessful(), 'Ваши тесты должны проходить'\nassert slugify('Python Academy: финал!') == 'python-academy-финал'\nassert slugify('') == '' and slugify('???') == ''")],
             ["re.sub(r'[^a-z0-9а-яё]+', '-', ...)", "strip('-') убирает дефисы по краям."]),
    ],
    quiz=[
        q("С чего начинать проект?", ["Сразу писать код", "С описания задачи и списка функций", "С выбора цвета интерфейса"], 1, "План экономит время."),
        q("Что обязательно должно быть в README?", ["Пароли", "Что это за проект и как его запустить", "Весь код"], 1, "README объясняет проект людям."),
        q("Что лучше: законченный маленький проект или брошенный большой?", ["Законченный маленький", "Брошенный большой"], 0, "Законченный проект — реальный опыт и портфолио."),
        q("Что нельзя публиковать на GitHub?", ["README", "Тесты", "Токены и пароли"], 2, "Секреты храните в переменных окружения."),
    ],
    sources=[src("GitHub Docs: Creating a repository", "https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository", "© GitHub, CC-BY 4.0"), src("Make a README", "https://www.makeareadme.com/", "MIT License")],
))
