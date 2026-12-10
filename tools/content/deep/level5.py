"""Подробные разборы тем уровня 5 «Практический Python»."""
from course_lib import ex

LESSONS = {}

# ---------------------------------------------------------------- l5_01 JSON
LESSONS["l5_01"] = dict(
    theory="""
    ## Четыре функции json — какая для чего
    ```
                     со СТРОКОЙ          с ФАЙЛОМ
    JSON → Python    json.loads(text)    json.load(f)
    Python → JSON    json.dumps(obj)     json.dump(obj, f)
    ```
    Запомнить просто: буква **s** на конце — **string** (строка).

    ## Что происходит при loads — по шагам
    ```
    text = '{"name": "Аня", "tags": ["a", "b"], "vip": true}'
    d = json.loads(text)
    ```
    ```
    JSON                 Python
    { … }                dict
    [ … ]                list
    "Аня"                str
    true / false         True / False
    null                 None
    ```
    После loads это **обычный словарь**: `d["name"]`, `d["tags"][0]`, `len(d["tags"])`.

    ## Как добраться до вложенных данных
    Ответы API почти всегда вложенные. Идите по одному уровню и печатайте, что получилось:
    ```
    resp = json.loads('{"data": {"users": [{"name": "Аня", "age": 20}]}}')
    resp["data"]                      # словарь
    resp["data"]["users"]             # список
    resp["data"]["users"][0]          # словарь первого пользователя
    resp["data"]["users"][0]["name"]  # 'Аня'
    ```
    > Если не понимаете структуру — `print(json.dumps(resp, indent=2, ensure_ascii=False))` покажет её «лесенкой».

    ## Частые требования к dumps
    - `ensure_ascii=False` — русские буквы остаются буквами, а не `\\u0410…`.
    - `indent=2` — красивый многострочный вид.
    - Ключи в JSON — всегда строки: `json.dumps({1: "a"})` → `'{"1": "a"}'`.

    ## Шаблон «загрузить — изменить — сохранить»
    ```
    def load():
        try:
            with open("data.json", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []                     # файла нет или он испорчен

    def save(items):
        with open("data.json", "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False)
    ```
    Новый id «на один больше максимального»:
    ```
    new_id = max((it["id"] for it in items), default=0) + 1
    ```
    `default=0` — что вернуть, если список пуст (иначе max упадёт с ValueError).

    ## Ещё частые ошибки
    ! JSON требует **двойные** кавычки: `{'a': 1}` — это не JSON, будет JSONDecodeError.
    ! `True`, `None` с заглавной — это Python, а в JSON `true`, `null`.
    ! Последняя запятая `[1, 2,]` в JSON запрещена.
    """,
    example=ex(
        "Ответ API: разобрать, найти, собрать новый JSON",
        """
        import json
        text = '{"cities": [{"name": "Казань", "pop": 1300}, {"name": "Сочи", "pop": 440}], "ok": true}'
        data = json.loads(text)
        print(type(data).__name__, data["ok"])
        big = max(data["cities"], key=lambda c: c["pop"])
        print(big["name"])
        names = [c["name"] for c in data["cities"]]
        print(json.dumps({"names": names, "count": len(names)}, ensure_ascii=False))
        """,
        ["Модуль json.",
         "Строка JSON, как её присылает сервер.",
         "loads превращает строку в словарь Python.",
         "Это dict, а JSON-ное true стало True.",
         "Самый крупный город: max с ключом по полю pop.",
         "Берём поле name найденного словаря.",
         "Список всех названий.",
         "dumps собирает новый JSON; ensure_ascii=False оставляет кириллицу читаемой."],
        """
        dict True
        Казань
        {"names": ["Казань", "Сочи"], "count": 2}
        """,
        "После loads работа с JSON — это обычная работа со словарями и списками."),
    plans={
        "l5_01_t3": """
            Как искать ошибку: посмотрите на строку с данными — в JSON строки и ключи пишутся только в двойных кавычках. Замените одинарные кавычки внутри данных на двойные и проверьте, нет ли запятой перед закрывающей скобкой — в JSON она запрещена.
            """,
        "l5_01_t4": """
            План:
            - `json.loads(text)["cities"]` — список словарей.
            - `max(…, key=lambda c: c["population"])` — словарь самого большого города.
            - Верните его `["name"]`.
            """,
        "l5_01_t5": """
            План (шаблон из теории):
            - load: try → json.load из файла; except (FileNotFoundError, json.JSONDecodeError) → [].
            - save: open(..., "w") → json.dump(notes, f, ensure_ascii=False).
            - add: notes = load() → new_id = max(id, default=0) + 1 → append словаря → save → return new_id.
            """,
    },
)

# ---------------------------------------------------------------- l5_02 HTTP
LESSONS["l5_02"] = dict(
    theory="""
    ## Путь запроса — по шагам
    ```
    https://api.example.com/v1/search?q=кот&page=2
    ```
    ```
    1. Клиент берёт хост api.example.com и подключается к нему.
    2. Отправляет запрос:  GET /v1/search?q=%D0%BA%D0%BE%D1%82&page=2
                            заголовки: Accept: application/json, …
    3. Сервер отвечает:    статус 200, заголовки, тело (часто JSON)
    4. Клиент проверяет статус и разбирает тело.
    ```

    ## Разбор URL на части
    ```
    from urllib.parse import urlparse, parse_qsl
    u = urlparse("https://site.ru/shop/items?color=red&size=M#top")
    u.scheme     # 'https'
    u.netloc     # 'site.ru'
    u.path       # '/shop/items'
    u.query      # 'color=red&size=M'
    parse_qsl(u.query)   # [('color', 'red'), ('size', 'M')] — пары в порядке появления
    ```

    ## Сборка URL
    Параметры склеивать вручную опасно: пробелы, `&` и русские буквы нужно кодировать. Это делает `urlencode`:
    ```
    from urllib.parse import urlencode
    urlencode({"q": "кот и пёс", "page": 2})
    # 'q=%D0%BA%D0%BE%D1%82+%D0%B8+%D0%BF%D1%91%D1%81&page=2'
    ```
    Склейка base и path без двойных слэшей:
    ```
    base.rstrip("/") + "/" + path.lstrip("/")
    ```

    ## Статус ответа — первое, что проверяем
    ```
    2xx  успех             200 OK, 201 Created, 204 No Content
    3xx  перенаправление   301, 302
    4xx  ошибка клиента    400 плохой запрос, 401 нет доступа, 404 не найдено, 429 слишком часто
    5xx  ошибка сервера    500, 503
    ```
    По первой цифре удобно проверять диапазоном: `200 <= code < 300`.

    ## Надёжный запрос: тайм-аут, статус, повтор
    Сеть ненадёжна: запрос может зависнуть или оборваться. Поэтому:
    1. **Тайм-аут** — всегда: `urlopen(url, timeout=10)`. Без него программа может ждать вечно.
    2. **Проверка статуса** перед разбором тела.
    3. **Повтор** только для временных ошибок (тайм-аут, обрыв), а не для всех подряд:
    ```
    def get_retry(opener, url, attempts=3):
        for _ in range(attempts):
            try:
                return opener(url, timeout=10)   # успех — выходим
            except (TimeoutError, ConnectionError):
                continue                          # пробуем снова
        return None                               # все попытки неудачны
    ```
    Ошибки другого типа (например, ValueError в нашем коде) не перехватываются — их нужно увидеть и исправить.

    ## Почему в задачах «opener» вместо настоящей сети
    Функция получает «открыватель» параметром — в реальной программе это `urllib.request.urlopen`, а в проверке — подделка, которая ведёт себя предсказуемо. Такой приём называется **внедрение зависимости**, им пользуются для тестирования сетевого кода.
    """,
    example=ex(
        "Разобрать и собрать URL",
        """
        from urllib.parse import urlparse, parse_qsl, urlencode
        u = urlparse("https://shop.ru/api/items?color=red&size=M")
        print(u.netloc, u.path)
        for k, v in parse_qsl(u.query):
            print(f"{k} -> {v}")
        params = {"q": "чай", "limit": 5}
        print("https://shop.ru/api/search?" + urlencode(params))
        """,
        ["Функции для работы с адресами.",
         "Разбираем URL на части.",
         "Хост и путь.",
         "parse_qsl превращает строку параметров в пары.",
         "Печатаем каждую пару.",
         "Параметры нового запроса.",
         "urlencode кодирует их; кириллица превращается в %-коды."],
        """
        shop.ru /api/items
        color -> red
        size -> M
        https://shop.ru/api/search?q=%D1%87%D0%B0%D0%B9&limit=5
        """,
        "Не склеивайте параметры вручную — urlencode правильно закодирует любые символы."),
    plans={
        "l5_02_t2": """
            План:
            - `from urllib.parse import urlencode`.
            - url = base без конечного "/" + "/" + path без начального "/".
            - Если params не пуст — добавьте "?" + urlencode(params).
            """,
        "l5_02_t3": """
            План: `urlparse(input()).query` → `parse_qsl(...)` → цикл по парам k, v → печать `f"{k}={v}"`.
            """,
        "l5_02_t4": """
            Как искать ошибку: сверьте функцию с тремя требованиями по очереди — передаётся ли timeout=10, проверяется ли `response.status == 200` с ValueError, разбирается ли тело через json.loads.
            """,
        "l5_02_t5": """
            План: цикл attempts раз → try: `return opener(url, timeout=10)` → except (TimeoutError, ConnectionError): continue → после цикла `return None`.
            """,
    },
)

# ---------------------------------------------------------------- l5_03 REST API
LESSONS["l5_03"] = dict(
    theory="""
    ## Как сервер понимает запрос: метод + путь
    REST-сервер смотрит на две вещи: **что сделать** (метод) и **с чем** (путь).
    ```
    метод    путь          смысл                    ответ
    GET      /tasks        список задач             200 + список
    POST     /tasks        создать задачу (тело)    201 + новая задача
    GET      /tasks/5      одна задача              200 + задача  или 404
    PUT      /tasks/5      заменить задачу          200 или 404
    DELETE   /tasks/5      удалить                  204 без тела  или 404
    ```
    В пути — **существительные** (`/tasks`), а действие выражает метод. `/getTasks`, `/deleteTask?id=5` — нарушение REST.

    ## Разбор пути — по шагам
    ```
    path = "/tasks/42/"
    path.strip("/")             # 'tasks/42'
    .split("/")                 # ['tasks', '42']
    resource = parts[0]         # 'tasks'
    item_id = int(parts[1]) if len(parts) > 1 else None   # 42
    ```
    `strip("/")` убирает слэши по краям, чтобы `/tasks` и `/tasks/` разбирались одинаково.

    ## Маршрутизатор: дерево решений
    Код обработчика — это последовательность вопросов:
    ```
    1. Ресурс известен?               нет → 404
    2. Есть id в пути?
       нет: метод GET  → список
            метод POST → создать
       да:  id существует?  нет → 404
            GET    → вернуть
            DELETE → удалить, 204
    3. Остальное → 405 (метод не поддерживается)
    ```
    Каждый ответ — пара (код, данные): `return 404, None`.

    ## Хранилище в памяти
    Удобно хранить объекты в словаре **id → объект** и отдельно счётчик следующего id:
    ```
    self.items = {}
    self.next_id = 1
    # создание
    item = {"id": self.next_id, "title": title}
    self.items[self.next_id] = item
    self.next_id += 1
    ```
    Поиск по id — `self.items.get(id)`, удаление — `self.items.pop(id, None)`.

    ## Пагинация — расчёт по шагам
    Список из 7 элементов, по 3 на странице:
    ```
    страница   start = (page - 1) * per_page   срез
    1          0                               items[0:3]
    2          3                               items[3:6]
    3          6                               items[6:9] → один элемент
    4          9                               items[9:12] → пусто
    ```
    Число страниц — округление **вверх**: `math.ceil(7 / 3)` = 3. Для пустого списка `ceil(0 / 3)` = 0.

    ! Для page = 0 или отрицательной start станет отрицательным, и срез возьмёт элементы с конца. Такие страницы нужно явно считать пустыми.
    """,
    example=ex(
        "Мини-маршрутизатор REST",
        """
        books = {1: "Python", 2: "SQL"}

        def handle(method, path):
            parts = path.strip("/").split("/")
            if parts[0] != "books":
                return 404, None
            if len(parts) == 1:
                return (200, list(books.values())) if method == "GET" else (405, None)
            book_id = int(parts[1])
            if book_id not in books:
                return 404, None
            if method == "GET":
                return 200, books[book_id]
            if method == "DELETE":
                del books[book_id]
                return 204, None
            return 405, None

        for req in [("GET", "/books"), ("GET", "/books/2"), ("DELETE", "/books/1"), ("GET", "/books/1"), ("GET", "/cats")]:
            print(*req, "->", handle(*req))
        """,
        ["Хранилище: id → название.",
         "Обработчик получает метод и путь.",
         "Разбираем путь на части.",
         "Неизвестный ресурс…",
         "…404.",
         "Нет id в пути…",
         "…GET — весь список, другие методы — 405.",
         "id из пути — число.",
         "Такой книги нет…",
         "…404.",
         "GET одной книги…",
         "…200 и книга.",
         "DELETE…",
         "…удаляем…",
         "…204 без тела.",
         "Остальные методы не поддерживаем.",
         "Серия запросов для проверки.",
         "Печатаем запрос и ответ."],
        """
        GET /books -> (200, ['Python', 'SQL'])
        GET /books/2 -> (200, 'SQL')
        DELETE /books/1 -> (204, None)
        GET /books/1 -> (404, None)
        GET /cats -> (404, None)
        """,
        "Сервер — это функция «запрос → (код, данные)». Внутри только разбор пути и if по методу."),
    plans={
        "l5_03_t2": """
            План: `parts = path.strip("/").split("/")` → resource = parts[0] → id = int(parts[1]), если частей больше одной, иначе None → вернуть кортеж.
            """,
        "l5_03_t3": """
            План (дерево решений из теории):
            - `__init__`: словарь tasks и next_id = 1.
            - handle: разобрать путь; ресурс не "tasks" → (404, None).
            - Без id: GET → (200, список значений); POST → создать задачу с id, title из body и done False, увеличить next_id → (201, задача).
            - С id: нет такого → (404, None); GET → (200, задача); DELETE → удалить → (204, None).
            """,
        "l5_03_t4": """
            Как искать ошибку: в путях не должно быть глаголов. Действие выражает метод: list → GET /tasks, create → POST /tasks, delete → DELETE /tasks/ID.
            """,
        "l5_03_t5": """
            План:
            - total = len(items); start = (page - 1) * per_page.
            - Элементы страницы: срез `items[start:start + per_page]`, но для page < 1 — пустой список.
            - pages = `math.ceil(total / per_page)`.
            - Верните словарь с пятью ключами в указанном порядке.
            """,
    },
)

# ---------------------------------------------------------------- l5_04 SQLite
LESSONS["l5_04"] = dict(
    theory="""
    ## Порядок работы с базой — по шагам
    ```
    import sqlite3
    conn = sqlite3.connect(":memory:")       # 1. подключиться (":memory:" — база в памяти)
    conn.execute("CREATE TABLE …")           # 2. создать таблицу
    conn.execute("INSERT …", (…))            # 3. изменить данные
    conn.commit()                            # 4. сохранить изменения
    rows = conn.execute("SELECT …").fetchall()   # 5. прочитать
    ```

    ## Что возвращает SELECT
    `execute` возвращает **курсор**, из которого строки забирают:
    ```
    cur = conn.execute("SELECT name, age FROM users")
    cur.fetchall()    # [('Аня', 20), ('Боря', 17)]  — список кортежей
    cur.fetchone()    # ('Аня', 20) — одна строка или None, если строк нет
    ```
    Даже если вы выбираете одно поле, строка — кортеж: `('Аня',)`. Значение достают `row[0]`.
    ```
    row = conn.execute("SELECT COUNT(*) FROM users").fetchone()
    count = row[0]
    ```
    Безопасное чтение «одно значение или None»:
    ```
    row = conn.execute("SELECT phone FROM contacts WHERE name = ?", (name,)).fetchone()
    return row[0] if row else None
    ```

    ## Параметры ? — защита от SQL-инъекций
    ```
    # ОПАСНО: значение вклеено в текст запроса
    conn.execute(f"SELECT * FROM users WHERE name = '{name}'")
    # если name = "x' OR '1'='1", запрос вернёт ВСЕХ пользователей

    # ПРАВИЛЬНО: значение передаётся отдельно
    conn.execute("SELECT * FROM users WHERE name = ?", (name,))
    ```
    ! Параметры передаются **кортежем**. Для одного значения нужна запятая: `(name,)`. Без неё `(name)` — просто строка, и sqlite решит, что параметров столько, сколько букв.

    ## id новой строки
    ```
    cur = conn.execute("INSERT INTO contacts (name) VALUES (?)", ("Аня",))
    cur.lastrowid      # id, который база выдала новой строке
    ```

    ## Транзакция: всё или ничего
    Перевод денег — два UPDATE. Если после первого случится ошибка, деньги «исчезнут». Блок `with conn:` делает операции одной транзакцией:
    ```
    with conn:
        conn.execute("UPDATE accounts SET balance = balance - ? WHERE name = ?", (100, "Аня"))
        if что_то_не_так:
            raise ValueError("отмена")     # → все изменения блока откатятся
        conn.execute("UPDATE accounts SET balance = balance + ? WHERE name = ?", (100, "Боря"))
    # без ошибки → commit, с ошибкой → rollback и ошибка летит дальше
    ```
    > Проверки (есть ли счёт, хватает ли денег) удобно делать в начале блока, до любых изменений.
    """,
    example=ex(
        "Таблица контактов: вставка, поиск, параметры",
        """
        import sqlite3
        conn = sqlite3.connect(":memory:")
        conn.execute("CREATE TABLE contacts (id INTEGER PRIMARY KEY, name TEXT, phone TEXT)")
        cur = conn.execute("INSERT INTO contacts (name, phone) VALUES (?, ?)", ("Аня", "111"))
        print("id:", cur.lastrowid)
        conn.executemany("INSERT INTO contacts (name, phone) VALUES (?, ?)", [("Боря", "222"), ("Вика", None)])
        conn.commit()
        print(conn.execute("SELECT name, phone FROM contacts").fetchall())
        row = conn.execute("SELECT phone FROM contacts WHERE name = ?", ("Боря",)).fetchone()
        print(row, row[0])
        print(conn.execute("SELECT phone FROM contacts WHERE name = ?", ("Гена",)).fetchone())
        """,
        ["Модуль SQLite входит в Python.",
         "База в оперативной памяти — удобно для опытов.",
         "Таблица: id выдаётся автоматически.",
         "Вставка с параметрами ?; курсор запоминает результат.",
         "lastrowid — id новой строки.",
         "Сразу несколько строк; None станет NULL.",
         "Сохраняем изменения.",
         "Все строки — список кортежей.",
         "Одна строка по условию — кортеж из одного поля.",
         "Сам кортеж и значение внутри.",
         "Нет такой строки — fetchone вернул None."],
        """
        id: 1
        [('Аня', '111'), ('Боря', '222'), ('Вика', None)]
        ('222',) 222
        None
        """,
        "Всегда передавайте значения через ?, а результат SELECT разбирайте как кортежи."),
    plans={
        "l5_04_t2": """
            Как искать ошибку: значение name вклеено в текст запроса f-строкой. Замените его на `?`, а name передайте вторым аргументом execute кортежем `(name,)`.
            """,
        "l5_04_t3": """
            План:
            - init: `CREATE TABLE IF NOT EXISTS contacts (...)` — текст таблицы из условия.
            - add: `cur = conn.execute("INSERT ... VALUES (?, ?)", (name, phone))` → commit → `return cur.lastrowid`.
            - get_phone: SELECT phone … WHERE name = ? → fetchone → `row[0] if row else None`.
            """,
        "l5_04_t5": """
            План:
            - Всё внутри `with conn:`.
            - Сначала проверки: SELECT баланса src (fetchone), есть ли dst. Нет кого-то → ValueError.
            - Баланс меньше amount → ValueError.
            - Два UPDATE: `balance - ?` у src и `balance + ?` у dst.
            - Ошибка внутри with откатит всё сама.
            """,
    },
)

# ---------------------------------------------------------------- l5_05 SQL
LESSONS["l5_05"] = dict(
    theory="""
    ## В каком порядке база выполняет SELECT
    Пишем в одном порядке, а выполняется в другом — отсюда большинство непониманий:
    ```
    порядок записи         порядок выполнения
    SELECT  поля           1. FROM      откуда берём строки (и JOIN)
    FROM    таблица        2. WHERE     отбрасываем строки по условию
    WHERE   условие        3. GROUP BY  собираем строки в группы
    GROUP BY поле          4. HAVING    отбрасываем ГРУППЫ по условию
    HAVING  условие        5. SELECT    вычисляем выводимые поля
    ORDER BY поле          6. ORDER BY  сортируем
    LIMIT   n              7. LIMIT     обрезаем
    ```
    Отсюда правило: **WHERE** фильтрует строки до группировки (агрегатов там ещё нет), **HAVING** — группы после неё (там можно `COUNT(*)`, `SUM(...)`).

    ## GROUP BY — по шагам
    Таблица products:
    ```
    name     price   category
    чай      100     напитки
    кофе     300     напитки
    хлеб     50      еда
    ```
    `SELECT category, AVG(price) FROM products GROUP BY category HAVING COUNT(*) > 1`
    ```
    1. GROUP BY:  напитки → [чай 100, кофе 300],  еда → [хлеб 50]
    2. HAVING:    напитки: COUNT 2 > 1 — оставить;  еда: 1 > 1 — убрать
    3. SELECT:    ('напитки', 200.0)
    ```

    ## JOIN и LEFT JOIN
    ```
    users              orders
    id  name           id  user_id  total
    1   Аня            10  1        70
    2   Боря           11  1        50
    3   Вика
    ```
    `users u JOIN orders o ON o.user_id = u.id` — только пары, где нашлось совпадение:
    ```
    Аня 10 70
    Аня 11 50
    ```
    `LEFT JOIN` — все строки левой таблицы; где пары нет, поля правой таблицы = NULL:
    ```
    Аня  10    70
    Аня  11    50
    Боря NULL  NULL
    Вика NULL  NULL
    ```
    Поэтому «пользователи без заказов» — это `LEFT JOIN … WHERE o.id IS NULL`.

    ! С NULL сравнивают только `IS NULL` / `IS NOT NULL`. `= NULL` всегда даёт «не истина».

    ## UPDATE и DELETE без WHERE меняют ВСЁ
    ```
    UPDATE products SET price = price * 1.1                 -- все товары!
    UPDATE products SET price = price * 1.1 WHERE name = 'чай'   -- только чай
    ```
    Перед UPDATE/DELETE полезно выполнить SELECT с тем же WHERE и посмотреть, какие строки попадут.

    ## Как собирать сложный запрос
    Пишите по шагам и запускайте после каждого:
    1. `SELECT * FROM users u JOIN orders o ON o.user_id = u.id` — правильно ли соединились?
    2. Добавьте `GROUP BY u.id` и `SUM(o.total)`.
    3. Добавьте `HAVING`, затем `ORDER BY` и `LIMIT`.
    """,
    example=ex(
        "GROUP BY, HAVING и LEFT JOIN на маленьких таблицах",
        """
        import sqlite3
        db = sqlite3.connect(":memory:")
        db.executescript('''
        CREATE TABLE users (id INTEGER, name TEXT);
        CREATE TABLE orders (id INTEGER, user_id INTEGER, total INTEGER);
        INSERT INTO users VALUES (1, 'Аня'), (2, 'Боря'), (3, 'Вика');
        INSERT INTO orders VALUES (10, 1, 70), (11, 1, 50), (12, 2, 30);
        ''')
        q1 = "SELECT u.name, SUM(o.total) FROM users u JOIN orders o ON o.user_id = u.id GROUP BY u.id"
        print(db.execute(q1).fetchall())
        q2 = q1 + " HAVING SUM(o.total) > 100"
        print(db.execute(q2).fetchall())
        q3 = "SELECT u.name FROM users u LEFT JOIN orders o ON o.user_id = u.id WHERE o.id IS NULL"
        print(db.execute(q3).fetchall())
        """,
        ["Модуль SQLite.",
         "База в памяти.",
         "executescript выполняет несколько команд сразу.",
         "Таблица пользователей.",
         "Таблица заказов.",
         "Три пользователя.",
         "Три заказа: два у Ани, один у Бори.",
         "Конец скрипта.",
         "Сумма заказов по каждому пользователю (только у кого есть заказы).",
         "Аня 120, Боря 30.",
         "Тот же запрос + фильтр групп.",
         "Осталась только Аня.",
         "LEFT JOIN + IS NULL — пользователи без заказов.",
         "Это Вика."],
        """
        [('Аня', 120), ('Боря', 30)]
        [('Аня', 120)]
        [('Вика',)]
        """,
        "Наращивайте запрос по одному предложению и проверяйте результат на каждом шаге."),
    plans={
        "l5_05_t2": """
            План: SELECT category, AVG(price) → FROM products → GROUP BY category → HAVING COUNT(*) > 1 → ORDER BY category.
            """,
        "l5_05_t3": """
            Как искать ошибку: в UPDATE нет условия WHERE, поэтому меняются все строки. Добавьте условие по названию товара.
            """,
        "l5_05_t4": """
            План: users u LEFT JOIN orders o ON o.user_id = u.id → WHERE o.id IS NULL → SELECT u.name → ORDER BY u.name.
            """,
        "l5_05_t5": """
            План (наращивайте по шагам):
            - users u JOIN orders o ON o.user_id = u.id.
            - GROUP BY u.id; в SELECT: u.name и SUM(o.total) с псевдонимом (AS s).
            - HAVING s > 100 → ORDER BY s DESC → LIMIT 3.
            """,
    },
)

# ---------------------------------------------------------------- l5_06 Git
LESSONS["l5_06"] = dict(
    theory="""
    ## Три места, где живут изменения
    ```
    рабочая папка  ──git add──▶  индекс (staging)  ──git commit──▶  история (репозиторий)
    вы правите файлы             что войдёт в коммит                 сохранённые снимки
    ```
    - `git status` показывает, что изменено и что уже добавлено в индекс.
    - `git add файл` кладёт текущую версию файла в индекс.
    - `git commit -m "…"` сохраняет снимок всего индекса с сообщением.
    - `git push` отправляет новые коммиты на GitHub.

    ## Первая публикация — по шагам
    ```
    git init                          создать репозиторий в папке
    git add .                         добавить все файлы в индекс
    git commit -m "Первая версия"     первый снимок
    git remote add origin URL         запомнить адрес на GitHub под именем origin
    git push -u origin main           отправить ветку main и связать её с origin
    ```
    Порядок важен: отправлять (push) нечего, пока нет коммита, а коммитить нечего, пока ничего не добавлено.

    ## Коммит — это снимок
    Git хранит **полное состояние** проекта в каждом коммите, а «разница» (diff) вычисляется сравнением двух снимков:
    ```
    коммит 1: "a\\nb"
    коммит 2: "a\\nc"
    diff 1→2: -b  +c
    ```
    Строка, которой нет в новом снимке — с минусом; появившаяся — с плюсом.

    ## .gitignore — что не попадает в Git
    ```
    __pycache__/     папка (слэш в конце)
    .venv/           виртуальное окружение
    .env             файл с секретами
    *.log            все файлы с расширением .log
    ```
    Шаблоны со звёздочкой проверяет модуль `fnmatch`:
    ```
    from fnmatch import fnmatch
    fnmatch("app.log", "*.log")     # True
    fnmatch("app.py", "*.log")      # False
    ```
    ! Если секрет уже попал в коммит, добавление в .gitignore его не удалит из истории. Ключ нужно считать скомпрометированным и заменить.

    ## Хорошее сообщение коммита
    - Первая строка — коротко (до ~72 символов), **что** изменилось: «Добавить проверку пароля».
    - Плохо: `fix`, `update`, `правки` — через месяц непонятно, что было сделано.

    ## Ветки
    ```
    git switch -c feature     создать ветку и перейти в неё
    … коммиты …
    git switch main           вернуться
    git merge feature         влить изменения ветки в main
    ```
    """,
    example=ex(
        "Снимки и разница между ними",
        """
        history = []
        history.append(("a\\nb\\nc", "Первая версия"))
        history.append(("a\\nc\\nd", "Заменить b на d"))
        for n, (_, msg) in reversed(list(enumerate(history, 1))):
            print(f"{n}: {msg}")
        old = history[0][0].split("\\n")
        new = history[1][0].split("\\n")
        print([f"-{s}" for s in old if s not in new] + [f"+{s}" for s in new if s not in old])
        """,
        ["История — список коммитов (содержимое, сообщение).",
         "Коммит 1: три строки.",
         "Коммит 2: b удалена, d добавлена.",
         "Журнал от новых к старым: номер с 1, затем разворот.",
         "Печать как в git log --oneline.",
         "Строки старого снимка.",
         "Строки нового снимка.",
         "Сначала удалённые (−), затем добавленные (+)."],
        """
        2: Заменить b на d
        1: Первая версия
        ['-b', '+d']
        """,
        "Git хранит снимки целиком, а diff получается сравнением двух снимков."),
    plans={
        "l5_06_t2": """
            План:
            - Цикл по шаблонам.
            - Шаблон оканчивается на "/" (папка): путь начинается с этой папки → True.
            - Иначе: `fnmatch(path, p)` или `fnmatch(имя_файла, p)` (имя — последняя часть пути после "/") → True.
            - После цикла → False.
            """,
        "l5_06_t3": """
            План:
            - msg = msg.strip(); пусто → сразу ['пусто'].
            - problems = []; первая строка — `msg.split("\\n")[0]`; длиннее 72 → 'длинно'.
            - `msg.lower()` в наборе плохих слов → 'неинформативно'.
            - Верните problems.
            """,
        "l5_06_t4": """
            Как искать ошибку: в списке строк .gitignore не хватает файла с секретами. Добавьте '.env' после '.venv/'.
            """,
        "l5_06_t5": """
            План:
            - `self.commits = []` — список пар (содержимое, сообщение).
            - commit: append → вернуть len(списка).
            - log: строки `f"{i}: {m}"` с номерами от 1, в обратном порядке.
            - checkout(n): n вне 1..len → KeyError(n); иначе содержимое `commits[n - 1][0]`.
            - diff(a, b): строки обоих снимков; сначала `-строка` из a, которых нет в b, затем `+строка` из b, которых нет в a.
            """,
    },
)

# ---------------------------------------------------------------- l5_07 venv и pip
LESSONS["l5_07"] = dict(
    theory="""
    ## Зачем окружение — на примере
    Проект A работает с `requests 2.25`, проект B — с `requests 2.32`. Если ставить всё в один общий Python, один из проектов сломается. Виртуальное окружение — отдельная папка `.venv` со своим набором пакетов для каждого проекта.
    ```
    python -m venv .venv            создать окружение
    source .venv/bin/activate       включить (Linux/macOS)
    .venv\\Scripts\\activate          включить (Windows)
    pip install requests            пакет ставится только в .venv
    pip freeze > requirements.txt   записать точные версии
    pip install -r requirements.txt поставить всё по списку (на другом компьютере)
    ```

    ## Версии X.Y.Z (SemVer)
    ```
    2.31.0
    │ │  └─ PATCH — исправления, ничего не ломает
    │ └──── MINOR — новые возможности, старое работает
    └────── MAJOR — несовместимые изменения
    ```
    Ограничения в requirements: `==2.31.0` (ровно), `>=2.0` (не ниже), `>=2.0,<3.0` (вторая мажорная версия).

    ## Почему версии нельзя сравнивать как строки
    ```
    "1.10" > "1.9"     # False! строки сравниваются посимвольно: "1" < "9"
    ```
    Правильно — превратить в списки чисел и сравнить их:
    ```
    def parse(v):
        return [int(x) for x in v.split(".")]
    parse("1.10") > parse("1.9")     # [1, 10] > [1, 9] → True
    ```
    Списки сравниваются поэлементно слева направо — как раз как версии.

    Разное число частей (`1.2` и `1.2.0`) выравнивают нулями:
    ```
    a, b = [1, 2], [1, 2, 0]
    n = max(len(a), len(b))
    a += [0] * (n - len(a))      # [1, 2, 0]
    ```
    Короткий способ получить −1/0/1: `(a > b) - (a < b)` — True и False в арифметике становятся 1 и 0.

    ## Разбор строки с оператором
    ```
    cond = ">=1.2"
    for op in ("==", "!=", ">=", "<=", ">", "<"):
        if cond.startswith(op):
            version = cond[len(op):]
            break
    ```
    ! Порядок операторов важен: двухсимвольные (`>=`) проверяются раньше односимвольных (`>`), иначе `>=1.2` распознается как `>` и версия `=1.2`.

    ## Безопасность
    Злоумышленники публикуют пакеты с похожими именами (`reqeusts` вместо `requests`). Перед установкой проверяйте имя по документации проекта.
    """,
    example=ex(
        "Сравнение версий числами",
        """
        def parse(v):
            return [int(x) for x in v.split(".")]

        def compare(a, b):
            pa, pb = parse(a), parse(b)
            n = max(len(pa), len(pb))
            pa += [0] * (n - len(pa))
            pb += [0] * (n - len(pb))
            return (pa > pb) - (pa < pb)

        print("1.10" > "1.9", parse("1.10") > parse("1.9"))
        for a, b in [("1.2", "1.2.0"), ("2.0", "1.99"), ("1.4.1", "1.10")]:
            print(a, b, compare(a, b))
        """,
        ["Версия → список чисел.",
         "Каждая часть через int.",
         "Сравнение двух версий.",
         "Превращаем обе в списки.",
         "Длина самой длинной.",
         "Дополняем нулями первую…",
         "…и вторую.",
         "1, 0 или −1 из сравнений.",
         "Строки сравниваются неправильно, списки — правильно.",
         "Несколько пар для проверки.",
         "Равны, первая новее, первая старше."],
        """
        False True
        1.2 1.2.0 0
        2.0 1.99 1
        1.4.1 1.10 -1
        """,
        "Версии — это последовательности чисел, а не текст."),
    plans={
        "l5_07_t2": """
            План (как пример выше): обе версии → списки int → дополнить нулями до одной длины → `(pa > pb) - (pa < pb)`.
            """,
        "l5_07_t3": """
            План:
            - Для каждой строки `text.splitlines()`: отрезать комментарий (`split("#")[0]`) и strip; пустую пропустить.
            - Есть "==" → `name, ver = line.split("==", 1)`, в словарь имя.lower() → ver.
            - Иначе отрежьте всё начиная с любого оператора — останется имя → значение None.
            """,
        "l5_07_t4": """
            Как искать ошибку: функция возвращает True, не проверив перестановку букв. Для каждого известного имени той же длины переставьте соседние буквы `k[:i] + k[i+1] + k[i] + k[i+2:]` и сравните с name; True только при совпадении, иначе после всех проверок — False.
            """,
        "l5_07_t5": """
            План:
            - Вспомогательные функции: версия → список int; сравнение → −1/0/1 (с дополнением нулями).
            - Словарь оператор → проверка результата сравнения: '==' → c == 0, '>=' → c >= 0 и т. д.
            - Для каждого условия из `spec.split(",")`: strip, найдите оператор (двухсимвольные первыми!), отделите версию, сравните.
            - Хоть одно условие не выполнено → False; все выполнены → True.
            """,
    },
)

# ---------------------------------------------------------------- l5_08 Внешние API
LESSONS["l5_08"] = dict(
    theory="""
    ## Ответу API нельзя доверять полностью
    Сервер может прислать неполный ответ: поля нет, вместо объекта пришёл null, список пуст. Код, который пишет `resp["current"]["temperature"]`, упадёт с KeyError на первом же таком ответе.

    ## Безопасная цепочка get — по шагам
    ```
    resp = {"current": {"temperature": 21}}
    resp.get("current", {})                    # {'temperature': 21}
    resp.get("current", {}).get("temperature") # 21

    resp = {}
    resp.get("current", {})                    # {} — запасной пустой словарь
    resp.get("current", {}).get("temperature") # None — без ошибки
    ```
    Запасное значение `{}` на промежуточном уровне позволяет вызвать следующий `.get`.

    ## Секреты — не в коде
    Ключ API в исходнике попадёт в Git и на GitHub. Его хранят в переменной окружения:
    ```
    import os
    token = os.environ.get("SERVICE_TOKEN")      # None, если не задана
    if not token:
        raise RuntimeError("Задайте переменную окружения SERVICE_TOKEN")
    headers = {"Authorization": f"Bearer {token}"}
    ```
    `os.environ["X"]` падает с KeyError, а `os.environ.get("X")` возвращает None — так можно выдать понятное сообщение.

    ## Лимиты и экспоненциальная задержка
    При ответе 429 (слишком часто) или временной ошибке повторяют запрос, каждый раз ожидая **вдвое дольше**, но не больше потолка:
    ```
    попытка i   base · 2**i   с потолком cap=30
    0           1             1
    1           2             2
    2           4             4
    …
    5           32            30
    ```
    ```
    delays = [min(cap, base * 2 ** i) for i in range(attempts)]
    ```

    ## Кэш с временем жизни (TTL)
    Чтобы не дёргать API на каждый вызов, ответ сохраняют вместе со временем получения:
    ```
    cache[url] = (ответ, время)
    свежий?   now - время < ttl
    ```
    Логика клиента:
    ```
    1. Есть свежий ответ в кэше → вернуть его, не ходить в сеть.
    2. Иначе запросить; успех → сохранить (ответ, now) и вернуть.
    3. Сеть упала → есть хоть какой-то (устаревший) ответ? вернуть его;
       нет → пробросить ошибку дальше (raise без аргументов).
    ```
    Голый `raise` внутри except повторно выбрасывает ту же пойманную ошибку.

    ## Пересчёт по курсу
    ```
    resp = {"base": "USD", "rates": {"EUR": 0.9}}
    rate = resp.get("rates", {}).get("EUR")
    if rate is None:
        raise ValueError("Нет курса")
    round(100 * rate, 2)    # 90.0
    ```
    `is None`, а не `if not rate`: курс 0 — странный, но это значение, а не его отсутствие.
    """,
    example=ex(
        "Клиент с кэшем: свежий, устаревший, оффлайн",
        """
        calls = []
        def fetch(url):
            calls.append(url)
            if len(calls) > 1:
                raise ConnectionError("нет сети")
            return "данные"

        cache = {}
        def get(url, now, ttl=60):
            cached = cache.get(url)
            if cached and now - cached[1] < ttl:
                return cached[0] + " (кэш)"
            try:
                value = fetch(url)
            except ConnectionError:
                if cached:
                    return cached[0] + " (устаревшие)"
                raise
            cache[url] = (value, now)
            return value

        print(get("/w", 0), get("/w", 30), get("/w", 100))
        print("запросов в сеть:", len(calls))
        """,
        ["Журнал обращений к сети.",
         "Поддельная функция запроса.",
         "Запоминаем вызов.",
         "Со второго раза сеть «пропадает»…",
         "…ConnectionError.",
         "Первый раз — успешный ответ.",
         "Кэш: url → (ответ, время).",
         "Клиент.",
         "Что лежит в кэше.",
         "Есть и моложе ttl…",
         "…отдаём без запроса.",
         "Иначе идём в сеть.",
         "Запрос.",
         "Сеть упала…",
         "…но старый ответ есть…",
         "…отдаём его с пометкой.",
         "Ничего нет — пробрасываем ошибку.",
         "Успех: сохраняем ответ и время.",
         "Возвращаем свежие данные.",
         "t=0 — сеть; t=30 — кэш; t=100 — кэш устарел, сеть упала, отдаём старое.",
         "В сеть ходили дважды."],
        """
        данные данные (кэш) данные (устаревшие)
        запросов в сеть: 2
        """,
        "Кэш экономит запросы, а устаревший ответ лучше, чем падение программы без сети."),
    plans={
        "l5_08_t2": """
            План: списковое включение по i от 0 до attempts − 1: `min(cap, base * 2 ** i)`.
            """,
        "l5_08_t3": """
            Как искать ошибку: ключ записан прямо в коде. Импортируйте os, читайте `os.environ.get("SERVICE_TOKEN")`; если пусто — RuntimeError с понятным сообщением; верните словарь заголовка с f-строкой "Bearer …".
            """,
        "l5_08_t4": """
            План (логика из теории):
            - `__init__`: fetch, ttl, `self.cache = {}`.
            - get: cached = cache.get(url); свежий (`now - время < ttl`) → вернуть ответ.
            - try: value = fetch(url); except ConnectionError: есть cached → вернуть его ответ, иначе `raise`.
            - Сохранить `(value, now)` и вернуть value.
            """,
        "l5_08_t5": """
            План: rate = цепочка get по "rates" и to → None → ValueError → иначе `round(amount * rate, 2)`.
            """,
    },
)

# ---------------------------------------------------------------- l5_09 Тестирование
LESSONS["l5_09"] = dict(
    theory="""
    ## Что делает assert — по шагам
    ```
    assert absolute(-5) == 5
    ```
    1. Вычисляется выражение справа от assert: `absolute(-5) == 5` → True или False.
    2. True — ничего не происходит, программа идёт дальше.
    3. False — **AssertionError**, программа останавливается на этой строке.

    Можно добавить пояснение: `assert x > 0, "x должен быть положительным"`.

    ## Какие случаи проверять
    Хороший набор тестов покрывает разные **классы** входных данных, а не десять похожих:
    ```
    функция absolute(x)        функция median(nums)
    положительное: 5           нечётная длина: [3, 1, 2]
    отрицательное: -5          чётная длина: [1, 2, 3, 4]
    граница: 0                 один элемент: [7]
    дробное: -2.5              неотсортированный: [5, 1, 3]
    ```
    > Особенно внимательно — к границам: 0, пустой список, один элемент, чётная/нечётная длина. Ошибки живут именно там.

    ## unittest — по шагам
    ```
    import unittest

    def add(a, b):
        return a + b

    class TestAdd(unittest.TestCase):     # класс-набор тестов
        def test_positive(self):          # каждый тест — метод, имя начинается с test
            self.assertEqual(add(2, 3), 5)
        def test_negative(self):
            self.assertEqual(add(-1, -1), -2)
    ```
    Главные проверки:
    ```
    assertEqual(a, b)     a == b
    assertTrue(x)         x истинно
    assertFalse(x)        x ложно
    assertRaises(Err)     код внутри with должен выбросить Err
    ```
    ```
    with self.assertRaises(ValueError):
        withdraw(100, 500)
    ```

    ## Как найти баг тестами
    1. Выпишите классы входных данных (таблица выше).
    2. Для каждого посчитайте ответ **вручную**.
    3. Сравните с ответом функции. Первое расхождение — найденный баг.

    Например, `median([1, 2, 3, 4])` должна дать (2 + 3) / 2 = 2.5. Если функция берёт только `nums[n // 2]`, она вернёт 3 — ошибка для чётной длины.

    ## Тест подсказывает, где ошибка
    `count_vowels("ОКНО")` вернула 0 вместо 2 → гласные ищутся только среди строчных букв → нужно привести строку к нижнему регистру **до** проверки.
    """,
    example=ex(
        "Тесты находят ошибку на границе",
        """
        def median(nums):
            nums = sorted(nums)
            return nums[len(nums) // 2]

        cases = [([3, 1, 2], 2), ([7], 7), ([1, 2, 3, 4], 2.5)]
        for data, expected in cases:
            got = median(data)
            status = "ok" if got == expected else "ОШИБКА"
            print(data, "ждём", expected, "получили", got, status)
        """,
        ["Функция с ошибкой.",
         "Сортирует копию.",
         "Берёт средний элемент — верно только для нечётной длины.",
         "Набор случаев: (входные данные, правильный ответ, посчитанный вручную).",
         "Перебираем случаи.",
         "Ответ функции.",
         "Сравниваем с ожидаемым.",
         "Печатаем результат проверки."],
        """
        [3, 1, 2] ждём 2 получили 2 ok
        [7] ждём 7 получили 7 ok
        [1, 2, 3, 4] ждём 2.5 получили 3 ОШИБКА
        """,
        "Таблица «вход → ожидаемый ответ» — простейший тест, и он сразу показывает проблемный случай."),
    plans={
        "l5_09_t2": """
            План:
            - is_palindrome: уберите пробелы (`replace(" ", "")`), приведите к нижнему регистру, сравните с разворотом.
            - Класс TestPalindrome(unittest.TestCase) с тремя методами test_…: простое слово (assertTrue), фраза с пробелами и заглавными (assertTrue), не палиндром (assertFalse).
            """,
        "l5_09_t3": """
            Как искать ошибку: в списке гласных только строчные буквы, а в слове есть заглавные. Приведите строку к нижнему регистру перед подсчётом.
            """,
        "l5_09_t4": """
            План:
            - Проверьте median на классах данных из теории: нечётная длина, один элемент, чётная длина.
            - find_bug возвращает список, где ответ неверный (подсказка: чётная длина).
            - median_fixed: для нечётной длины — средний элемент, для чётной — среднее двух средних `(nums[n//2 - 1] + nums[n//2]) / 2`.
            """,
    },
)

# ---------------------------------------------------------------- l5_10 Отладка
LESSONS["l5_10"] = dict(
    theory="""
    ## Алгоритм, который работает всегда
    1. **Воспроизведите** ошибку на самом маленьком входе. `[1, 2, 3]` лучше, чем тысяча строк.
    2. **Посчитайте вручную**, каким должен быть ответ.
    3. **Посмотрите, что происходит на самом деле**: напечатайте переменные внутри цикла.
    4. Найдите **первое место**, где реальное значение разошлось с ожидаемым. Ошибка — там или чуть выше.
    5. Исправьте **одну** вещь и проверьте снова.

    ## Отладочная печать — пример
    ```
    def count_positive(nums):
        count = 0
        for n in nums:
            if n > 0:
                count += 1
            return count        # ← отступ!
    ```
    Добавляем печать:
    ```
    for n in nums:
        print("n =", n, "count =", count)
    ```
    Для `[1, 2, 3]` видна только одна строка `n = 1 count = 0` — значит, функция выходит на первом шаге. Причина: `return` стоит внутри цикла.

    ## Типичные логические ошибки и как их узнать
    ```
    симптом                                  вероятная причина
    не хватает последнего элемента           range(1, n) вместо range(1, n + 1)
    работает только первый шаг цикла         return/break с лишним отступом
    часть элементов пропускается             удаление из списка во время for
    результат None                           забыт return
    сумма склеивается в строку               не преобразовали input/CSV в число
    условие никогда не срабатывает           = вместо ==, лишнее not, and вместо or
    значения «накапливаются» между вызовами  изменяемое значение по умолчанию (=[])
    ```

    ## Несколько ошибок сразу
    Когда ошибок несколько, проверяйте **каждое требование отдельно**, на своём маленьком входе:
    ```
    требование                 вход        ожидаем
    пустой текст               ""          {"words": 0, …}
    количество слов            "a bb"      2
    самое длинное (первое)     "ab cd e"   "ab"
    средняя длина              "a bbb"     2.0
    ```
    Исправив одну ошибку, снова прогоните **все** проверки: исправление могло сломать что-то другое.

    ## Метод «резиновой уточки»
    Объясните код вслух строка за строкой — воображаемому слушателю. Фраза «а здесь мы… стоп, а почему?» обычно и указывает на ошибку.

    ## logging вместо print
    ```
    import logging
    logging.basicConfig(level=logging.DEBUG)
    logging.debug("count = %s", count)
    ```
    Отладочные сообщения можно отключить одной настройкой (`level=logging.WARNING`), не удаляя их из кода.
    """,
    example=ex(
        "Печать внутри цикла показывает ошибку",
        """
        def count_positive(nums):
            count = 0
            for n in nums:
                print("  шаг: n =", n, "count =", count)
                if n > 0:
                    count += 1
                return count

        print("ответ:", count_positive([1, 2, 3]))
        """,
        ["Функция с ошибкой.",
         "Счётчик.",
         "Цикл по числам.",
         "Отладочная печать: что видит программа на каждом шаге.",
         "Положительное…",
         "…считаем.",
         "return с отступом внутри цикла — функция выйдет на первом шаге.",
         "Ждём 3, а печать покажет только один шаг."],
        """
          шаг: n = 1 count = 0
        ответ: 1
        """,
        "Один шаг вместо трёх сразу указывает на return внутри цикла: нужно сдвинуть его влево, на уровень for."),
    plans={
        "l5_10_t1": """
            Как искать ошибку: проверьте n = 3 вручную — должно быть [1, 4, 9]. Сравните, до какого числа доходит range: правая граница не включается.
            """,
        "l5_10_t2": """
            Как искать ошибку: добавьте print внутрь цикла — увидите только один шаг. Посмотрите на отступ return: он должен стоять на уровне for, а не внутри цикла.
            """,
        "l5_10_t3": """
            Как искать ошибку: удаление из списка во время перебора сдвигает элементы, и следующий пропускается. Вместо удаления верните новый список из слов длиной не меньше 3.
            """,
        "l5_10_t4": """
            План (по таблице из теории):
            - Слова: `split()` без аргумента — иначе лишние пробелы и пустой текст дают пустые «слова».
            - Пустой текст: верните словарь с нулями ДО обращения к words[0] и деления.
            - Самое длинное: при равной длине остаётся первое — нужно строгое `>`.
            - Средняя длина: сумма длин слов / количество слов, round до 2.
            - После каждого исправления прогоняйте все проверки заново.
            """,
    },
)
