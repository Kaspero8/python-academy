"""
Дополнительные этапы проектов уровня 6 (версия курса 2).

Каждый проект в версии 1 состоял из 5 шагов. Здесь к каждому добавлены шаги 6–8,
которые развивают ту же программу: новые возможности, обработка ошибок, удобство.
В итоге проект проходится за 8 этапов, и каждый этап проверяется тестами.
"""
from course_lib import asrt, io, task


def stage(lesson_id, n, difficulty, kind, title, prompt, solution, tests, hints, starter="", explanation=""):
    return lesson_id, n, dict(difficulty=difficulty, kind=kind, title=f"Шаг {n}. {title}", prompt=prompt,
                              solution=solution, tests=tests, hints=hints, starter=starter, explanation=explanation)


BLANKS = "\n\nЗамените каждый `___` на нужный код."

STAGES = [
    # ================================================================ 1. Калькулятор
    stage("l6_01", 6, "medium", "write", "Разбор на токены",
          "Чтобы считать выражения со скобками, строку сначала делят на «токены». Напишите `tokenize(expr)` — список токенов: числа (как строки, могут быть дробными через точку), операторы `+ - * /` и скобки. Пробелы игнорируются.\n\nПример: `tokenize('2 * (3.5+4)')` → `['2', '*', '(', '3.5', '+', '4', ')']`.",
          "import re\n\ndef tokenize(expr):\n    return re.findall(r\"\\d+(?:\\.\\d+)?|[-+*/()]\", expr.replace(\" \", \"\"))",
          [asrt("assert tokenize('2 * (3.5+4)') == ['2', '*', '(', '3.5', '+', '4', ')']\nassert tokenize('10/5') == ['10', '/', '5']"),
           asrt("assert tokenize('  (1)  ') == ['(', '1', ')']\nassert tokenize('') == []", hidden=True)],
          ["Удобно использовать re.findall с шаблоном «число или один из символов».", "Шаблон числа: \\d+(?:\\.\\d+)? — цифры и необязательная дробная часть."]),
    stage("l6_01", 7, "hard", "practical", "Скобки и приоритет",
          "Напишите `evaluate(expr)` — значение выражения с `+ - * /` и скобками с правильным приоритетом (сначала скобки, потом умножение и деление, потом сложение и вычитание). Результат — float. Не используйте eval(): это небезопасно.\n\nПодсказка по устройству: функция `expr` складывает «слагаемые», `term` перемножает «множители», `factor` — это число или выражение в скобках.",
          "import re\n\ndef tokenize(s):\n    return re.findall(r\"\\d+(?:\\.\\d+)?|[-+*/()]\", s.replace(\" \", \"\"))\n\ndef evaluate(s):\n    tokens = tokenize(s)\n    pos = 0\n\n    def peek():\n        return tokens[pos] if pos < len(tokens) else None\n\n    def take():\n        nonlocal pos\n        pos += 1\n        return tokens[pos - 1]\n\n    def factor():\n        t = take()\n        if t == \"(\":\n            v = expr()\n            take()\n            return v\n        return float(t)\n\n    def term():\n        v = factor()\n        while peek() in (\"*\", \"/\"):\n            if take() == \"*\":\n                v *= factor()\n            else:\n                v /= factor()\n        return v\n\n    def expr():\n        v = term()\n        while peek() in (\"+\", \"-\"):\n            if take() == \"+\":\n                v += term()\n            else:\n                v -= term()\n        return v\n\n    return expr()",
          [asrt("assert evaluate('2 + 3 * 4') == 14.0\nassert evaluate('(2 + 3) * 4') == 20.0\nassert evaluate('10 / 4') == 2.5"),
           asrt("assert evaluate('2 * (3 + (4 - 1)) / 3') == 4.0\nassert evaluate('7') == 7.0\nassert evaluate('8 - 2 - 1') == 5.0", hidden=True)],
          ["Разбейте задачу на три функции: expr, term, factor — каждая вызывает следующую.",
           "factor: если токен '(' — посчитать expr() и пропустить ')'; иначе вернуть float(токен).",
           "Вычитание выполняйте слева направо в цикле while, тогда 8 - 2 - 1 = 5."],
          explanation="Это «рекурсивный спуск»: приоритет операций задаётся тем, какая функция какую вызывает."),
    stage("l6_01", 8, "medium", "complete", "Память калькулятора",
          "Допишите класс `Memory` — кнопки памяти калькулятора: `m_plus(x)` прибавляет к памяти, `m_minus(x)` вычитает, `recall()` возвращает значение, `clear()` обнуляет." + BLANKS,
          "class Memory:\n    def __init__(self):\n        self.value = 0.0\n\n    def m_plus(self, x):\n        self.value += x\n\n    def m_minus(self, x):\n        self.value -= x\n\n    def recall(self):\n        return self.value\n\n    def clear(self):\n        self.value = 0.0\n\nm = Memory()\nm.m_plus(10)\nm.m_minus(2.5)\nprint(m.recall())\nm.clear()\nprint(m.recall())",
          [io("", "7.5\n0.0"), asrt("m2 = Memory()\nm2.m_plus(3)\nm2.m_plus(4)\nassert m2.recall() == 7", hidden=True)],
          ["В m_plus значение увеличивается: self.value += x.", "recall просто возвращает self.value."],
          starter="class Memory:\n    def __init__(self):\n        self.value = 0.0\n\n    def m_plus(self, x):\n        ___\n\n    def m_minus(self, x):\n        self.value -= x\n\n    def recall(self):\n        ___\n\n    def clear(self):\n        self.value = ___\n\nm = Memory()\nm.m_plus(10)\nm.m_minus(2.5)\nprint(m.recall())\nm.clear()\nprint(m.recall())"),

    # ================================================================ 2. Генератор паролей
    stage("l6_02", 6, "easy", "write", "Проверка по словарю",
          "Популярные пароли взламывают первыми. Напишите `is_common(p, common)`: True, если пароль без учёта регистра и без цифр в конце есть в множестве `common`.\n\nПример: `is_common('Password123', {'password'})` → True.",
          "def is_common(p, common):\n    return p.lower().rstrip(\"0123456789\") in common",
          [asrt("c = {'password', 'qwerty', 'admin'}\nassert is_common('Password123', c)\nassert is_common('QWERTY', c)\nassert not is_common('Tr0ub4dor&3', c)"),
           asrt("assert not is_common('', {'password'})\nassert is_common('admin2026', {'admin'})", hidden=True)],
          ["Регистр убирает lower().", "Цифры с конца строки убирает rstrip('0123456789')."]),
    stage("l6_02", 7, "easy", "complete", "Маскировка пароля",
          "Пароль нельзя показывать целиком. Допишите `mask(p)`: первые 2 символа видны, остальные заменяются на `*`. Пароли короче 3 символов полностью скрываются." + BLANKS,
          "def mask(p):\n    if len(p) < 3:\n        return \"*\" * len(p)\n    return p[:2] + \"*\" * (len(p) - 2)\n\nprint(mask(\"secret42\"))\nprint(mask(\"ab\"))",
          [io("", "se******\n**"), asrt("assert mask('') == ''\nassert mask('abc') == 'ab*'", hidden=True)],
          ["Первые два символа — срез p[:2].", "Строку можно повторить умножением: '*' * n."],
          starter="def mask(p):\n    if len(p) < 3:\n        return \"*\" * ___\n    return p[___] + \"*\" * (len(p) - 2)\n\nprint(mask(\"secret42\"))\nprint(mask(\"ab\"))"),
    stage("l6_02", 8, "medium", "practical", "Пакет паролей",
          "Напишите `generate_many(n, length)`: список из n **разных** паролей длины length из латинских букв и цифр, созданных модулем `secrets`. Если n > 1000 — ValueError `Слишком много паролей`.",
          "import secrets\nimport string\n\nALPHABET = string.ascii_letters + string.digits\n\ndef generate_many(n, length):\n    if n > 1000:\n        raise ValueError(\"Слишком много паролей\")\n    result = set()\n    while len(result) < n:\n        result.add(\"\".join(secrets.choice(ALPHABET) for _ in range(length)))\n    return list(result)",
          [asrt("import string\nps = generate_many(20, 12)\nassert len(ps) == 20 and len(set(ps)) == 20\nassert all(len(p) == 12 for p in ps)\nassert all(set(p) <= set(string.ascii_letters + string.digits) for p in ps)"),
           asrt("try:\n    generate_many(5000, 8)\n    assert False, 'нужна ошибка'\nexcept ValueError as e:\n    assert str(e) == 'Слишком много паролей'", hidden=True)],
          ["Уникальность удобно обеспечить множеством set: повторы в него не добавятся.", "secrets.choice(алфавит) — случайный символ, подходящий для паролей."]),

    # ================================================================ 3. To-do
    stage("l6_03", 6, "medium", "write", "Просроченные задачи",
          "Задачи — словари `{\"title\", \"due\", \"done\"}`, где due — строка даты `ГГГГ-ММ-ДД` или None. Напишите `overdue(tasks, today)` — список названий невыполненных задач со сроком раньше today, по возрастанию срока.",
          "def overdue(tasks, today):\n    late = [t for t in tasks if not t[\"done\"] and t[\"due\"] and t[\"due\"] < today]\n    return [t[\"title\"] for t in sorted(late, key=lambda t: t[\"due\"])]",
          [asrt("ts = [{'title': 'A', 'due': '2026-11-20', 'done': False}, {'title': 'B', 'due': '2026-11-10', 'done': False},\n      {'title': 'C', 'due': '2026-11-01', 'done': True}, {'title': 'D', 'due': None, 'done': False},\n      {'title': 'E', 'due': '2026-12-01', 'done': False}]\nassert overdue(ts, '2026-11-30') == ['B', 'A']"),
           asrt("assert overdue([], '2026-01-01') == []", hidden=True)],
          ["Даты в формате ГГГГ-ММ-ДД можно сравнивать как строки.", "Сначала отфильтруйте, потом отсортируйте по ключу due."]),
    stage("l6_03", 7, "easy", "complete", "Поиск задач",
          "Допишите `search(tasks, query)`: названия задач, в которых встречается query без учёта регистра." + BLANKS,
          "def search(tasks, query):\n    q = query.lower()\n    return [t[\"title\"] for t in tasks if q in t[\"title\"].lower()]\n\ntasks = [{\"title\": \"Купить хлеб\"}, {\"title\": \"Учить Python\"}, {\"title\": \"Купить молоко\"}]\nprint(search(tasks, \"КУПИТЬ\"))",
          [io("", "['Купить хлеб', 'Купить молоко']"), asrt("assert search([{'title': 'a'}], 'b') == []", hidden=True)],
          ["Приведите и запрос, и название к нижнему регистру.", "Проверка вхождения подстроки — оператор in."],
          starter="def search(tasks, query):\n    q = query.___()\n    return [t[\"title\"] for t in tasks if q ___ t[\"title\"].lower()]\n\ntasks = [{\"title\": \"Купить хлеб\"}, {\"title\": \"Учить Python\"}, {\"title\": \"Купить молоко\"}]\nprint(search(tasks, \"КУПИТЬ\"))"),
    stage("l6_03", 8, "medium", "practical", "Сводка",
          "Напишите `summary(tasks)` → строка `Всего: N, выполнено: K (P%)`, где P — целый процент (округление вниз). Для пустого списка — `Задач нет`.",
          "def summary(tasks):\n    if not tasks:\n        return \"Задач нет\"\n    done = sum(1 for t in tasks if t[\"done\"])\n    return f\"Всего: {len(tasks)}, выполнено: {done} ({done * 100 // len(tasks)}%)\"",
          [asrt("assert summary([{'done': True}, {'done': False}, {'done': False}]) == 'Всего: 3, выполнено: 1 (33%)'\nassert summary([]) == 'Задач нет'"),
           asrt("assert summary([{'done': True}]) == 'Всего: 1, выполнено: 1 (100%)'", hidden=True)],
          ["Число выполненных: sum(1 for t in tasks if t['done']).", "Целый процент: done * 100 // len(tasks)."]),

    # ================================================================ 4. Конвертер валют
    stage("l6_04", 6, "easy", "write", "Проверка кода валюты",
          "Напишите `valid_code(code)`: убирает пробелы по краям и возвращает код в верхнем регистре, если это ровно 3 латинские буквы. Иначе — ValueError `Неверный код валюты: <code>` (исходная строка).",
          "def valid_code(code):\n    c = code.strip().upper()\n    if len(c) != 3 or not all(\"A\" <= ch <= \"Z\" for ch in c):\n        raise ValueError(f\"Неверный код валюты: {code}\")\n    return c",
          [asrt("assert valid_code(' usd ') == 'USD'\nassert valid_code('Eur') == 'EUR'\ntry:\n    valid_code('рубль')\n    assert False\nexcept ValueError as e:\n    assert str(e) == 'Неверный код валюты: рубль'"),
           asrt("for bad in ['US', 'USDT', 'U5D', '']:\n    try:\n        valid_code(bad)\n        assert False, bad\n    except ValueError:\n        pass", hidden=True)],
          ["Сначала strip() и upper().", "Кириллица не входит в диапазон 'A'..'Z' — так её легко отсечь."]),
    stage("l6_04", 7, "medium", "complete", "Таблица курсов",
          "Допишите вывод таблицы курсов: валюты по алфавиту, курс выровнен вправо в поле шириной 10 с 4 знаками после точки." + BLANKS,
          "rates = {\"USD\": 0.0112, \"EUR\": 0.0105, \"CNY\": 0.0811}\nfor code in sorted(rates):\n    print(f\"{code}: {rates[code]:>10.4f}\")",
          [io("", "CNY:     0.0811\nEUR:     0.0105\nUSD:     0.0112")],
          ["Ключи словаря по алфавиту даёт sorted(rates).", "Формат «вправо, ширина 10, 4 знака»: >10.4f."],
          starter="rates = {\"USD\": 0.0112, \"EUR\": 0.0105, \"CNY\": 0.0811}\nfor code in ___(rates):\n    print(f\"{code}: {rates[code]:___}\")"),
    stage("l6_04", 8, "medium", "practical", "Запрос пользователя",
          "Напишите `parse_request(text)`: разбирает фразы вида `100 usd в rub`, `2,5 EUR to USD`, `10 cny -> eur` и возвращает кортеж (сумма float, ИЗ, В) с кодами в верхнем регистре. Разделитель — `в`, `to` или `->`; десятичная запятая допустима. Любой другой формат — ValueError `Формат: 100 USD в RUB`.",
          "def parse_request(text):\n    parts = text.split()\n    if len(parts) != 4 or parts[2].lower() not in (\"в\", \"to\", \"->\"):\n        raise ValueError(\"Формат: 100 USD в RUB\")\n    try:\n        amount = float(parts[0].replace(\",\", \".\"))\n    except ValueError:\n        raise ValueError(\"Формат: 100 USD в RUB\")\n    return amount, parts[1].upper(), parts[3].upper()",
          [asrt("assert parse_request('100 usd в rub') == (100.0, 'USD', 'RUB')\nassert parse_request('2,5 EUR to USD') == (2.5, 'EUR', 'USD')\nassert parse_request('10 cny -> eur') == (10.0, 'CNY', 'EUR')"),
           asrt("for bad in ['100 usd', 'сто usd в rub', '1 usd из rub']:\n    try:\n        parse_request(bad)\n        assert False, bad\n    except ValueError as e:\n        assert str(e) == 'Формат: 100 USD в RUB'", hidden=True)],
          ["Разбейте строку split() — должно получиться 4 части.", "Запятую замените точкой перед float()."]),

    # ================================================================ 5. Парсер данных
    stage("l6_05", 6, "medium", "write", "Даты в тексте",
          "Напишите `dates(text)`: найти в тексте даты вида `ДД.ММ.ГГГГ` и вернуть их списком в формате ISO `ГГГГ-ММ-ДД` в порядке появления.",
          "import re\n\ndef dates(text):\n    return [f\"{y}-{m}-{d}\" for d, m, y in re.findall(r\"\\b(\\d{2})\\.(\\d{2})\\.(\\d{4})\\b\", text)]",
          [asrt("assert dates('Встреча 05.12.2026, отчёт до 30.11.2026.') == ['2026-12-05', '2026-11-30']\nassert dates('нет дат') == []"),
           asrt("assert dates('1.2.2026 не подходит, 01.02.2026 подходит') == ['2026-02-01']", hidden=True)],
          ["Группы в шаблоне re.findall вернут кортежи (день, месяц, год).", "Шаблон: (\\d{2})\\.(\\d{2})\\.(\\d{4}) — точку экранируйте."]),
    stage("l6_05", 7, "easy", "complete", "Самые частые слова",
          "Допишите подсчёт: выведите 2 самых частых слова текста (без учёта регистра) с количеством." + BLANKS,
          "from collections import Counter\ntext = \"Кот видит кота. Кот спит, пёс спит\"\nwords = [w.strip(\".,\").lower() for w in text.split()]\nfor word, n in Counter(words).most_common(2):\n    print(word, n)",
          [io("", "кот 2\nспит 2")],
          ["Счётчик элементов — Counter из collections.", "Самые частые даёт most_common(2)."],
          starter="from collections import ___\ntext = \"Кот видит кота. Кот спит, пёс спит\"\nwords = [w.strip(\".,\").lower() for w in text.split()]\nfor word, n in Counter(words).___(2):\n    print(word, n)"),
    stage("l6_05", 8, "hard", "practical", "Ссылки из HTML",
          "Напишите `links(html, base)`: найти все ссылки `<a href=\"...\">` и вернуть список абсолютных адресов (относительные достраиваются от base через urllib.parse.urljoin), без повторов, в порядке появления. Используйте html.parser.HTMLParser.",
          "from html.parser import HTMLParser\nfrom urllib.parse import urljoin\n\nclass LinkParser(HTMLParser):\n    def __init__(self):\n        super().__init__()\n        self.found = []\n\n    def handle_starttag(self, tag, attrs):\n        if tag == \"a\":\n            for name, value in attrs:\n                if name == \"href\" and value:\n                    self.found.append(value)\n\ndef links(html, base):\n    p = LinkParser()\n    p.feed(html)\n    result = []\n    for href in p.found:\n        url = urljoin(base, href)\n        if url not in result:\n            result.append(url)\n    return result",
          [asrt("h = '<p><a href=\"/docs\">Docs</a> <a href=\"https://python.org\">Py</a> <a href=\"/docs\">ещё</a></p>'\nassert links(h, 'https://example.com/') == ['https://example.com/docs', 'https://python.org']"),
           asrt("assert links('<a name=\"x\">без ссылки</a>', 'https://e.com/') == []\nassert links('<a href=\"page.html\">p</a>', 'https://e.com/dir/') == ['https://e.com/dir/page.html']", hidden=True)],
          ["Унаследуйте класс от HTMLParser и переопределите handle_starttag(tag, attrs).", "attrs — список пар (имя, значение).", "urljoin('https://e.com/dir/', 'page.html') достраивает адрес."]),

    # ================================================================ 6. Работа с файлами
    stage("l6_06", 6, "easy", "write", "Безопасное имя файла",
          "Напишите `safe_name(name)`: заменить символы `<>:\"/\\|?*` на `_`, убрать пробелы и точки по краям; если ничего не осталось — вернуть `file`.",
          "def safe_name(name):\n    for ch in '<>:\"/\\\\|?*':\n        name = name.replace(ch, \"_\")\n    name = name.strip(\" .\")\n    return name or \"file\"",
          [asrt("assert safe_name('отчёт: 2026/11?.txt') == 'отчёт_ 2026_11_.txt'\nassert safe_name('  ...  ') == 'file'\nassert safe_name('норм.txt') == 'норм.txt'"),
           asrt("assert safe_name('a*b|c') == 'a_b_c'", hidden=True)],
          ["Переберите запрещённые символы в цикле и замените каждый.", "strip(' .') убирает и пробелы, и точки по краям."]),
    stage("l6_06", 7, "medium", "complete", "Размер папки",
          "Допишите `folder_size(path)`: суммарный размер всех файлов в папке и её подпапках (os.walk и os.path.getsize)." + BLANKS,
          "import os\n\ndef folder_size(path):\n    total = 0\n    for root, dirs, files in os.walk(path):\n        for name in files:\n            total += os.path.getsize(os.path.join(root, name))\n    return total\n\nos.makedirs(\"demo/sub\", exist_ok=True)\nopen(\"demo/a.txt\", \"w\").write(\"12345\")\nopen(\"demo/sub/b.txt\", \"w\").write(\"abc\")\nprint(folder_size(\"demo\"))",
          [io("", "8")],
          ["os.walk отдаёт тройки (папка, подпапки, файлы).", "Полный путь к файлу: os.path.join(root, name)."],
          starter="import os\n\ndef folder_size(path):\n    total = 0\n    for root, dirs, files in os.___(path):\n        for name in files:\n            total += os.path.getsize(os.path.___(root, name))\n    return total\n\nos.makedirs(\"demo/sub\", exist_ok=True)\nopen(\"demo/a.txt\", \"w\").write(\"12345\")\nopen(\"demo/sub/b.txt\", \"w\").write(\"abc\")\nprint(folder_size(\"demo\"))"),
    stage("l6_06", 8, "hard", "practical", "Отчёт по категориям",
          "Напишите `report(folder)` → словарь `категория → (количество файлов, общий размер)` для файлов прямо в folder (без подпапок). Категорию определяйте функцией `category` из шага 1 (включите её в решение): `.jpg .png` → `Изображения`, `.txt .pdf` → `Документы`, остальное — `Другое`.",
          "import os\n\ndef category(filename):\n    ext = os.path.splitext(filename)[1].lower()\n    if ext in (\".jpg\", \".png\"):\n        return \"Изображения\"\n    if ext in (\".txt\", \".pdf\"):\n        return \"Документы\"\n    return \"Другое\"\n\ndef report(folder):\n    result = {}\n    for name in os.listdir(folder):\n        path = os.path.join(folder, name)\n        if not os.path.isfile(path):\n            continue\n        cat = category(name)\n        count, size = result.get(cat, (0, 0))\n        result[cat] = (count + 1, size + os.path.getsize(path))\n    return result",
          [asrt("import os\nos.makedirs('rep/inner', exist_ok=True)\nopen('rep/a.txt', 'w').write('1234')\nopen('rep/b.PNG', 'w').write('12')\nopen('rep/c.txt', 'w').write('1')\nopen('rep/d.bin', 'w').write('')\nopen('rep/inner/e.txt', 'w').write('999')\nassert report('rep') == {'Документы': (2, 5), 'Изображения': (1, 2), 'Другое': (1, 0)}")],
          ["Перебирайте os.listdir(folder) и пропускайте папки (os.path.isfile).", "Для накопления удобно result.get(cat, (0, 0))."]),

    # ================================================================ 7. Telegram-бот
    stage("l6_07", 6, "easy", "write", "Клавиатура с кнопками",
          "Бот может показывать кнопки. Напишите `keyboard(rows)`: rows — список списков текстов кнопок; вернуть словарь reply_markup Telegram: `{\"keyboard\": [[{\"text\": ...}, ...], ...], \"resize_keyboard\": True}`.",
          "def keyboard(rows):\n    return {\"keyboard\": [[{\"text\": t} for t in row] for row in rows], \"resize_keyboard\": True}",
          [asrt("assert keyboard([['Да', 'Нет'], ['Помощь']]) == {'keyboard': [[{'text': 'Да'}, {'text': 'Нет'}], [{'text': 'Помощь'}]], 'resize_keyboard': True}"),
           asrt("assert keyboard([]) == {'keyboard': [], 'resize_keyboard': True}", hidden=True)],
          ["Удобно использовать вложенный генератор списков.", "Каждая кнопка — словарь {'text': текст}."]),
    stage("l6_07", 7, "medium", "complete", "Безопасный HTML",
          "Сообщения с parse_mode=HTML ломаются, если в тексте пользователя есть `<` или `&`. Допишите функцию, которая экранирует текст и выделяет имя жирным." + BLANKS,
          "import html\n\ndef render(name, text):\n    return f\"<b>{html.escape(name)}</b>: {html.escape(text)}\"\n\nprint(render(\"Аня\", \"2 < 3 & 5 > 4\"))",
          [io("", "<b>Аня</b>: 2 &lt; 3 &amp; 5 &gt; 4")],
          ["Экранирование делает html.escape.", "Жирный текст в HTML-разметке Telegram — тег <b>."],
          starter="import html\n\ndef render(name, text):\n    return f\"<___>{html.escape(name)}</b>: {html.___(text)}\"\n\nprint(render(\"Аня\", \"2 < 3 & 5 > 4\"))"),
    stage("l6_07", 8, "hard", "practical", "Защита от спама",
          "Напишите класс `RateLimiter(limit, window)`: метод `allow(chat_id, now)` возвращает True, если за последние window секунд (не включая момент now - window) от этого чата было меньше limit сообщений, и учитывает текущее. Иначе — False (и сообщение не учитывается).",
          "from collections import defaultdict, deque\n\nclass RateLimiter:\n    def __init__(self, limit, window):\n        self.limit = limit\n        self.window = window\n        self.hits = defaultdict(deque)\n\n    def allow(self, chat_id, now):\n        q = self.hits[chat_id]\n        while q and q[0] <= now - self.window:\n            q.popleft()\n        if len(q) >= self.limit:\n            return False\n        q.append(now)\n        return True",
          [asrt("r = RateLimiter(2, 10)\nassert r.allow(1, 0) and r.allow(1, 1)\nassert not r.allow(1, 5)\nassert r.allow(2, 5)\nassert r.allow(1, 10)\nassert not r.allow(1, 10.5)\nassert r.allow(1, 11)"),
           asrt("r = RateLimiter(1, 60)\nassert r.allow('a', 100)\nassert not r.allow('a', 159)\nassert r.allow('a', 160)", hidden=True)],
          ["Для каждого чата храните очередь времён сообщений (deque).", "Перед проверкой удалите из начала очереди всё, что старше now - window."]),

    # ================================================================ 8. REST API
    stage("l6_08", 6, "medium", "write", "Разбор пути",
          "Напишите `parse_path(path)` → (ресурс, id): `/notes` → (`notes`, None), `/notes/12` → (`notes`, 12), строка запроса после `?` игнорируется. Если id не целое число — ValueError `Неверный id`.",
          "def parse_path(path):\n    parts = path.split(\"?\")[0].strip(\"/\").split(\"/\")\n    resource = parts[0]\n    if len(parts) == 1:\n        return resource, None\n    if not parts[1].isdigit():\n        raise ValueError(\"Неверный id\")\n    return resource, int(parts[1])",
          [asrt("assert parse_path('/notes') == ('notes', None)\nassert parse_path('/notes/12') == ('notes', 12)\nassert parse_path('/notes/7?full=1') == ('notes', 7)"),
           asrt("try:\n    parse_path('/notes/abc')\n    assert False\nexcept ValueError as e:\n    assert str(e) == 'Неверный id'", hidden=True)],
          ["Сначала отрежьте всё после ?: path.split('?')[0].", "strip('/') и split('/') дадут части пути."]),
    stage("l6_08", 7, "medium", "complete", "Пагинация",
          "Большие списки отдают страницами. Допишите `paginate(items, page, size)` → словарь с элементами страницы (нумерация с 1) и общим числом страниц." + BLANKS,
          "import math\n\ndef paginate(items, page, size):\n    start = (page - 1) * size\n    return {\"items\": items[start:start + size], \"pages\": math.ceil(len(items) / size)}\n\nprint(paginate(list(range(1, 8)), 2, 3))\nprint(paginate([], 1, 10))",
          [io("", "{'items': [4, 5, 6], 'pages': 3}\n{'items': [], 'pages': 0}")],
          ["Первый элемент страницы page: (page - 1) * size.", "Число страниц с округлением вверх: math.ceil."],
          starter="import math\n\ndef paginate(items, page, size):\n    start = (page - ___) * size\n    return {\"items\": items[start:start + ___], \"pages\": math.___(len(items) / size)}\n\nprint(paginate(list(range(1, 8)), 2, 3))\nprint(paginate([], 1, 10))"),
    stage("l6_08", 8, "hard", "practical", "Фильтры в запросе",
          "Напишите `filter_notes(notes, query)`: notes — список `{\"id\", \"text\"}`, query — строка запроса вида `q=python&limit=2`. Параметр `q` оставляет заметки, где текст содержит q без учёта регистра; `limit` — максимум результатов. Оба параметра необязательны. Используйте urllib.parse.parse_qs.",
          "from urllib.parse import parse_qs\n\ndef filter_notes(notes, query):\n    params = parse_qs(query)\n    result = notes\n    if \"q\" in params:\n        q = params[\"q\"][0].lower()\n        result = [n for n in result if q in n[\"text\"].lower()]\n    if \"limit\" in params:\n        result = result[: int(params[\"limit\"][0])]\n    return result",
          [asrt("ns = [{'id': 1, 'text': 'Учить Python'}, {'id': 2, 'text': 'Купить хлеб'}, {'id': 3, 'text': 'python и SQL'}]\nassert filter_notes(ns, 'q=PYTHON') == [ns[0], ns[2]]\nassert filter_notes(ns, 'limit=1') == [ns[0]]\nassert filter_notes(ns, '') == ns"),
           asrt("ns = [{'id': i, 'text': 'a'} for i in range(5)]\nassert [n['id'] for n in filter_notes(ns, 'q=a&limit=2')] == [0, 1]", hidden=True)],
          ["parse_qs('q=a&limit=2') вернёт {'q': ['a'], 'limit': ['2']} — значения в списках.", "Сначала фильтр по q, затем срез по limit."]),

    # ================================================================ 9. Backend
    stage("l6_09", 6, "easy", "complete", "Хранить хеш, а не токен",
          "В базе хранят не сам токен, а его хеш: при утечке базы токены не раскрываются. Допишите функцию." + BLANKS,
          "import hashlib\n\ndef hash_token(token):\n    return hashlib.sha256(token.encode(\"utf-8\")).hexdigest()\n\nh = hash_token(\"abc\")\nprint(len(h))\nprint(h[:16])",
          [io("", "64\nba7816bf8f01cfea")],
          ["Нужен алгоритм sha256 из hashlib.", "Строку перед хешированием превращают в байты: encode('utf-8')."],
          starter="import hashlib\n\ndef hash_token(token):\n    return hashlib.___(token.___(\"utf-8\")).hexdigest()\n\nh = hash_token(\"abc\")\nprint(len(h))\nprint(h[:16])"),
    stage("l6_09", 7, "medium", "write", "Проверка названия привычки",
          "Напишите `clean_title(title)`: убрать пробелы по краям и схлопнуть повторяющиеся пробелы внутри. Пустое название — ValueError `Название не может быть пустым`, длиннее 40 символов — ValueError `Слишком длинное название`.",
          "def clean_title(title):\n    t = \" \".join(title.split())\n    if not t:\n        raise ValueError(\"Название не может быть пустым\")\n    if len(t) > 40:\n        raise ValueError(\"Слишком длинное название\")\n    return t",
          [asrt("assert clean_title('  Читать   20 минут ') == 'Читать 20 минут'\ntry:\n    clean_title('   ')\n    assert False\nexcept ValueError as e:\n    assert str(e) == 'Название не может быть пустым'"),
           asrt("try:\n    clean_title('я' * 41)\n    assert False\nexcept ValueError as e:\n    assert str(e) == 'Слишком длинное название'\nassert clean_title('я' * 40) == 'я' * 40", hidden=True)],
          ["' '.join(title.split()) убирает лишние пробелы везде.", "Проверяйте длину уже очищенной строки."]),
    stage("l6_09", 8, "hard", "practical", "Лучшая серия",
          "Напишите `best_streak(days)`: days — список строк ISO-дат (могут повторяться, в любом порядке). Верните длину самой длинной серии подряд идущих дней.",
          "from datetime import date\n\ndef best_streak(days):\n    ds = sorted({date.fromisoformat(d) for d in days})\n    best = cur = 0\n    prev = None\n    for d in ds:\n        cur = cur + 1 if prev is not None and (d - prev).days == 1 else 1\n        best = max(best, cur)\n        prev = d\n    return best",
          [asrt("assert best_streak(['2026-11-01', '2026-11-02', '2026-11-04', '2026-11-05', '2026-11-06', '2026-11-02']) == 3\nassert best_streak([]) == 0"),
           asrt("assert best_streak(['2026-12-31', '2027-01-01']) == 2\nassert best_streak(['2026-02-28', '2026-03-01']) == 2", hidden=True)],
          ["Уберите повторы множеством и отсортируйте даты.", "Разница соседних дат (d - prev).days == 1 продолжает серию."]),

    # ================================================================ 10. Финальный проект
    stage("l6_10", 6, "medium", "write", "Статистика чтения",
          "Книги — словари `{\"title\", \"pages\", \"read\"}`. Напишите `stats(books)` → словарь: `read` — всего прочитано страниц, `finished` — сколько книг дочитано, `avg` — средний процент прочитанного (целое число, округление вниз; для пустого списка 0).",
          "def stats(books):\n    if not books:\n        return {\"read\": 0, \"finished\": 0, \"avg\": 0}\n    read = sum(b[\"read\"] for b in books)\n    finished = sum(1 for b in books if b[\"read\"] >= b[\"pages\"])\n    avg = sum(b[\"read\"] * 100 // b[\"pages\"] for b in books) // len(books)\n    return {\"read\": read, \"finished\": finished, \"avg\": avg}",
          [asrt("bs = [{'title': 'A', 'pages': 100, 'read': 100}, {'title': 'B', 'pages': 200, 'read': 50}]\nassert stats(bs) == {'read': 150, 'finished': 1, 'avg': 62}\nassert stats([]) == {'read': 0, 'finished': 0, 'avg': 0}")],
          ["Процент одной книги: read * 100 // pages.", "Средний процент — сумма процентов, делённая на число книг."]),
    stage("l6_10", 7, "medium", "complete", "Меню команд",
          "Вместо длинной цепочки if удобно хранить команды в словаре. Допишите диспетчер команд." + BLANKS,
          "def cmd_help():\n    return \"Команды: помощь, привет\"\n\ndef cmd_hello():\n    return \"Привет!\"\n\nCOMMANDS = {\"помощь\": cmd_help, \"привет\": cmd_hello}\n\nfor line in [\"привет\", \"помощь\", \"пока\"]:\n    handler = COMMANDS.get(line)\n    print(handler() if handler else \"Неизвестная команда\")",
          [io("", "Привет!\nКоманды: помощь, привет\nНеизвестная команда")],
          ["Функцию достаёт COMMANDS.get(line) — для неизвестной команды это None.", "Чтобы получить ответ, функцию нужно вызвать: handler()."],
          starter="def cmd_help():\n    return \"Команды: помощь, привет\"\n\ndef cmd_hello():\n    return \"Привет!\"\n\nCOMMANDS = {\"помощь\": cmd_help, \"привет\": ___}\n\nfor line in [\"привет\", \"помощь\", \"пока\"]:\n    handler = COMMANDS.___(line)\n    print(handler() if handler else \"Неизвестная команда\")"),
    stage("l6_10", 8, "hard", "practical", "Собираем всё вместе",
          "Напишите программу-трекер чтения. Она читает команды до строки `выход`:\n- `добавить Название;Страниц` → `Добавлена: Название`\n- `прочитать Название;N` → добавить N прочитанных страниц (не больше, чем есть в книге) и вывести `Название — P%`; если книги нет — `Нет книги: Название`\n- `список` → по строке `Название — P%` для каждой книги в порядке добавления (или `Список пуст`)\n- иначе → `Неизвестная команда`\nПосле `выход` выведите `Пока!`. P — целый процент, округление вниз.",
          "books = {}\n\ndef percent(name):\n    b = books[name]\n    return b[\"read\"] * 100 // b[\"pages\"]\n\nwhile True:\n    line = input().strip()\n    if line == \"выход\":\n        print(\"Пока!\")\n        break\n    cmd, _, arg = line.partition(\" \")\n    if cmd == \"добавить\":\n        name, pages = arg.split(\";\")\n        books[name] = {\"pages\": int(pages), \"read\": 0}\n        print(\"Добавлена:\", name)\n    elif cmd == \"прочитать\":\n        name, n = arg.split(\";\")\n        if name not in books:\n            print(\"Нет книги:\", name)\n            continue\n        b = books[name]\n        b[\"read\"] = min(b[\"pages\"], b[\"read\"] + int(n))\n        print(f\"{name} — {percent(name)}%\")\n    elif line == \"список\":\n        if not books:\n            print(\"Список пуст\")\n        for name in books:\n            print(f\"{name} — {percent(name)}%\")\n    else:\n        print(\"Неизвестная команда\")",
          [io("список\nдобавить Дюна;400\nпрочитать Дюна;100\nпрочитать Мастер;5\nпрочитать Дюна;500\nсписок\nпривет\nвыход",
              "Список пуст\nДобавлена: Дюна\nДюна — 25%\nНет книги: Мастер\nДюна — 100%\nДюна — 100%\nНеизвестная команда\nПока!"),
           io("добавить A;3\nдобавить B;10\nпрочитать A;1\nсписок\nвыход", "Добавлена: A\nДобавлена: B\nA — 33%\nA — 33%\nB — 0%\nПока!", hidden=True)],
          ["Команду от аргументов отделяет line.partition(' ').", "Аргументы разделены ';' — используйте split(';').", "Прочитанное ограничьте сверху: min(pages, read + n)."]),
]


def add_to(levels):
    """Добавляет шаги 6–8 к проектам уровня 6 (вызывается из build.load_levels)."""
    by_lesson = {l["id"]: l for lv in levels for l in lv["lessons"]}
    for lesson_id, n, s in STAGES:
        lesson = by_lesson[lesson_id]
        task_id = f"{lesson_id}_t{n}"
        assert len(lesson["tasks"]) == n - 1, (task_id, len(lesson["tasks"]))
        lesson["tasks"].append(task(task_id, s["difficulty"], s["kind"], s["title"], s["prompt"], s["solution"],
                                    s["tests"], s["hints"], starter=s["starter"], explanation=s["explanation"]))
