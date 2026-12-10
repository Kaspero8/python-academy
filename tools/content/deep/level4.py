"""Подробные разборы тем уровня 4 «Продвинутый Python»."""
from course_lib import ex

LESSONS = {}

# ---------------------------------------------------------------- l4_01 Исключения
LESSONS["l4_01"] = dict(
    theory="""
    ## Как читать сообщение об ошибке — пошагово
    ```
    Traceback (most recent call last):
      File "main.py", line 5, in <module>
        print(avg([]))
      File "main.py", line 2, in avg
        return sum(nums) / len(nums)
    ZeroDivisionError: division by zero
    ```
    Читайте **снизу вверх**:
    1. **Последняя строка** — тип ошибки и пояснение: делим на ноль.
    2. **Строка над ней** — где именно упало: строка 2, функция avg.
    3. **Выше** — кто вызвал эту функцию: строка 5 вызвала avg с пустым списком.

    Отсюда план исправления: понять, **какое значение** привело к ошибке (пустой список → len = 0), и обработать этот случай **до** опасной строки.

    ## Проверить заранее или поймать?
    ```
    # Проверка заранее                 # Перехват
    if not nums:                       try:
        return 0                           return sum(nums) / len(nums)
    return sum(nums) / len(nums)       except ZeroDivisionError:
                                           return 0
    ```
    Оба способа работают. Проверка понятнее, когда особый случай легко описать условием (пустой список, отрицательное число). Перехват удобнее, когда заранее проверить сложно (корректно ли число в строке, существует ли файл).

    ## raise — когда ошибку создаёте вы
    Функция сама сообщает, что ей передали плохие данные:
    ```
    def set_age(age):
        if age < 0:
            raise ValueError("Возраст не может быть отрицательным")
        return age
    ```
    После `raise` функция **сразу прекращает работу**, как после return, только вместо значения «вылетает» исключение. Тот, кто вызвал функцию, может его поймать.

    Какой тип выбрать:
    ```
    KeyError     нет нужного ключа в словаре
    TypeError    значение не того типа (строка вместо числа)
    ValueError   тип правильный, но значение недопустимое (−5 лет, пустое имя)
    ```

    ## Порядок проверок в валидаторе
    Проверяйте от «самого грубого» к «тонкому»: сначала есть ли ключ, потом тип, потом значение. Иначе проверка значения упадёт раньше времени: `user["age"] > 0` при отсутствии ключа даст KeyError, а при строке — TypeError.
    ```
    def check(user):
        if "age" not in user:
            raise KeyError("age")
        if not isinstance(user["age"], int):
            raise TypeError("age должен быть числом")
        if user["age"] < 0:
            raise ValueError("age отрицательный")
        return True
    ```

    ## Имя исключения в программе
    ```
    try:
        1 / 0
    except Exception as e:
        print(type(e).__name__)   # ZeroDivisionError
        print(e)                  # division by zero
    ```
    `as e` сохраняет объект ошибки в переменную, `type(e).__name__` — имя его класса.
    """,
    example=ex(
        "raise в функции и перехват снаружи",
        """
        def withdraw(balance, amount):
            if amount > balance:
                raise ValueError("Недостаточно средств")
            return balance - amount

        print(withdraw(100, 30))
        try:
            print(withdraw(100, 500))
        except ValueError as e:
            print("Ошибка:", e)
        print("Программа работает дальше")
        """,
        ["Функция снятия денег.",
         "Особый случай: денег не хватает…",
         "…функция прерывается и выбрасывает ValueError с сообщением.",
         "Обычный путь — новый баланс.",
         "Хватает денег — выводится 70.",
         "Опасный вызов оборачиваем в try.",
         "Здесь raise — print не успевает выполниться.",
         "Ловим именно ValueError, e — объект ошибки.",
         "Печать текста ошибки.",
         "Программа не упала и продолжает работу."],
        """
        70
        Ошибка: Недостаточно средств
        Программа работает дальше
        """,
        "raise сообщает о проблеме, а решает, что с ней делать, тот код, который вызвал функцию."),
    plans={
        "l4_01_t1": """
            Как искать ошибку: деление на `len(nums)` падает, когда список пуст. Перед делением добавьте проверку пустого списка и верните 0.
            """,
        "l4_01_t3": """
            План:
            - Первая проверка: `amount <= 0` → `raise ValueError(...)`.
            - Вторая: `amount > balance` → `raise ValueError("Недостаточно средств")`.
            - Если обе прошли — `return balance - amount`.
            """,
        "l4_01_t4": """
            План:
            - Внутри функции: `try:` → `exec(code)`.
            - `except Exception as e:` → верните имя класса ошибки `type(e).__name__`.
            - После try/except (ошибок не было) верните `'OK'`.
            """,
        "l4_01_t5": """
            План (порядок проверок из теории):
            - Для каждого ключа из ("name", "age"): нет в словаре → `raise KeyError(key)`.
            - age не int (`isinstance`) → TypeError.
            - Пустое имя или age вне 0..150 → ValueError.
            - Всё прошло → `return True`.
            """,
    },
)

# ---------------------------------------------------------------- l4_02 try/except/else/finally
LESSONS["l4_02"] = dict(
    theory="""
    ## Какой блок когда выполняется — таблица
    ```
    try:        код, который может упасть
    except:     только если в try возникла подходящая ошибка
    else:       только если в try ошибок НЕ было
    finally:    всегда, в самом конце
    ```
    ```
    что случилось в try      try   except   else   finally
    всё хорошо               да    нет      да     да
    ValueError (поймали)     до    да       нет    да
                             ошибки
    ```
    Когда в try возникает ошибка, **оставшиеся строки try пропускаются** — выполнение прыгает в подходящий except.

    ## Трассировка
    ```
    try:
        n = int("abc")      # ← ошибка ValueError
        print("число", n)   # пропущено
    except ValueError:
        print("не число")   # выполняется
    else:
        print("ок")         # пропущено
    finally:
        print("конец")      # выполняется
    ```
    Вывод: `не число`, `конец`.

    ## Несколько except: от частного к общему
    Python проверяет except-блоки **сверху вниз** и выбирает первый подходящий:
    ```
    try:
        a = float(input())
        b = float(input())
        print(a / b)
    except ValueError:
        print("Ошибка ввода")
    except ZeroDivisionError:
        print("Деление на ноль")
    ```
    ! `except Exception:` первым «съест» все ошибки, и до частных блоков дело не дойдёт.

    ## try внутри цикла: пропустить плохую строку и продолжить
    Если try стоит **внутри** цикла, ошибка ломает только текущий шаг:
    ```
    total, bad = 0, 0
    for s in ["5", "x", "2.5"]:
        try:
            total += float(s)
        except ValueError:
            bad += 1
    print(total, bad)    # 7.5 1
    ```
    Если бы try стоял **снаружи** цикла, первая же ошибка остановила бы весь цикл.

    ## Повтор ввода до корректного значения
    ```
    while True:
        try:
            age = int(input())
            break             # дошли сюда — значит, ошибок не было
        except ValueError:
            print("Введите число")
    ```

    ## Узкий except против широкого
    `except:` без типа (или `except Exception:`) прячет **любые** ошибки — включая опечатки в вашем коде (NameError). Программа «молча» работает неправильно, и найти причину очень трудно. Ловите только ту ошибку, которую ожидаете: `except ValueError:`.
    """,
    example=ex(
        "try в цикле: считаем хорошие и плохие строки",
        """
        data = ["10", "abc", "2.5", "", "7"]
        total = 0
        bad = []
        for s in data:
            try:
                total += float(s)
            except ValueError:
                bad.append(repr(s))
        print("Сумма:", total)
        print("Пропущено:", len(bad), bad)
        """,
        ["Строки ввода, среди них есть плохие.",
         "Сумма хороших чисел.",
         "Список плохих строк для отчёта.",
         "Перебираем строки.",
         "Каждая строка — отдельная попытка.",
         "float понимает и «10», и «2.5».",
         "Ошибка преобразования…",
         "…запоминаем строку; repr показывает её в кавычках, даже пустую.",
         "10 + 2.5 + 7.",
         "Две строки пропущены."],
        """
        Сумма: 19.5
        Пропущено: 2 ["'abc'", "''"]
        """,
        "Благодаря try внутри цикла одна плохая строка не останавливает обработку остальных."),
    plans={
        "l4_02_t1": """
            План: в try — прочитать строку, превратить в int и вывести удвоенное; в `except ValueError:` — вывести «Это не число».
            """,
        "l4_02_t3": """
            План:
            - В try: прочитать два float, вывести `round(a / b, 2)`.
            - Два отдельных except: ValueError → «Ошибка ввода», ZeroDivisionError → «Деление на ноль».
            """,
        "l4_02_t4": """
            Как искать ошибку: сначала уберите широкий except и запустите — Python покажет NameError с опечаткой. Исправьте имя функции, затем верните except, но только `except ValueError:`.
            """,
        "l4_02_t5": """
            План:
            - Сумма s = 0 и счётчик bad = 0.
            - `while True`: читаем строку, `конец` → break.
            - try: `s += float(line)`; except ValueError: `bad += 1` (try внутри цикла!).
            - После цикла две строки: сумма с round до 2 знаков и пропущенные.
            """,
    },
)

# ---------------------------------------------------------------- l4_03 Файлы
LESSONS["l4_03"] = dict(
    theory="""
    ## Что делает каждая часть open
    ```
    with open("notes.txt", "w", encoding="utf-8") as f:
        f.write("Привет\\n")
    ```
    ```
    "notes.txt"         имя файла
    "w"                 режим: запись (файл создаётся или ОЧИЩАЕТСЯ)
    encoding="utf-8"    кодировка, чтобы русские буквы читались правильно
    as f                f — объект файла, через него пишем и читаем
    with …:             после блока файл закрывается сам
    ```
    Режимы: `"r"` — чтение (по умолчанию), `"w"` — перезапись, `"a"` — дописать в конец, `"x"` — создать только новый.

    ## write не добавляет перевод строки
    `print` сам ставит `\\n` в конце, а `write` пишет ровно то, что ему дали:
    ```
    f.write("a")
    f.write("b")       # в файле: ab
    f.write("a\\n")
    f.write("b\\n")     # в файле две строки: a и b
    ```

    ## Четыре способа прочитать
    ```
    f.read()           вся строка целиком: "1\\n2\\n3\\n"
    f.readlines()      список строк:       ["1\\n", "2\\n", "3\\n"]
    f.read().split("\\n")   без \\n, но последний элемент "" (если файл кончается \\n)
    for line in f:     по одной строке, каждая со своим \\n
    ```
    Каждая прочитанная строка **заканчивается `\\n`**. Если её напечатать через print, получится лишняя пустая строка (print добавит ещё один перевод). Поэтому строки чистят: `line.rstrip("\\n")` или `line.strip()`.

    ## Трассировка: запись, дозапись, чтение
    ```
    with open("log.txt", "w", encoding="utf-8") as f:
        f.write("старт\\n")          # файл: старт
    with open("log.txt", "a", encoding="utf-8") as f:
        f.write("шаг\\n")            # файл: старт, шаг
    with open("log.txt", "w", encoding="utf-8") as f:
        f.write("заново\\n")         # файл: заново  (старое стёрто!)
    ```

    ## Файл может не существовать
    Чтение несуществующего файла — **FileNotFoundError**. Типичный шаблон «прочитать, если есть»:
    ```
    def load():
        try:
            with open("data.txt", encoding="utf-8") as f:
                return [line.rstrip("\\n") for line in f]
        except FileNotFoundError:
            return []
    ```
    Так работают почти все программы с сохранением: при первом запуске файла нет — начинаем с пустого списка.

    ## Разбор задачи: счётчик запусков
    **Условие:** функция `run()` хранит в `count.txt` число запусков и возвращает новое значение.
    ```
    def run():
        try:
            with open("count.txt", encoding="utf-8") as f:
                n = int(f.read())
        except FileNotFoundError:
            n = 0
        n += 1
        with open("count.txt", "w", encoding="utf-8") as f:
            f.write(str(n))
        return n
    ```
    План: прочитать старое (или 0) → изменить → перезаписать. `write` принимает только строки, поэтому `str(n)`.
    """,
    example=ex(
        "Записать, дописать, прочитать",
        """
        with open("log.txt", "w", encoding="utf-8") as f:
            f.write("первая\\n")
        with open("log.txt", "a", encoding="utf-8") as f:
            f.write("вторая\\n")
        with open("log.txt", encoding="utf-8") as f:
            raw = f.read()
        print(repr(raw))
        lines = raw.splitlines()
        print(lines, len(lines))
        """,
        ["Режим w — создаём файл (или очищаем существующий).",
         "\\n в конце — чтобы следующая запись начиналась с новой строки.",
         "Режим a — дописываем, старое содержимое сохраняется.",
         "Вторая строка.",
         "Открываем на чтение (режим r по умолчанию).",
         "Читаем всё содержимое одной строкой.",
         "repr показывает переводы строк как \\n.",
         "splitlines делит по переводам строк и не оставляет пустого хвоста.",
         "Две чистые строки."],
        """
        'первая\\nвторая\\n'
        ['первая', 'вторая'] 2
        """,
        "repr(…) — простой способ увидеть «невидимые» символы вроде \\n в строке."),
    plans={
        "l4_03_t1": """
            План: блок with с режимом "w" — записать строку; второй блок with (чтение) — прочитать read() и вывести.
            """,
        "l4_03_t2": """
            План:
            - Список слов из ввода.
            - with open(..., "w"): для каждого слова `f.write(w + "\\n")` — перевод строки добавляйте сами.
            - Второй with: прочитайте строки `readlines()` и выведите их количество.
            """,
        "l4_03_t4": """
            Как искать ошибку: каждая строка из файла уже заканчивается `\\n`, а print добавляет свой. Перед печатью уберите перевод строки методом strip или rstrip.
            """,
        "l4_03_t5": """
            План:
            - add_entry: with open("diary.txt", "a") → write(text + "\\n").
            - read_entries: try → with open на чтение → список строк без "\\n" (rstrip).
            - except FileNotFoundError → пустой список.
            """,
    },
)

# ---------------------------------------------------------------- l4_04 CSV
LESSONS["l4_04"] = dict(
    theory="""
    ## Что возвращают reader и DictReader — по шагам
    Файл `people.csv`:
    ```
    name,age
    Аня,20
    Боря,17
    ```
    ```
    csv.reader(f)       ['name', 'age'], ['Аня', '20'], ['Боря', '17']
                        — списки, заголовок тоже приходит строкой данных
    csv.DictReader(f)   {'name': 'Аня', 'age': '20'}, {'name': 'Боря', 'age': '17'}
                        — словари, ключи взяты из первой строки
    ```
    ! **Все значения — строки.** `'20' + '17'` = `'2017'`, а `sum` от строк падает. Числа переводите явно: `int(row["age"])`, `float(row["price"])`.

    ## Запись: writer и DictWriter
    ```
    import csv
    rows = [["name", "age"], ["Аня", 20]]
    with open("out.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)
    ```
    `newline=""` обязателен: без него на Windows между строками появятся пустые. `writerows` пишет сразу список строк, `writerow` — одну.

    ```
    with open("out.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["name", "age"])
        w.writeheader()                       # строка заголовка
        w.writerow({"name": "Аня", "age": 20})
    ```

    ## Шаблон «агрегировать по ключу»
    Самая частая задача с таблицами — посчитать сумму/количество по категории. Это знакомый счётчик со словарём:
    ```
    totals = {}
    for row in csv.DictReader(f):
        key = row["product"]
        totals[key] = totals.get(key, 0) + float(row["price"])
    ```

    ## Сортировка словаря по значению
    ```
    totals = {"чай": 300.0, "кофе": 900.0, "сок": 150.0}
    pairs = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
    # [('кофе', 900.0), ('чай', 300.0), ('сок', 150.0)]
    result = dict(pairs)   # словарь с ключами в этом порядке
    ```
    `items()` даёт пары (ключ, значение), `kv[1]` — значение, `dict(...)` собирает пары обратно в словарь.

    ## Разбор задачи: средняя оценка по предметам
    **Условие:** CSV `subject,grade`. Вернуть словарь предмет → средняя оценка.

    **План:** собрать для каждого предмета список оценок → посчитать средние.
    ```
    def averages(filename):
        groups = {}
        with open(filename, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                groups.setdefault(row["subject"], []).append(int(row["grade"]))
        return {s: sum(g) / len(g) for s, g in groups.items()}
    ```
    Последняя строка — **словарное включение**: как списковое, только создаёт пары `ключ: значение`.
    """,
    example=ex(
        "CSV в памяти: чтение и подсчёт",
        """
        import csv, io
        data = "product,qty,price\\nчай,2,150\\nкофе,1,400\\nчай,1,150\\n"
        totals = {}
        for row in csv.DictReader(io.StringIO(data)):
            print(row)
            totals[row["product"]] = totals.get(row["product"], 0) + int(row["qty"]) * float(row["price"])
        print(dict(sorted(totals.items(), key=lambda kv: kv[1], reverse=True)))
        """,
        ["io.StringIO позволяет читать строку как файл — удобно для примера.",
         "Содержимое CSV: заголовок и три строки.",
         "Словарь продукт → выручка.",
         "DictReader выдаёт по словарю на строку.",
         "Видно, что qty и price — строки.",
         "Переводим в числа, умножаем и копим по продукту.",
         "Сортируем пары по выручке по убыванию и собираем обратно в словарь."],
        """
        {'product': 'чай', 'qty': '2', 'price': '150'}
        {'product': 'кофе', 'qty': '1', 'price': '400'}
        {'product': 'чай', 'qty': '1', 'price': '150'}
        {'чай': 450.0, 'кофе': 400.0}
        """,
        "С настоящим файлом всё так же, только вместо io.StringIO(data) — open(..., newline=\"\")."),
    plans={
        "l4_04_t2": """
            План: `import csv` → функция открывает файл с "w", `newline=""` и utf-8 → `csv.writer(f).writerows(rows)`.
            """,
        "l4_04_t3": """
            План:
            - Откройте файл, передайте его в `csv.DictReader`.
            - Соберите список возрастов, переводя `r["age"]` в int.
            - Верните сумму / количество.
            """,
        "l4_04_t4": """
            Как искать ошибку: значения из CSV — строки, и сложение склеивает их. Переведите цену в число (float) перед суммированием.
            """,
        "l4_04_t5": """
            План:
            - Словарь res = {}; DictReader по файлу.
            - Для каждой строки: выручка = int(qty) * float(price); копите в res по ключу product через get(…, 0).
            - Верните `dict(sorted(res.items(), key=…, reverse=True))` — сортировка по значению.
            """,
    },
)

# ---------------------------------------------------------------- l4_05 Модули
LESSONS["l4_05"] = dict(
    theory="""
    ## Что делает import — по шагам
    ```
    import math
    ```
    1. Python находит файл модуля (встроенный или ваш `.py`).
    2. Выполняет его код **один раз**.
    3. Создаёт имя `math`, через которое доступно всё внутри: `math.sqrt`, `math.pi`.

    ## Три способа импорта и как потом писать вызов
    ```
    import math                 →  math.sqrt(16)
    from math import sqrt       →  sqrt(16)
    import math as m            →  m.sqrt(16)
    ```
    ! Смешивать нельзя: после `from math import sqrt` имя `math` **не появляется**, и `math.sqrt` даст NameError. И наоборот: после `import math` просто `sqrt` — NameError.

    ## Модули, которые нужны в задачах
    ```
    math          sqrt, hypot, pi, ceil, floor
    random        randint(a, b), choice(seq), shuffle(list), Random(seed)
    collections   Counter — подсчёт; defaultdict — словарь с умолчанием
    datetime      date.fromisoformat("2025-03-01"), разность дат → .days
    string        ascii_letters, digits, punctuation — готовые наборы символов
    ```

    ## Counter — подсчёт в одну строку
    ```
    from collections import Counter
    c = Counter("кот пёс кот кот".split())
    c                     # Counter({'кот': 3, 'пёс': 1})
    c.most_common(1)      # [('кот', 3)]  — список пар!
    word, n = c.most_common(1)[0]   # распаковали первую пару
    ```
    `most_common(1)` возвращает **список** из одной пары, поэтому нужно `[0]`.

    ## Даты
    ```
    from datetime import date
    d1 = date.fromisoformat("2025-01-01")
    d2 = date.fromisoformat("2025-03-01")
    (d2 - d1).days        # 59
    ```
    Разность двух дат — объект «промежуток», у него есть поле `.days`.

    ## Повторяемый «случай»: random.Random(seed)
    Генератор случайных чисел с одинаковым seed выдаёт **одинаковую** последовательность — удобно для проверок и тестов.
    ```
    import random
    r = random.Random(42)
    r.choice("abc"), r.randint(1, 6)
    ```
    Собрать строку из n случайных символов:
    ```
    "".join(r.choice(chars) for _ in range(n))
    ```

    ## Разбор задачи: случайный пин-код
    ```
    import random, string

    def pin(seed, length=4):
        r = random.Random(seed)
        return "".join(r.choice(string.digits) for _ in range(length))
    ```
    План: создать генератор с seed → length раз выбрать цифру → склеить. При одинаковом seed пин-код будет одинаковым.
    """,
    example=ex(
        "Модули стандартной библиотеки в деле",
        """
        import math
        from collections import Counter
        from datetime import date
        print(math.hypot(3, 4), math.ceil(2.1))
        c = Counter("а б а в а б".split())
        print(c.most_common(2))
        days = (date(2025, 3, 1) - date(2025, 1, 1)).days
        print("Дней:", days)
        """,
        ["Модуль целиком — обращаемся через math.",
         "Из модуля collections берём только Counter.",
         "Из datetime — класс date.",
         "Гипотенуза 3-4-5 и округление вверх.",
         "Counter считает каждое слово.",
         "Две самые частые пары (слово, количество).",
         "Разность дат — промежуток, .days даёт число дней.",
         "Январь (31) + февраль 2025 (28) = 59."],
        """
        5.0 3
        [('а', 3), ('б', 2)]
        Дней: 59
        """,
        "Прежде чем писать алгоритм вручную, проверьте — нет ли его в стандартной библиотеке."),
    plans={
        "l4_05_t1": """
            План: `import math` → прочитать два int → `math.sqrt(a*a + b*b)` → round до 2 знаков.
            """,
        "l4_05_t2": """
            План: `from collections import Counter` → Counter от списка слов → `most_common(1)[0]` даёт пару (слово, количество) → распакуйте и выведите.
            """,
        "l4_05_t3": """
            План: `from datetime import date` → обе строки превратите в даты `date.fromisoformat` → верните `(вторая - первая).days`.
            """,
        "l4_05_t4": """
            Как искать ошибку: посмотрите, как сделан импорт и как вызывается функция — они должны совпадать (см. «Три способа импорта»).
            """,
        "l4_05_t5": """
            План:
            - Импортируйте random и string.
            - `rnd = random.Random(seed)`; набор символов: `string.ascii_letters + string.digits`.
            - length раз выберите `rnd.choice(chars)` и склейте через `"".join(...)`.
            """,
    },
)

# ---------------------------------------------------------------- l4_06 Классы и объекты
LESSONS["l4_06"] = dict(
    theory="""
    ## Класс — чертёж, объект — вещь по чертежу
    ```
    class Counter:                # чертёж
        def setup(self):
            self.value = 0
        def inc(self):
            self.value += 1

    a = Counter()                 # объект 1
    b = Counter()                 # объект 2
    ```
    Каждый объект хранит **свои** атрибуты. `a.value` и `b.value` — разные переменные.

    ## Что такое self — разберём вызов
    ```
    a.inc()
    ```
    Python превращает это в `Counter.inc(a)`: объект слева от точки передаётся в метод **первым аргументом**, и внутри метода он называется `self`. Поэтому:
    - каждый метод объявляется с `self` первым параметром;
    - внутри метода атрибуты объекта пишутся через `self.`: `self.value`.

    ## Трассировка двух объектов
    ```
    a.setup()      # a.value = 0
    b.setup()      # b.value = 0
    a.inc()        # a.value = 1
    a.inc()        # a.value = 2
    b.inc()        # b.value = 1
    print(a.value, b.value)    # 2 1
    ```

    ## Без self переменная пропадает
    ```
    def setup(self):
        value = 0         # локальная переменная метода — исчезнет после выхода
        self.value = 0    # атрибут объекта — останется
    ```

    ## Атрибут-список и методы над ним
    Объект может хранить коллекцию и давать методы для работы с ней — так устроены почти все «менеджеры» в программах:
    ```
    class Cart:
        def setup(self):
            self.items = []
        def add(self, name, price):
            self.items.append({"name": name, "price": price})
        def total(self):
            return sum(it["price"] for it in self.items)
        def find(self, name):
            for it in self.items:
                if it["name"] == name:
                    return it
            return None
    ```
    Метод `find` — знакомый шаблон «ищем и возвращаем досрочно». Метод может изменять найденный словарь: `it["price"] = 0` меняет его прямо в списке.

    ## Как решать задачу «создайте класс с методами»
    1. Выпишите, какие **данные** хранит объект → это атрибуты в `setup`/`__init__`.
    2. Для каждого метода решите: он **меняет** данные (ничего не возвращает) или **отвечает на вопрос** (return).
    3. Пишите методы по одному и проверяйте после каждого:
    ```
    c = Cart(); c.setup(); c.add("чай", 100); print(c.total())
    ```

    ## Ещё частые ошибки
    ! `def area():` без self — TypeError: area() takes 0 positional arguments but 1 was given.
    ! `Cart` без скобок — это сам класс, а не объект. Объект создаётся вызовом `Cart()`.
    """,
    example=ex(
        "Два объекта — два набора данных",
        """
        class Cart:
            def setup(self):
                self.items = []
            def add(self, name, price):
                self.items.append((name, price))
            def total(self):
                return sum(p for _, p in self.items)

        a = Cart()
        b = Cart()
        a.setup()
        b.setup()
        a.add("чай", 120)
        a.add("сыр", 300)
        b.add("хлеб", 50)
        print(a.total(), b.total(), len(a.items))
        """,
        ["Чертёж корзины.",
         "Метод подготовки…",
         "…создаёт атрибут items у конкретного объекта (self).",
         "Метод добавления: меняет данные, ничего не возвращает.",
         "Кладём пару (название, цена) в список этого объекта.",
         "Метод-вопрос: возвращает сумму цен.",
         "Суммируем вторые элементы пар.",
         "Первая корзина.",
         "Вторая корзина.",
         "У a появился свой список.",
         "У b — свой.",
         "Добавляем в a.",
         "Ещё в a.",
         "Добавляем в b — корзина a не меняется.",
         "420, 50 и 2 товара в a."],
        "420 50 2",
        "self — это «тот объект, у которого вызвали метод». Поэтому одни и те же методы работают с разными данными."),
    plans={
        "l4_06_t2": """
            Как искать ошибку: TypeError про количество аргументов почти всегда значит, что в определении метода забыли первый параметр self.
            """,
        "l4_06_t4": """
            План:
            - setup: `self.total = 0`.
            - add: `self.total += amount` (ничего не возвращает).
            - get_total: `return self.total`.
            """,
        "l4_06_t5": """
            План:
            - setup: `self.tasks = []`.
            - add: append словаря `{"title": title, "done": False}`.
            - complete: цикл по self.tasks; нашли title → `t["done"] = True` и `return True`; после цикла `return False`.
            - pending: списковое включение — названия задач, у которых done ложно.
            """,
    },
)

# ---------------------------------------------------------------- l4_07 __init__ и магические методы
LESSONS["l4_07"] = dict(
    theory="""
    ## Что происходит при Point(1, 2) — по шагам
    ```
    class Point:
        def __init__(self, x, y):
            self.x = x
            self.y = y

    p = Point(1, 2)
    ```
    1. Python создаёт пустой объект.
    2. Автоматически вызывает `__init__(объект, 1, 2)` → внутри `self` — этот объект, x = 1, y = 2.
    3. `self.x = x` — значение **параметра** x сохраняется в **атрибут** x объекта.
    4. Готовый объект присваивается p.

    Слева `self.x` (атрибут, живёт в объекте), справа `x` (параметр, исчезнет после выхода из `__init__`). Имена совпадают по традиции, но это разные вещи.

    ! `x = x` или `name = name` без `self.` ничего не сохраняет — потом будет AttributeError.

    ## Магические методы: Python вызывает их сам
    ```
    вы пишете       Python вызывает
    str(p), print(p)   p.__str__()
    repr(p), в списке  p.__repr__()
    a + b              a.__add__(b)
    a * 3              a.__mul__(3)
    a == b             a.__eq__(b)
    len(a)             a.__len__()
    abs(a)             a.__abs__()
    ```
    Например, `print([p])` показывает элементы списка через `__repr__`, а `print(p)` — через `__str__` (если его нет, тоже используется `__repr__`).

    ## Оператор возвращает НОВЫЙ объект
    ```
    class Money:
        def __init__(self, rub):
            self.rub = rub
        def __add__(self, other):
            return Money(self.rub + other.rub)
        def __repr__(self):
            return f"Money({self.rub})"

    a = Money(100)
    b = Money(50)
    print(a + b)       # Money(150)
    ```
    Трассировка `a + b`: Python вызывает `a.__add__(b)` → self = a, other = b → создаётся новый `Money(150)`. Объекты a и b не меняются.

    ## __eq__: что значит «равны»
    Без `__eq__` два разных объекта с одинаковыми данными **не равны** (сравниваются как «тот же самый объект»). Вы сами решаете, что считать равенством:
    ```
    def __eq__(self, other):
        return self.rub == other.rub
    ```

    ## Как решать задачу «класс с операторами»
    1. Напишите `__init__` и `__repr__` — тогда объект удобно печатать и проверять.
    2. Добавляйте по одному оператору, проверяя print: `print(Money(1) + Money(2))`.
    3. Каждый оператор, возвращающий «такой же объект», заканчивается `return ИмяКласса(...)`.
    """,
    example=ex(
        "Магические методы на примере денег",
        """
        class Money:
            def __init__(self, rub):
                self.rub = rub
            def __add__(self, other):
                return Money(self.rub + other.rub)
            def __mul__(self, k):
                return Money(self.rub * k)
            def __eq__(self, other):
                return self.rub == other.rub
            def __repr__(self):
                return f"Money({self.rub})"

        a = Money(100)
        print(a + Money(50), a * 3)
        print(a == Money(100), a is Money(100))
        print([a, Money(5)])
        """,
        ["Класс денежной суммы.",
         "Конструктор: Python вызывает его при Money(…)…",
         "…и сохраняет сумму в атрибут объекта.",
         "Оператор + …",
         "…возвращает новый объект с суммой.",
         "Оператор * с числом…",
         "…тоже новый объект.",
         "Оператор ==…",
         "…равны, если равны суммы.",
         "Как показывать объект…",
         "…в виде Money(сумма).",
         "Создаём объект.",
         "a + Money(50) → __add__, a * 3 → __mul__.",
         "== использует наш __eq__; is проверяет «тот же самый объект» — это разные объекты.",
         "В списке объекты показываются через __repr__."],
        """
        Money(150) Money(300)
        True False
        [Money(100), Money(5)]
        """,
        "Магические методы позволяют вашим объектам работать с +, *, ==, print как встроенные типы."),
    plans={
        "l4_07_t2": """
            Как искать ошибку: в конструкторе значение сохраняется в обычную переменную, а не в атрибут объекта. Добавьте `self.` слева от `=`.
            """,
        "l4_07_t3": """
            План:
            - `__init__` сохраняет width и height в self.
            - area и perimeter возвращают формулы через self.
            - `__eq__(self, other)` возвращает сравнение `self.area() == other.area()`.
            """,
        "l4_07_t5": """
            План (по одному методу, проверяя print):
            - `__init__` сохраняет x, y; `__repr__` возвращает `f"Vector({self.x}, {self.y})"`.
            - `__add__(self, other)` → новый Vector из сумм координат.
            - `__mul__(self, k)` → новый Vector из произведений на k.
            - `__eq__` — равны обе координаты; `__abs__` — `(x² + y²) ** 0.5`.
            """,
    },
)

# ---------------------------------------------------------------- l4_08 Наследование
LESSONS["l4_08"] = dict(
    theory="""
    ## Как Python ищет метод — по шагам
    ```
    class Animal:
        def speak(self):
            return "..."
        def intro(self):
            return "Я говорю: " + self.speak()

    class Cat(Animal):
        def speak(self):
            return "Мяу"
    ```
    Вызов `Cat().intro()`:
    ```
    1. Ищем intro в Cat — нет.
    2. Ищем в родителе Animal — есть, выполняем.
    3. Внутри intro: self.speak() — self это объект Cat!
    4. Ищем speak в Cat — есть: "Мяу".
    Итог: "Я говорю: Мяу"
    ```
    Главная мысль: `self.метод()` всегда ищется **начиная с класса самого объекта**. Поэтому метод родителя автоматически использует переопределённые методы наследника.

    ## super().__init__ — зачем
    Если наследник пишет свой `__init__`, родительский **не вызывается сам**. Атрибуты родителя не появятся:
    ```
    class Person:
        def __init__(self, name):
            self.name = name

    class Student(Person):
        def __init__(self, name, grade):
            super().__init__(name)   # пусть родитель заполнит name
            self.grade = grade       # а это — своё
    ```
    Без строки с super у Student не будет `name` → AttributeError.

    ## Переопределить и дополнить
    Наследник может использовать метод родителя внутри своего:
    ```
    class Logger:
        def format(self, msg):
            return msg

    class TimeLogger(Logger):
        def format(self, msg):
            return "[12:00] " + super().format(msg)
    ```

    ## Разбор задачи: скидочная карта
    **Условие:** `Card(owner)` с методом `price(amount)` → amount. `GoldCard(owner, discount=10)` даёт скидку в процентах.
    ```
    class Card:
        def __init__(self, owner):
            self.owner = owner
        def price(self, amount):
            return amount

    class GoldCard(Card):
        def __init__(self, owner, discount=10):
            super().__init__(owner)
            self.discount = discount
        def price(self, amount):
            return amount * (100 - self.discount) / 100
    ```
    **Как думать:** что у наследника **общего** с родителем (owner) — передаём в super; что **нового** (discount) — сохраняем сами; что **ведёт себя иначе** (price) — переопределяем.

    ## Проверки
    `isinstance(obj, Card)` — True и для GoldCard (наследник «является» картой). `issubclass(GoldCard, Card)` — True.
    """,
    example=ex(
        "Метод родителя вызывает метод наследника",
        """
        class Shape:
            def area(self):
                return 0
            def describe(self):
                return f"{type(self).__name__}: площадь {self.area()}"

        class Square(Shape):
            def __init__(self, a):
                self.a = a
            def area(self):
                return self.a * self.a

        print(Shape().describe())
        print(Square(3).describe())
        print(isinstance(Square(1), Shape))
        """,
        ["Базовый класс.",
         "Площадь по умолчанию…",
         "…ноль.",
         "Общий метод для всех фигур…",
         "…берёт имя класса объекта и вызывает self.area().",
         "Наследник.",
         "Свой конструктор…",
         "…сохраняет сторону.",
         "Переопределённая площадь…",
         "…a².",
         "У Shape area() = 0.",
         "describe унаследован, но self.area() найден в Square — 9.",
         "Квадрат является фигурой."],
        """
        Shape: площадь 0
        Square: площадь 9
        True
        """,
        "describe написан один раз в родителе, а работает правильно для любого наследника."),
    plans={
        "l4_08_t2": """
            Как искать ошибку: у наследника свой `__init__`, и родительский не вызывается. Добавьте первой строкой конструктора вызов `super().__init__(name)`.
            """,
        "l4_08_t4": """
            План:
            - Shape: area → 0; describe → `f"Площадь: {self.area()}"`.
            - Circle(Shape): `__init__` сохраняет r; area → 3.14 * r * r.
            - Square(Shape): `__init__` сохраняет a; area → a * a.
            - describe в наследниках не пишите — он унаследуется.
            """,
        "l4_08_t5": """
            План:
            - Account: `__init__(owner, balance=0)`; deposit прибавляет; withdraw — если x > balance → ValueError, иначе вычитает.
            - CreditAccount(Account): `__init__` вызывает super().__init__(owner, balance) и сохраняет limit.
            - Переопределите withdraw: ошибка, если `balance - x < -limit`, иначе вычитаем. deposit наследуется.
            """,
    },
)

# ---------------------------------------------------------------- l4_09 Инкапсуляция
LESSONS["l4_09"] = dict(
    theory="""
    ## Как работает @property — по шагам
    ```
    class Person:
        def __init__(self, age):
            self.age = age            # ← вызовет setter!

        @property
        def age(self):                # getter: чтение p.age
            return self._age

        @age.setter
        def age(self, value):         # setter: запись p.age = …
            if value < 0:
                raise ValueError("Возраст < 0")
            self._age = value
    ```
    ```
    действие          что вызывается          где хранится значение
    Person(20)        __init__ → setter       self._age = 20
    p.age             getter                  читает self._age
    p.age = -5        setter → ValueError     не меняется
    ```
    Снаружи пользуются `p.age` как обычным атрибутом, а внутри работают проверки. Настоящее значение лежит в **другом** атрибуте — с подчёркиванием `_age`.

    ## Почему возникает RecursionError
    ```
    @name.setter
    def name(self, value):
        self.name = value     # ← снова вызывает этот же setter!
    ```
    `self.name = …` внутри setter'а свойства name — это опять запись в свойство, то есть снова вызов setter'а, и так бесконечно. Внутри getter'а и setter'а всегда используйте **внутреннее** имя `self._name`.

    ## Свойство только для чтения
    Если написать только getter (без `@….setter`), то запись `obj.balance = 100` даст AttributeError. Так защищают данные, которые можно менять только методами:
    ```
    class Wallet:
        def __init__(self):
            self._balance = 0
        @property
        def balance(self):
            return self._balance
        def deposit(self, x):
            self._balance += x
    ```

    ## Вычисляемое свойство
    Getter может не хранить значение, а считать его:
    ```
    @property
    def fahrenheit(self):
        return self.celsius * 9 / 5 + 32
    ```

    ## Не отдавайте наружу свой список
    ```
    @property
    def history(self):
        return self._history          # снаружи смогут изменить ваш список
    @property
    def history(self):
        return list(self._history)    # копия — объект защищён
    ```
    Если вернуть сам список, `w.history.append("взлом")` изменит внутренние данные объекта.

    ## Соглашения об именах
    - `_x` — «внутреннее, не трогайте снаружи» (Python не запрещает, это договорённость).
    - `__x` — имя автоматически превращается в `_ИмяКласса__x` (name mangling), чтобы случайно не перекрыть его в наследнике.
    """,
    example=ex(
        "Свойство с проверкой и свойство только для чтения",
        """
        class Temperature:
            def __init__(self, c):
                self.celsius = c
            @property
            def celsius(self):
                return self._c
            @celsius.setter
            def celsius(self, v):
                if v < -273.15:
                    raise ValueError("ниже абсолютного нуля")
                self._c = v
            @property
            def fahrenheit(self):
                return self._c * 9 / 5 + 32

        t = Temperature(25)
        print(t.celsius, t.fahrenheit)
        t.celsius = 100
        print(t.fahrenheit)
        try:
            t.celsius = -300
        except ValueError as e:
            print("Ошибка:", e, "| осталось", t.celsius)
        """,
        ["Класс температуры.",
         "Конструктор…",
         "…записывает через свойство — проверка работает и здесь.",
         "@property превращает следующий метод в getter.",
         "Getter свойства celsius…",
         "…читает внутреннее значение _c.",
         "@celsius.setter — метод для записи в то же свойство.",
         "Setter получает новое значение v.",
         "Проверка допустимости…",
         "…ошибка, если нарушено.",
         "Сохраняем во ВНУТРЕННИЙ атрибут _c (не в self.celsius!).",
         "Ещё одно свойство…",
         "…без setter'а — только для чтения…",
         "…считается из _c при каждом чтении.",
         "Создаём объект: 25 °C.",
         "Чтение двух свойств.",
         "Запись через setter.",
         "Фаренгейты пересчитались сами.",
         "Пробуем недопустимое значение…",
         "…setter выбрасывает ValueError.",
         "Ловим ошибку…",
         "…значение осталось прежним."],
        """
        25 77.0
        212.0
        Ошибка: ниже абсолютного нуля | осталось 100
        """,
        "Свойство выглядит как атрибут, но каждое чтение и запись проходят через ваши методы."),
    plans={
        "l4_09_t1": """
            План:
            - `__init__`: `self.age = age` (запишет через setter).
            - getter `age` возвращает `self._age`.
            - setter: если значение вне 0..150 — ValueError, иначе `self._age = value`.
            """,
        "l4_09_t2": """
            Как искать ошибку: внутри setter'а запись идёт в само свойство `self.name`, и setter вызывает сам себя. Храните значение во внутреннем атрибуте `self._name` — и в getter'е читайте его же.
            """,
        "l4_09_t4": """
            План:
            - `__init__`: `self._balance = 0`, `self._history = []`.
            - Свойство balance (только getter) → `self._balance`.
            - Свойство history → КОПИЯ списка `list(self._history)`.
            - deposit: x <= 0 → ValueError; иначе прибавить и записать `f"+{x}"` в историю.
            - spend: x <= 0 или x > баланса → ValueError; иначе вычесть и записать `f"-{x}"`.
            """,
        "l4_09_t5": """
            План (почти как пример выше):
            - Свойство celsius с getter'ом и setter'ом (проверка ≥ −273.15), значение во внутреннем атрибуте.
            - Свойство fahrenheit только с getter'ом: формула через внутреннее значение.
            """,
    },
)

# ---------------------------------------------------------------- l4_10 Полиморфизм
LESSONS["l4_10"] = dict(
    theory="""
    ## Один вызов — разное поведение
    Полиморфизм — это когда код вызывает **одинаковый метод** у разных объектов, а каждый объект выполняет **свою** версию:
    ```
    class Duck:
        def sound(self):
            return "Кря"
    class Robot:
        def sound(self):
            return "Бип"

    for x in [Duck(), Robot()]:
        print(x.sound())
    ```
    Цикл не знает и не проверяет, кто перед ним, — просто вызывает `sound()`. Duck и Robot даже не связаны наследованием: Python важно лишь, **есть ли у объекта нужный метод** («если крякает как утка — это утка», duck typing).

    ## Цепочка if/isinstance — признак, что нужен полиморфизм
    ```
    def describe(x):                       # плохо
        if isinstance(x, Fish):
            return "плавает"
        elif isinstance(x, Bird):
            return "летает"
    ```
    Каждый новый класс заставляет переписывать функцию. Лучше перенести поведение **в сами классы**:
    ```
    class Fish:
        def describe(self):
            return "плавает"
    class Bird:
        def describe(self):
            return "летает"

    def describe(x):                       # хорошо
        return x.describe()
    ```
    Добавить новый класс — значит просто написать в нём `describe`, функцию трогать не нужно.

    ## Абстрактный класс — «договор»
    ```
    from abc import ABC, abstractmethod

    class Shape(ABC):
        @abstractmethod
        def area(self):
            pass
        def report(self):
            return f"Площадь: {self.area()}"
    ```
    - Создать `Shape()` нельзя — TypeError: Can't instantiate abstract class.
    - Наследник **обязан** реализовать area, иначе его тоже нельзя создать.
    - Обычные методы (report) наследуются и вызывают area конкретного наследника.

    ## Трассировка notify_all
    ```
    class Notifier(ABC):
        @abstractmethod
        def send(self, user, text): pass
        def notify_all(self, users, text):
            return [self.send(u, text) for u in users]

    class Sms(Notifier):
        def send(self, user, text):
            return f"sms:{user}:{text}"

    Sms().notify_all(["аня", "боря"], "привет")
    ```
    ```
    u = "аня"  → self.send → Sms.send → "sms:аня:привет"
    u = "боря" → "sms:боря:привет"
    результат: ['sms:аня:привет', 'sms:боря:привет']
    ```

    ## Сумма по разным объектам
    ```
    total = sum(s.area() for s in shapes)
    ```
    Генератор вызывает area() у каждой фигуры — круг считает по своей формуле, прямоугольник по своей.
    """,
    example=ex(
        "Абстрактный класс и два наследника",
        """
        from abc import ABC, abstractmethod

        class Shape(ABC):
            @abstractmethod
            def area(self):
                pass
            def report(self):
                return f"{type(self).__name__}: {self.area()}"

        class Rect(Shape):
            def __init__(self, w, h):
                self.w, self.h = w, h
            def area(self):
                return self.w * self.h

        class Circle(Shape):
            def __init__(self, r):
                self.r = r
            def area(self):
                return round(3.14 * self.r ** 2, 2)

        shapes = [Rect(2, 3), Circle(1)]
        for s in shapes:
            print(s.report())
        print("Всего:", sum(s.area() for s in shapes))
        try:
            Shape()
        except TypeError:
            print("Shape создать нельзя")
        """,
        ["Импорт инструментов для абстрактных классов.",
         "Абстрактный базовый класс.",
         "Помечаем метод как обязательный…",
         "…для наследников.",
         "Тело не нужно.",
         "Общий метод…",
         "…вызывает area() конкретного объекта.",
         "Прямоугольник.",
         "Конструктор…",
         "…сохраняет стороны.",
         "Реализация area…",
         "…w · h.",
         "Круг.",
         "Конструктор…",
         "…сохраняет радиус.",
         "Своя area…",
         "…π r².",
         "Список разных фигур.",
         "Один и тот же вызов…",
         "…даёт разный результат.",
         "6 + 3.14.",
         "Попытка создать абстрактный класс…",
         "…TypeError.",
         "Ловим её.",
         "Сообщение."],
        """
        Rect: 6
        Circle: 3.14
        Всего: 9.14
        Shape создать нельзя
        """,
        "Код, работающий со списком фигур, не знает их типов — он лишь вызывает общие методы."),
    plans={
        "l4_10_t3": """
            План:
            - Rect: `__init__` сохраняет w, h; area → w * h.
            - Circle: `__init__` сохраняет r; area → 3.14 * r ** 2.
            - total_area: `round(sum(s.area() for s in shapes), 2)`.
            """,
        "l4_10_t4": """
            Как искать ошибку: вместо проверок isinstance перенесите ответ в классы — у каждого свой метод describe(self). Функция describe(x) должна только вызвать x.describe().
            """,
        "l4_10_t5": """
            План:
            - `from abc import ABC, abstractmethod`.
            - Notifier(ABC): send помечен @abstractmethod (тело `pass`); notify_all возвращает список `self.send(u, text)` для каждого u.
            - EmailNotifier и PushNotifier наследуют Notifier и реализуют send через f-строку (у Push текст `.upper()`).
            """,
    },
)

# ---------------------------------------------------------------- l4_11 Итераторы
LESSONS["l4_11"] = dict(
    theory="""
    ## Что на самом деле делает for
    Цикл `for x in data:` Python выполняет примерно так:
    ```
    it = iter(data)           # получить итератор
    while True:
        try:
            x = next(it)      # взять следующий элемент
        except StopIteration:
            break             # элементы кончились
        # тело цикла
    ```
    - **Итерируемый** объект (список, строка, словарь) умеет выдавать итератор через `iter()`.
    - **Итератор** выдаёт элементы по одному через `next()` и, когда они кончились, выбрасывает **StopIteration**.

    ## Трассировка next
    ```
    it = iter("ab")
    next(it)     # 'a'
    next(it)     # 'b'
    next(it)     # StopIteration
    ```
    Итератор помнит позицию и идёт **только вперёд**. Пройденный итератор пуст: второй цикл по нему не выполнится ни разу.

    ## Свой итератор: два метода
    ```
    class CountDown:
        def __init__(self, start):
            self.n = start
        def __iter__(self):
            return self              # итератор возвращает сам себя
        def __next__(self):
            if self.n <= 0:
                raise StopIteration  # сигнал «конец»
            value = self.n
            self.n -= 1              # сдвиг позиции!
            return value
    ```
    ```
    вызов next   self.n до   вернул   self.n после
    1            3           3        2
    2            2           2        1
    3            1           1        0
    4            0           StopIteration
    ```
    ! Если забыть сдвиг (`self.n -= 1`) или условие остановки, итератор будет выдавать одно и то же бесконечно — программа «зависнет».

    ## Итератор и итерируемый объект — разница
    Объект, у которого `__iter__` возвращает `self`, одноразовый. Чтобы объект можно было перебирать **много раз**, его `__iter__` должен каждый раз создавать **новый** итератор:
    ```
    class Team:
        def __init__(self, names):
            self.names = names
        def __iter__(self):
            return iter(self.names)   # новый итератор при каждом for
    ```

    ## Разбор задачи: первые n элементов
    ```
    def first(iterable, n):
        it = iter(iterable)
        res = []
        for _ in range(n):
            try:
                res.append(next(it))
            except StopIteration:
                break
        return res
    ```
    План: получить итератор → n раз попросить элемент → если кончились раньше, выйти.
    """,
    example=ex(
        "Ручной перебор через iter и next",
        """
        it = iter([10, 20])
        print(next(it))
        print(next(it))
        try:
            next(it)
        except StopIteration:
            print("элементы кончились")
        print(list(it))
        print(list(iter([10, 20])))
        """,
        ["Итератор по списку из двух чисел.",
         "Первый элемент.",
         "Второй.",
         "Третьего нет…",
         "…next выбрасывает StopIteration.",
         "Ловим сигнал конца.",
         "Сообщение.",
         "Итератор уже пройден — он пуст.",
         "Новый итератор по тому же списку снова выдаёт всё."],
        """
        10
        20
        элементы кончились
        []
        [10, 20]
        """,
        "for делает то же самое автоматически: вызывает next, пока не получит StopIteration."),
    plans={
        "l4_11_t2": """
            План (как разбор в теории): `it = iter(iterable)` → n раз `next(it)` в try → при StopIteration break → вернуть список.
            """,
        "l4_11_t3": """
            План:
            - `__init__`: сохраните limit и текущее значение `self.n = 0`.
            - `__iter__` возвращает self.
            - `__next__`: если n > limit → StopIteration; иначе запомните значение, увеличьте n на 2, верните значение.
            """,
        "l4_11_t4": """
            Как искать ошибку: в `__next__` нет условия остановки или не сдвигается позиция. Проверьте, что при `i >= len(word)` выбрасывается StopIteration и что i увеличивается на каждом шаге.
            """,
        "l4_11_t5": """
            План:
            - `__init__`: сохраните список элементов и size.
            - `__iter__` каждый раз возвращает НОВЫЙ итератор: например, `iter(список_страниц)`.
            - Страницы: срезы `items[i:i + size]` для i от 0 до len с шагом size.
            """,
    },
)

# ---------------------------------------------------------------- l4_12 Генераторы
LESSONS["l4_12"] = dict(
    theory="""
    ## yield — «вернуть и поставить на паузу»
    ```
    def gen():
        print("старт")
        yield 1
        print("после 1")
        yield 2
        print("конец")
    ```
    ```
    g = gen()        ничего не печатается — функция ещё не начала работу
    next(g)          "старт",   вернул 1,  пауза на первом yield
    next(g)          "после 1", вернул 2,  пауза на втором yield
    next(g)          "конец",   StopIteration — функция закончилась
    ```
    Генераторная функция при вызове не выполняет тело, а возвращает **генератор** — итератор, который продолжает работу с места паузы при каждом next.

    ## return против yield
    ```
    def chunks_wrong(a, n):           def chunks(a, n):
        for i in range(0, len(a), n):     for i in range(0, len(a), n):
            return a[i:i + n]                 yield a[i:i + n]
    ```
    `return` завершает функцию на первом шаге цикла — вы получите только первый кусок. `yield` отдаёт кусок и **продолжает** цикл при следующем запросе.

    ## Бесконечный генератор
    ```
    def naturals():
        n = 1
        while True:
            yield n
            n += 1
    ```
    `while True` здесь не опасен: генератор считает следующее значение только по запросу. Берут нужное количество, например через `itertools.islice(naturals(), 5)` или цикл с break.

    ## Одновременное присваивание a, b = b, a + b
    ```
    a, b = 0, 1
    a, b = b, a + b    # справа считается (1, 0+1) → a = 1, b = 1
    a, b = b, a + b    # (1, 1+1)                → a = 1, b = 2
    a, b = b, a + b    # (2, 1+2)                → a = 2, b = 3
    ```
    Правая часть вычисляется **целиком до** присваивания — поэтому старое a не теряется.

    ## Конвейер генераторов
    Генераторы можно соединять: каждый берёт элементы у предыдущего.
    ```
    def numbers(text):
        for part in text.split():
            yield int(part)

    def evens(nums):
        for n in nums:
            if n % 2 == 0:
                yield n

    list(evens(numbers("1 2 3 4")))    # [2, 4]
    ```
    Читается изнутри наружу: `numbers` выдаёт числа → `evens` пропускает чётные → `list` собирает. Каждый генератор решает одну маленькую задачу.

    ## Генераторное выражение
    `(x * x for x in range(5))` — как списковое включение, но в круглых скобках и без создания списка в памяти. Внутри вызова функции скобки можно не удваивать: `sum(x * x for x in range(5))`.
    """,
    example=ex(
        "Генератор работает по запросу",
        """
        def countdown(n):
            print("старт")
            while n > 0:
                yield n
                n -= 1
            print("готово")

        g = countdown(2)
        print("генератор создан")
        print(next(g))
        print(next(g))
        print(list(g))
        """,
        ["Генераторная функция.",
         "Выполнится только при первом next.",
         "Пока n положительно…",
         "…отдаём n и замираем.",
         "Продолжаем отсюда при следующем запросе.",
         "Цикл закончился — печать перед завершением.",
         "Создаём генератор — тело ещё не запускалось.",
         "Видно: «старт» ещё не напечатан.",
         "Первый next: «старт», затем 2.",
         "Второй next: продолжаем после yield, n = 1.",
         "list забирает остаток: цикл кончается, печатается «готово», элементов больше нет."],
        """
        генератор создан
        старт
        2
        1
        готово
        []
        """,
        "Генератор выполняет ровно столько кода, сколько нужно, чтобы выдать следующее значение."),
    plans={
        "l4_12_t3": """
            План: `a, b = 0, 1` → бесконечный цикл → `yield a` → `a, b = b, a + b` (см. трассировку в теории).
            """,
        "l4_12_t4": """
            Как искать ошибку: return завершает функцию на первом же шаге цикла. Замените его на yield, чтобы функция выдала все куски по очереди.
            """,
        "l4_12_t5": """
            План — четыре маленькие функции:
            - read_lines: для каждой строки `text.split("\\n")` → strip → если не пустая, yield.
            - only_errors: yield строки, начинающиеся с "ERROR".
            - messages: yield часть после ": " — `line.split(": ", 1)[1]`.
            - errors: `list(messages(only_errors(read_lines(text))))`.
            """,
    },
)

# ---------------------------------------------------------------- l4_13 Декораторы
LESSONS["l4_13"] = dict(
    theory="""
    ## Шаг 1: функции — это значения
    Функцию можно положить в переменную, передать в другую функцию и вернуть из функции:
    ```
    def hello():
        return "привет"
    f = hello          # без скобок — сама функция
    f()                # "привет"
    ```

    ## Шаг 2: обёртка
    Декоратор — функция, которая получает функцию и возвращает **новую** функцию-обёртку:
    ```
    def loud(func):
        def wrapper():
            return func().upper()
        return wrapper

    hello = loud(hello)
    hello()            # "ПРИВЕТ"
    ```
    ```
    loud(hello)        создаёт wrapper, внутри которого func = старая hello
    hello = …          имя hello теперь указывает на wrapper
    hello()            вызывается wrapper → вызывает старую hello → .upper()
    ```

    ## Шаг 3: синтаксис @
    ```
    @loud
    def hello():
        return "привет"
    ```
    — это ровно `hello = loud(hello)`, написанное короче.

    ## Шаг 4: аргументы и результат
    Чтобы обёртка подходила к любой функции, она принимает всё (`*args, **kwargs`), передаёт дальше и **возвращает результат**:
    ```
    def log(func):
        def wrapper(*args, **kwargs):
            print("вызов", func.__name__)
            return func(*args, **kwargs)
        return wrapper
    ```
    ! Самая частая ошибка — забыть `return` перед `func(...)`: декорированная функция будет возвращать None.

    ## Состояние в атрибуте обёртки
    Функция — объект, ей можно добавить атрибут:
    ```
    def count_calls(func):
        def wrapper(*args, **kwargs):
            wrapper.calls += 1
            return func(*args, **kwargs)
        wrapper.calls = 0     # задаём ДО первого вызова
        return wrapper
    ```

    ## Декоратор с параметром — три уровня
    `@repeat(3)` — сначала вызывается `repeat(3)`, он возвращает обычный декоратор, который уже применяется к функции:
    ```
    def repeat(n):                     # 1. принимает параметр
        def decorator(func):           # 2. принимает функцию
            def wrapper(*args, **kwargs):   # 3. заменяет функцию
                for _ in range(n):
                    result = func(*args, **kwargs)
                return result
            return wrapper
        return decorator
    ```
    Каждый уровень возвращает следующий: `repeat` → `decorator` → `wrapper`.

    ## Повтор при ошибке — логика
    ```
    for попытка in range(times):
        try:
            return func(...)       # успех — сразу выходим
        except Exception as e:
            last = e               # запоминаем и пробуем снова
    raise last                     # все попытки неудачны
    ```
    `functools.wraps(func)` над wrapper сохраняет имя и описание исходной функции — хорошая привычка.
    """,
    example=ex(
        "Декоратор по шагам: без @ и с @",
        """
        def shout(func):
            def wrapper(*args, **kwargs):
                result = func(*args, **kwargs)
                return result.upper() + "!"
            return wrapper

        def greet(name):
            return "привет, " + name
        print(greet("аня"))
        greet = shout(greet)
        print(greet("аня"))

        @shout
        def bye(name):
            return "пока, " + name
        print(bye("боря"))
        """,
        ["Декоратор получает функцию.",
         "Обёртка принимает любые аргументы.",
         "Вызывает исходную функцию с теми же аргументами…",
         "…и возвращает изменённый результат.",
         "Декоратор возвращает обёртку.",
         "Обычная функция.",
         "Возвращает приветствие.",
         "Пока без декоратора.",
         "Декорируем вручную: имя greet теперь — обёртка.",
         "Тот же вызов — результат изменён.",
         "То же самое через синтаксис @.",
         "Функция bye сразу обёрнута.",
         "…её результат…",
         "…проходит через обёртку."],
        """
        привет, аня
        ПРИВЕТ, АНЯ!
        ПОКА, БОРЯ!
        """,
        "@shout над функцией — это просто сокращение для bye = shout(bye)."),
    plans={
        "l4_13_t1": """
            План: декоратор принимает func → внутри wrapper(*args, **kwargs) вызывает func с теми же аргументами и возвращает результат * 2 → декоратор возвращает wrapper (без скобок).
            """,
        "l4_13_t2": """
            Как искать ошибку: обёртка вызывает исходную функцию, но не возвращает её результат. Добавьте return перед вызовом func(...).
            """,
        "l4_13_t3": """
            План:
            - Внутри декоратора опишите wrapper: увеличить `wrapper.calls` на 1 и вернуть результат func.
            - ПОСЛЕ определения wrapper и ДО return: `wrapper.calls = 0`.
            - Верните wrapper.
            """,
        "l4_13_t5": """
            План (три уровня):
            - retry(times) возвращает decorator; decorator(func) возвращает wrapper.
            - wrapper: цикл times раз; в try — `return func(*args, **kwargs)`; в except — запомнить ошибку в last.
            - После цикла — `raise last`.
            """,
    },
)

# ---------------------------------------------------------------- l4_14 Контекстные менеджеры
LESSONS["l4_14"] = dict(
    theory="""
    ## Что делает with — по шагам
    ```
    with Manager() as x:
        тело
    ```
    ```
    1. m = Manager()
    2. x = m.__enter__()          подготовка; результат попадает в x
    3. выполняется тело
    4. m.__exit__(тип, ошибка, traceback)   уборка — ВСЕГДА, даже при ошибке
    ```
    Если тело прошло без ошибок, в `__exit__` приходят три `None`. Если была ошибка — её тип, объект и traceback.

    ## Что возвращает __exit__
    - `False` (или ничего) — ошибка летит дальше, как обычно.
    - `True` — ошибка **подавлена**, программа продолжается после with.
    ```
    class Quiet:
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc, tb):
            return exc_type is ZeroDivisionError   # глушим только деление на ноль

    with Quiet():
        1 / 0
    print("живём дальше")
    ```
    Подавлять только нужный тип: `issubclass(exc_type, нужный)` — True и для наследников нужного типа. Перед этим проверьте `exc_type is not None`.

    ## Менеджер через генератор
    ```
    from contextlib import contextmanager

    @contextmanager
    def tag(name):
        print(f"<{name}>")      # это __enter__
        yield                   # здесь выполняется тело with
        print(f"</{name}>")     # это __exit__
    ```
    ! Если в теле with возникла ошибка, она «вылетает» из строки `yield`, и код после yield **не выполнится**. Чтобы уборка работала всегда, оберните yield:
    ```
    @contextmanager
    def tag(name):
        print(f"<{name}>")
        try:
            yield
        finally:
            print(f"</{name}>")
    ```

    ## Откат изменений — идея транзакции
    ```
    __enter__:  сохранить копию данных
    тело:       менять данные
    __exit__:   ошибка? → вернуть данные из копии; не подавлять ошибку
    ```
    Тонкость: вернуть нужно в **тот же объект**, а не создать новый, иначе остальные части программы продолжат видеть испорченный словарь:
    ```
    self.data.clear()
    self.data.update(self.backup)    # тот же объект, старое содержимое
    ```
    `self.data = self.backup` здесь не подходит: поменяется только атрибут менеджера, а исходный словарь останется испорченным.
    """,
    example=ex(
        "Порядок вызовов в контекстном менеджере",
        """
        class Show:
            def __enter__(self):
                print("вход")
                return "ресурс"
            def __exit__(self, exc_type, exc, tb):
                print("выход, ошибка:", exc_type.__name__ if exc_type else None)
                return exc_type is ValueError

        with Show() as r:
            print("тело получило", r)
        with Show():
            raise ValueError("плохо")
        print("ValueError подавлена")
        """,
        ["Класс-менеджер.",
         "Вход в with…",
         "…печать…",
         "…то, что вернёт __enter__, попадёт в переменную после as.",
         "Выход из with — вызывается всегда.",
         "Печатаем, была ли ошибка.",
         "True только для ValueError — её подавляем.",
         "Первый with без ошибки.",
         "Тело получило строку из __enter__.",
         "Второй with…",
         "…в теле ошибка.",
         "Программа продолжилась: __exit__ вернул True."],
        """
        вход
        тело получило ресурс
        выход, ошибка: None
        вход
        выход, ошибка: ValueError
        ValueError подавлена
        """,
        "__exit__ получает информацию об ошибке и сам решает, подавить её или пропустить дальше."),
    plans={
        "l4_14_t1": """
            План: `from contextlib import contextmanager` → декоратор над функцией brackets → print("(") → yield → print(")").
            """,
        "l4_14_t3": """
            План:
            - `__init__` сохраняет exc_type.
            - `__enter__` возвращает self.
            - `__exit__` возвращает True, только если ошибка была (`exc_type is not None`) и она нужного типа (`issubclass(exc_type, self.exc_type)`).
            """,
        "l4_14_t4": """
            Как искать ошибку: при исключении код после yield не выполняется. Оберните yield в try/finally и перенесите печать «готово» в finally.
            """,
        "l4_14_t5": """
            План:
            - `__init__` сохраняет data.
            - `__enter__`: `self.backup = dict(self.data)` (копия) и вернуть self.data.
            - `__exit__`: если exc_type не None — `self.data.clear()` и `self.data.update(self.backup)`; вернуть False, чтобы ошибка пошла дальше.
            """,
    },
)
