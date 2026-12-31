"""Уровень 5: JSON, HTTP, REST, базы данных."""
from course_lib import *
from level5_bank import QUIZ as Q, SOURCES as S, TASKS as T

LESSONS = []
L = LESSONS.append

L(lesson(
    "l5_01", "JSON: данные в виде текста", 20,
    summary="Язык, на котором программы обмениваются данными.",
    theory=r"""
    ## Как передать словарь
    Приложение погоды спрашивает сервер: «Что в Омске?» Сервер написан на другом языке, и передать ему словарь Python нельзя. По сети ходит только текст. Поэтому все договорились записывать данные одинаково. Этот формат называется **JSON** (читается «джейсон»).
    ```
    {"city": "Омск", "temp": -5, "snow": true}
    ```
    Очень похоже на словарь, правда? Но для Python это пока просто строка.

    ## Текст в данные
    ```
    import json

    text = '{"city": "Омск", "temp": -5}'
    data = json.loads(text)
    print(data["city"], data["temp"] + 1)
    ```
    `loads` это «load string», загрузить из строки. Получился обычный словарь, и число в нём настоящее. Ответ `Омск -4`.

    ## Данные в текст
    ```
    import json

    data = {"name": "Аня", "marks": [5, 4], "admin": False}
    print(json.dumps(data, ensure_ascii=False))
    ```
    `dumps`, «dump string», выгружает в строку: `{"name": "Аня", "marks": [5, 4], "admin": false}`. Без `ensure_ascii=False` вместо русских букв появятся коды вроде `\u0410`. Это не ошибка, просто неудобно читать.

    ## Чем JSON отличается от Python
    - Кавычки только двойные.
    - `true`, `false`, `null` вместо `True`, `False`, `None`.
    - Запятая после последнего элемента запрещена.
    - Ключи всегда строки.
    `loads` и `dumps` сами переводят одно в другое.

    ## Плохой JSON
    Если в тексте ошибка, будет `json.JSONDecodeError`. Это разновидность `ValueError`, её можно поймать обычным `except ValueError`.

    ## Запомните
    - `json.loads(текст)` даёт данные.
    - `json.dumps(данные)` даёт текст.
    - Буква `s` на конце значит string, «строка».
    """,
    examples=[
        ex("Ответ сервера", 'import json\n\nanswer = \'{"user": "Аня", "friends": ["Ян", "Ли"], "photo": null}\'\ndata = json.loads(answer)\nprint(data["user"], len(data["friends"]))\nprint(data["photo"])', ["Подключаем модуль.", "Такой текст пришёл. Снаружи одинарные кавычки, внутри двойные.", "Превращаем в словарь.", "Работаем как обычно.", "null стал None."], "Аня 2\nNone", "После loads забудьте про JSON: перед вами обычные словари и списки."),
        ex("Красивый вид", 'import json\n\nsettings = {"звук": True, "уровень": 3}\nprint(json.dumps(settings, ensure_ascii=False, indent=2))', ["Модуль.", "Настройки.", "indent=2 раскладывает по строкам с отступом."], '{\n  "звук": true,\n  "уровень": 3\n}', "Такой вид удобен для файлов, которые читает человек."),
    ],
    note=note("JSON", "JSON — текстовый формат для обмена данными.",
              ["json.loads(s) — строка в данные.", "json.dumps(d, ensure_ascii=False) — данные в строку.", "true, false, null вместо True, False, None.", "Кавычки только двойные."],
              "import json\ndata = json.loads(text)", 'import json\nd = json.loads(\'{"a": [1, 2]}\')\nprint(d["a"][1], json.dumps({"ok": True}))', '2 {"ok": true}', ["Плохой текст — JSONDecodeError."]),
    tasks=[
        changed(T["l5_01_t6"], difficulty="easy"), T["l5_01_t1"], T["l5_01_t2"], T["l5_01_t3"],
        practical("l5_01_t7", "Проверка сообщения", "Прочитайте строку. Если это не JSON, выведите `Не JSON`. Если в данных нет ключа `text` или это не словарь, выведите `Нет текста`. Иначе выведите значение `text`.",
                  'import json\n\ntry:\n    data = json.loads(input())\nexcept ValueError:\n    print("Не JSON")\nelse:\n    if isinstance(data, dict) and "text" in data:\n        print(data["text"])\n    else:\n        print("Нет текста")',
                  [('{"text": "Привет"}', "Привет"), ("привет", "Не JSON"), ('[1, 2]', "Нет текста"), ('{"a": 1}', "Нет текста", True)], ["Ошибку JSON ловит except ValueError.", "JSON может оказаться и списком, проверьте isinstance(data, dict)."]),
    ],
    quiz=[Q["l5_01"][0], Q["l5_01"][1], Q["l5_01"][2], Q["l5_01"][3]],
    sources=S["l5_01"],
))

L(lesson(
    "l5_01b", "JSON в файле и вложенные данные", 25,
    summary="Сохранить данные программы и добраться до нужного поля.",
    theory=r"""
    ## Матрёшка из данных
    Ответы серверов обычно вложенные: словарь, внутри список, в нём снова словари.
    ```
    import json

    text = '{"city": "Омск", "days": [{"temp": -5}, {"temp": -2}]}'
    data = json.loads(text)
    print(data["days"][1]["temp"])
    ```
    Читаем по одному шагу:
    - `data["days"]` список;
    - `[1]` второй день, словарь;
    - `["temp"]` температура, `-2`.
    Не понимаете, что внутри? Выведите `json.dumps(data, indent=2)` и посмотрите на отступы.

    ## Прямо в файл
    У модуля есть ещё две функции, без `s` на конце. Они работают с файлом:
    ```
    import json

    notes = [{"id": 1, "text": "хлеб"}]
    with open("notes.json", "w", encoding="utf-8") as f:
        json.dump(notes, f, ensure_ascii=False)

    with open("notes.json", encoding="utf-8") as f:
        print(json.load(f))
    ```
    `dump` записывает, `load` читает. Списки и словари вернутся такими же.

    ## Почему не обычный текст
    С текстом вы сами решаете, где какая строка, и сами превращаете числа. JSON хранит структуру целиком: списки, вложенность, числа. Для настроек и данных программы он удобнее всего.

    ## Первый запуск
    Файла ещё нет, а бывает, что он повреждён. Обе ошибки ловят вместе:
    ```
    import json

    def load_notes():
        try:
            with open("my.json", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    print(load_notes())
    ```

    ## Частая ошибка
    ! Перепутать пары. `load` и `dump` с файлом, `loads` и `dumps` со строкой.

    ## Запомните
    - `json.dump(данные, f)` в файл, `json.load(f)` из файла.
    - Вложенные данные разбирайте слева направо.
    """,
    examples=[
        ex("Самый тёплый день", 'import json\n\ntext = \'{"days": [{"date": "пн", "temp": 3}, {"date": "вт", "temp": 8}]}\'\ndays = json.loads(text)["days"]\nbest = max(days, key=lambda d: d["temp"])\nprint(best["date"], best["temp"])', ["Модуль.", "Ответ сервера.", "Сразу берём список дней.", "День с самой высокой температурой.", "Его дата и температура."], "вт 8", "После разбора JSON работают все знакомые приёмы: max, sorted, включения."),
        ex("Сохраняем игру", 'import json\n\ngame = {"level": 3, "items": ["меч"], "hp": 80}\nwith open("save.json", "w", encoding="utf-8") as f:\n    json.dump(game, f, ensure_ascii=False)\n\nwith open("save.json", encoding="utf-8") as f:\n    loaded = json.load(f)\nloaded["items"].append("щит")\nprint(loaded["level"], loaded["items"])\nprint(loaded == game)', ["Модуль.", "Состояние игры.", "Файл для записи.", "Записали всё сразу.", "Файл для чтения.", "Прочитали.", "Список снова список.", "Число снова число.", "Мы изменили копию из файла, поэтому не равны."], "3 ['меч', 'щит']\nFalse", "Одна строка сохраняет и одна загружает, сколько бы полей ни было."),
    ],
    note=note("JSON и файлы", "json.dump пишет данные в файл, json.load читает их обратно.",
              ["json.dump(data, f, ensure_ascii=False)", "json.load(f)", "Нет файла — FileNotFoundError, испорчен — JSONDecodeError.", 'data["days"][0]["temp"] — шаг за шагом.'],
              'with open("a.json", "w", encoding="utf-8") as f:\n    json.dump(data, f, ensure_ascii=False)', 'import json\nwith open("a.json", "w", encoding="utf-8") as f:\n    json.dump([1, None], f)\nwith open("a.json", encoding="utf-8") as f:\n    print(json.load(f))', "[1, None]", ["С буквой s — строка, без s — файл."]),
    tasks=[
        fill("l5_01b_t1", "easy", "Сохранить и загрузить", "Допишите функции для работы с файлом.", 'import json\nwith open("s.json", "w", encoding="utf-8") as f:\n    json.___({"score": 10}, f)\nwith open("s.json", encoding="utf-8") as f:\n    data = json.___(f)\nprint(data["score"] + 1)', 'import json\nwith open("s.json", "w", encoding="utf-8") as f:\n    json.dump({"score": 10}, f)\nwith open("s.json", encoding="utf-8") as f:\n    data = json.load(f)\nprint(data["score"] + 1)', [("", "11")], ["Для файлов используются функции без s на конце."]),
        predict("l5_01b_t2", "easy", "Шаг за шагом", 'import json\nd = json.loads(\'{"a": [{"b": 1}, {"b": 7}]}\')\nprint(len(d["a"]))\nprint(d["a"][1]["b"])', "2\n7", ["d[\"a\"] это список из двух словарей."], "Второй словарь списка, ключ b."),
        write("l5_01b_t3", "easy", "Имена друзей", "Прочитайте JSON вида `{\"friends\": [{\"name\": \"Аня\"}, {\"name\": \"Ян\"}]}` и выведите имена, каждое с новой строки.", 'import json\ndata = json.loads(input())\nfor friend in data["friends"]:\n    print(friend["name"])', [('{"friends": [{"name": "Аня"}, {"name": "Ян"}]}', "Аня\nЯн"), ('{"friends": [{"name": "Ли"}]}', "Ли", True)], ["Цикл по data[\"friends\"], в каждом элементе ключ name."]),
        T["l5_01_t4"],
        changed(T["l5_01_t5"], solution='import json\n\nFILE = "notes.json"\n\ndef load():\n    try:\n        with open(FILE, encoding="utf-8") as f:\n            return json.load(f)\n    except (FileNotFoundError, json.JSONDecodeError):\n        return []\n\ndef save(notes):\n    with open(FILE, "w", encoding="utf-8") as f:\n        json.dump(notes, f, ensure_ascii=False)\n\ndef add(text):\n    notes = load()\n    new_id = 1\n    for n in notes:\n        if n["id"] >= new_id:\n            new_id = n["id"] + 1\n    notes.append({"id": new_id, "text": text})\n    save(notes)\n    return new_id'),
    ],
    quiz=[q("Чем json.load отличается от json.loads?", ["Ничем", "load читает из файла, loads из строки", "load быстрее"], 1, "Буква s значит string."),
          q("Какую ошибку даст повреждённый файл?", ["FileNotFoundError", "JSONDecodeError", "KeyError"], 1, "Файл есть, но текст в нём не JSON."),
          qt("Что выведет код?", "3", "Берём x у первого элемента.", code='import json\nd = json.loads(\'[{"x": 3}, {"x": 4}]\')\nprint(d[0]["x"])'),
          q("Зачем нужен indent=2 в dumps?", ["Для скорости", "Чтобы человеку было удобно читать", "Чтобы сохранить русские буквы"], 1, "Данные при этом не меняются.")],
    sources=S["l5_01"],
))

L(lesson(
    "l5_02", "Как программы общаются с сервером", 20,
    summary="Запрос, ответ и коды вроде 404.",
    theory=r"""
    ## Кафе
    Вы пришли в кафе и позвали официанта. Говорите, что хотите, он уходит на кухню и возвращается с тарелкой или со словами «такого нет». В интернете так же. Ваша программа это **клиент**, она отправляет **запрос**. Сервер готовит **ответ**. Правила разговора называются **HTTP**.

    Когда вы открываете сайт, браузер делает ровно это.

    ## Что в запросе
    - **Адрес** (URL): `https://api.site.ru/weather`. Куда обращаемся.
    - **Метод**: что хотим сделать. `GET` получить, `POST` создать, `DELETE` удалить.
    - **Заголовки**: дополнительные сведения, например пропуск для входа.
    - **Тело**: данные, которые отправляем. У `GET` его обычно нет.

    ## Что в ответе
    - **Код статуса**: трёхзначное число, получилось или нет.
    - **Тело**: сами данные. Страница или JSON.

    ## Коды по первой цифре
    - **2xx**: всё хорошо. `200` готово, `201` создано.
    - **3xx**: ищите по другому адресу.
    - **4xx**: ошибся клиент. `404` такого нет, `401` нужно войти, `429` слишком много запросов.
    - **5xx**: сломался сервер. `500`.
    Запомнить просто: четвёрка значит «вы», пятёрка значит «мы».

    ## В программе
    Код это число, поэтому проверяют диапазон:
    ```
    code = 404
    if 200 <= code < 300:
        print("успех")
    elif 400 <= code < 500:
        print("ошибка в запросе")
    ```

    ## Сначала код, потом данные
    ! При ошибке сервер тоже присылает тело: страницу с извинениями. Если не проверить код и сразу разбирать JSON, программа упадёт в неожиданном месте.

    ## Запомните
    - Клиент спрашивает, сервер отвечает.
    - `GET` получает, `POST` создаёт.
    - 2xx хорошо, 4xx ваша ошибка, 5xx ошибка сервера.
    """,
    examples=[
        ex("Игрушечный сервер", 'pages = {"/": "Главная", "/about": "О нас"}\n\ndef server(path):\n    if path in pages:\n        return 200, pages[path]\n    return 404, "Не найдено"\n\nfor path in ["/", "/cats"]:\n    code, body = server(path)\n    print(path, code, body)', ["Страницы сайта.", "Сервер получает путь.", "Есть такая страница?", "Код и содержимое.", "Иначе 404.", "Два запроса.", "Распаковали ответ.", "Показали."], "/ 200 Главная\n/cats 404 Не найдено", "Настоящий сервер делает то же самое, только запросы приходят по сети."),
        ex("Проверка кода", 'import json\n\nstatus = 200\nbody = \'{"temp": 7}\'\nif status == 200:\n    print("Температура:", json.loads(body)["temp"])\nelse:\n    print("Сервер ответил кодом", status)', ["Для разбора ответа.", "Пусть сервер ответил так.", "И прислал такое тело.", "Сначала код.", "Потом данные.", "Если что-то не так.", "Показываем код."], "Температура: 7", "Разбор JSON стоит внутри if: до проверки кода его трогать рано."),
    ],
    note=note("HTTP", "HTTP — правила, по которым клиент отправляет запрос, а сервер отвечает.",
              ["Запрос: метод, адрес, заголовки, тело.", "GET — получить, POST — создать, DELETE — удалить.", "Ответ: код и тело.", "2xx успех, 4xx ошибка клиента, 5xx ошибка сервера."],
              "if 200 <= code < 300:\n    print(\"успех\")", 'code = 503\nprint("сервер" if code >= 500 else "другое")', "сервер", ["Сначала проверьте код, потом разбирайте тело."]),
    tasks=[
        T["l5_02_t1"],
        predict("l5_02_t7", "easy", "Кто виноват", 'for code in [201, 404, 500]:\n    first = code // 100\n    if first == 4:\n        print("клиент")\n    elif first == 5:\n        print("сервер")\n    else:\n        print("ок")', "ок\nклиент\nсервер", ["Первая цифра: code // 100."], "201 успех, 404 ошибка клиента, 500 ошибка сервера."),
        fill("l5_02_t8", "easy", "Ответ сервера", "Верните код для найденной страницы и для той, которой нет.", 'pages = {"/": "Дом"}\n\ndef server(path):\n    if path in pages:\n        return ___, pages[path]\n    return ___, "нет"\n\nprint(server("/"))\nprint(server("/x"))', 'pages = {"/": "Дом"}\n\ndef server(path):\n    if path in pages:\n        return 200, pages[path]\n    return 404, "нет"\n\nprint(server("/"))\nprint(server("/x"))', [("", "(200, 'Дом')\n(404, 'нет')")], ["Успех и «не найдено»."]),
        write("l5_02_t9", "medium", "Разбор ответа", "Напишите функцию `get_name(status, body)`. Если status равен 200, верните поле `name` из JSON в body. Если 404, верните None. При любом другом коде поднимите `ValueError` с текстом `Код 500` (подставьте свой код).", 'import json\n\ndef get_name(status, body):\n    if status == 200:\n        return json.loads(body)["name"]\n    if status == 404:\n        return None\n    raise ValueError(f"Код {status}")', ["assert get_name(200, '{\"name\": \"Аня\"}') == 'Аня'\nassert get_name(404, 'страница не найдена') is None", "try:\n    get_name(500, '')\n    assert False\nexcept ValueError as e:\n    assert str(e) == 'Код 500', e"], ["Не разбирайте body, пока не проверили код."]),
        practical("l5_02_t10", "Сервер гостевой книги", "Напишите класс `Server` с методом `request(method, path, body=None)`, который возвращает кортеж (код, данные). `GET /messages` возвращает 200 и список сообщений. `POST /messages` добавляет body в список и возвращает 201 и это сообщение, а если body пустой или None, возвращает 400 и None. Другой путь: 404 и None. Другой метод: 405 и None.",
                  'class Server:\n    def __init__(self):\n        self.messages = []\n    def request(self, method, path, body=None):\n        if path != "/messages":\n            return 404, None\n        if method == "GET":\n            return 200, self.messages\n        if method == "POST":\n            if not body:\n                return 400, None\n            self.messages.append(body)\n            return 201, body\n        return 405, None', ["s = Server()\nassert s.request('GET', '/messages') == (200, [])\nassert s.request('POST', '/messages', 'Привет') == (201, 'Привет')\nassert s.request('GET', '/messages') == (200, ['Привет'])", "s = Server()\nassert s.request('POST', '/messages') == (400, None)\nassert s.request('GET', '/cats') == (404, None)\nassert s.request('DELETE', '/messages') == (405, None)"], ["Сначала проверьте путь, потом метод.", "Код и данные возвращайте через запятую."]),
    ],
    quiz=[Q["l5_02"][0], Q["l5_02"][1],
          q("Код 503. Чья это ошибка?", ["Клиента", "Сервера"], 1, "Пятёрка в начале: сервер."),
          q("Что проверить первым в ответе?", ["Длину тела", "Код статуса", "Заголовки"], 1, "При ошибке в теле может быть не то, что вы ждёте.")],
    sources=[S["l5_02"][2]],
))

L(lesson(
    "l5_02b", "Адрес запроса и параметры", 20,
    summary="Из чего состоит URL и как правильно добавить к нему параметры.",
    theory=r"""
    ## Разберём адрес
    `https://site.ru/search?q=кот&page=2`
    - `https` как общаемся.
    - `site.ru` с каким сервером.
    - `/search` путь: что именно на сервере.
    - `?` дальше начинаются параметры.
    - `q=кот` и `page=2` параметры, между ними `&`.
    Обычный почтовый адрес: город, улица, дом. А параметры это записка «квартира 5, код домофона 12».

    ## Проблема с пробелами
    В адресе разрешены не все символы. Пробел, русские буквы, знак `&` внутри значения всё сломают. Их нужно **закодировать**: пробел станет `+`, а буква превратится в код вроде `%D0%BA`. Вручную это делать не надо:
    ```
    from urllib.parse import urlencode

    params = {"q": "black cat", "page": 2}
    print(urlencode(params))
    ```
    Получится `q=black+cat&page=2`. Функция берёт словарь, сама ставит `=` и `&` и кодирует всё лишнее.

    ## Собираем адрес
    ```
    from urllib.parse import urlencode

    url = "https://site.ru/search?" + urlencode({"q": "кот"})
    print(url)
    ```
    Если параметров нет, знак вопроса тоже не нужен.

    ## Разбираем обратно
    ```
    from urllib.parse import urlparse, parse_qsl

    u = urlparse("https://site.ru/search?q=кот&page=2")
    print(u.netloc)
    print(u.path)
    print(parse_qsl(u.query))
    ```
    `urlparse` раскладывает адрес на части. `netloc` это имя сервера, `path` путь, `query` параметры одной строкой. `parse_qsl` делает из них список пар: `[('q', 'кот'), ('page', '2')]`.

    ## Слэши на стыке
    Если база кончается на `/` и путь начинается с `/`, получится два подряд. `rstrip("/")` убирает слэш справа, `lstrip("/")` слева.

    ## Запомните
    - Параметры собирает `urlencode(словарь)`.
    - Не склеивайте их вручную.
    """,
    examples=[
        ex("Ссылка на поиск", 'from urllib.parse import urlencode\n\ndef search_url(text, page=1):\n    params = {"q": text, "page": page}\n    return "https://site.ru/search?" + urlencode(params)\n\nprint(search_url("a&b"))\nprint(search_url("new york", 3))', ["Берём функцию.", "Текст и страница.", "Параметры словарём.", "Склеиваем с адресом.", "Внутри текста есть &.", "Внутри текста пробел."], "https://site.ru/search?q=a%26b&page=1\nhttps://site.ru/search?q=new+york&page=3", "Без кодирования сервер решил бы, что b это отдельный параметр."),
        ex("Что в ссылке", 'from urllib.parse import urlparse, parse_qsl\n\nurl = "https://shop.ru/items?color=red&size=M"\nparts = urlparse(url)\nparams = dict(parse_qsl(parts.query))\nprint(parts.netloc, parts.path)\nprint(params["color"], params.get("price", "любая"))', ["Берём функции.", "Ссылка.", "Разложили.", "Пары превратили в словарь.", "Сервер и путь.", "Обычная работа со словарём."], "shop.ru /items\nred любая", "Значения параметров всегда строки, даже если там число."),
    ],
    note=note("URL и параметры", "Параметры идут в адресе после знака вопроса.",
              ["urlencode({\"q\": \"кот\"}) — собрать.", "urlparse(url) — разложить адрес: netloc, path, query.", "parse_qsl(query) — список пар."],
              "from urllib.parse import urlencode, urlparse, parse_qsl", 'from urllib.parse import urlencode\nprint(urlencode({"a": 1, "b": "x y"}))', "a=1&b=x+y", ["Значения из адреса приходят строками."]),
    tasks=[
        changed(T["l5_02_t6"], difficulty="easy"),
        predict("l5_02b_t1", "easy", "Части адреса", 'from urllib.parse import urlparse\nu = urlparse("https://a.ru/news/5?x=1")\nprint(u.netloc)\nprint(u.path)', "a.ru\n/news/5", ["netloc это имя сервера."], "Путь идёт до знака вопроса."),
        changed(T["l5_02_t3"], difficulty="easy"),
        T["l5_02_t2"],
        practical("l5_02b_t2", "Следующая страница", "Напишите функцию `next_page(url)`: она увеличивает параметр `page` на 1. Если его нет, добавляет `page=2`. Остальные параметры и их порядок сохраняются. Пример: `https://a.ru/s?q=x&page=3` → `https://a.ru/s?q=x&page=4`.",
                  'from urllib.parse import urlparse, parse_qsl, urlencode\n\ndef next_page(url):\n    parts = urlparse(url)\n    params = dict(parse_qsl(parts.query))\n    params["page"] = int(params.get("page", 1)) + 1\n    return url.split("?")[0] + "?" + urlencode(params)', ["assert next_page('https://a.ru/s?q=x&page=3') == 'https://a.ru/s?q=x&page=4'", "assert next_page('https://a.ru/s') == 'https://a.ru/s?page=2'", "assert next_page('https://a.ru/s?page=1&q=a') == 'https://a.ru/s?page=2&q=a'"], ["Превратите параметры в словарь: dict(parse_qsl(...)).", "Начало адреса: url.split(\"?\")[0]", "Соберите обратно через urlencode."]),
    ],
    quiz=[Q["l5_02"][3],
          q("Почему нельзя просто приклеить текст к адресу?", ["Получится длинно", "Пробелы и & сломают адрес", "Python запрещает"], 1, "Их нужно закодировать."),
          q("Что вернёт parse_qsl(\"a=1&b=2\")?", ["{'a': 1, 'b': 2}", "[('a', '1'), ('b', '2')]", "'a=1&b=2'"], 1, "Список пар, значения строками."),
          qt("Что выведет код?", "p=1", "Один параметр.", code='from urllib.parse import urlencode\nprint(urlencode({"p": 1}))')],
    sources=[S["l5_02"][1]],
))

L(lesson(
    "l5_02c", "Отправляем запрос из Python", 25,
    summary="urlopen, requests, тайм-аут и повтор при обрыве.",
    theory=r"""
    ## Запрос без установки библиотек
    ```
    import json
    from urllib.request import urlopen

    url = "https://api.github.com/repos/python/cpython"
    with urlopen(url, timeout=10) as r:
        data = json.loads(r.read().decode("utf-8"))
    print(data["full_name"])
    ```
    - `urlopen` открывает адрес почти как файл.
    - `r.read()` отдаёт байты, а `decode("utf-8")` превращает их в текст.
    - Дальше знакомый `json.loads`.
    Для этого кода нужен интернет, поэтому пробуйте его в песочнице.

    ## Библиотека requests
    На компьютере чаще ставят библиотеку `requests`: с ней короче.
    ```
    import requests

    r = requests.get("https://api.site.ru/users", params={"page": 2}, timeout=10)
    if r.status_code == 200:
        print(r.json())
    ```
    Параметры она кодирует сама, а `r.json()` сразу разбирает ответ. Как её установить, расскажем в уроке про pip.

    ## Тайм-аут обязателен
    Сервер может молчать. Без `timeout` программа будет ждать вечно. `timeout=10` значит «жду десять секунд и сдаюсь».
    ! Забытый тайм-аут это самая частая причина, по которой программа «зависла».

    ## Сеть подводит
    Интернет пропал, сервер не ответил. Возникнет `TimeoutError` или `ConnectionError`. Часто достаточно попробовать ещё раз:
    ```
    def ask():
        return "данные"

    for i in range(3):
        try:
            print(ask())
            break
        except (TimeoutError, ConnectionError):
            print("пробую ещё раз")
    ```
    Удалось, выходим через `break`. Не удалось, идём на следующий круг.

    ## Почему в задачах сервер ненастоящий
    Настоящий сервер сегодня работает, завтра нет, и проверить решение на нём нельзя. Поэтому функция получает параметр `opener`: в жизни туда передают `urlopen`, а в проверке его подделку. Вы только вызываете `opener(url, timeout=10)`.

    ## Запомните
    - Всегда указывайте `timeout`.
    - Сначала код ответа, потом данные.
    - Обрыв сети ловим через `except`.
    """,
    examples=[
        ex("Ненастоящий сервер", 'import json\n\ndef fake_get(url, timeout):\n    return 200, \'{"temp": 12}\'\n\ndef weather(get, city):\n    status, body = get("https://api.ru/" + city, timeout=10)\n    if status != 200:\n        return None\n    return json.loads(body)["temp"]\n\nprint(weather(fake_get, "omsk"))', ["Для разбора ответа.", "Подделка вместо сети.", "Всегда отвечает одно и то же.", "Функция получает способ сходить в сеть.", "Вызывает его.", "Проверяет код.", "Плохо.", "Достаёт температуру.", "Проверяем без интернета."], "12", "Функция weather не заметит разницы, если передать ей настоящий запрос."),
        ex("Повторяем при обрыве", 'answers = [TimeoutError, TimeoutError, "ура"]\n\ndef flaky():\n    x = answers.pop(0)\n    if x is TimeoutError:\n        raise TimeoutError\n    return x\n\nfor i in range(1, 4):\n    try:\n        print(flaky())\n        break\n    except TimeoutError:\n        print("попытка", i, "не удалась")', ["Две неудачи, потом успех.", "Сервер с плохой связью.", "Берём следующий ответ.", "Неудача?", "Поднимаем ошибку.", "Успех.", "До трёх попыток.", "Пробуем.", "Вызываем.", "Получилось, хватит.", "Нет связи.", "Сообщаем и идём на новый круг."], "попытка 1 не удалась\nпопытка 2 не удалась\nура", "Количество попыток ограничено, иначе программа могла бы пробовать вечно."),
    ],
    note=note("Запрос из программы", "urlopen или requests отправляют запрос и возвращают ответ.",
              ["Всегда указывайте timeout.", "requests: r.status_code, r.json().", "Обрыв: TimeoutError, ConnectionError.", "Повторяйте ограниченное число раз."],
              "with urlopen(url, timeout=10) as r:\n    data = json.loads(r.read().decode(\"utf-8\"))", 'text = "кот".encode("utf-8")\nprint(len(text), text.decode("utf-8"))', "6 кот", ["В UTF-8 русская буква занимает два байта."]),
    tasks=[
        fill("l5_02c_t1", "easy", "Проверить и разобрать", "Допишите проверку кода и разбор ответа.", 'import json\n\ndef fake_get(url, timeout):\n    return 200, \'{"name": "Рекс"}\'\n\nstatus, body = fake_get("https://dogs.ru", timeout=___)\nif status == ___:\n    print(json.___(body)["name"])', 'import json\n\ndef fake_get(url, timeout):\n    return 200, \'{"name": "Рекс"}\'\n\nstatus, body = fake_get("https://dogs.ru", timeout=10)\nif status == 200:\n    print(json.loads(body)["name"])', [("", "Рекс")], ["Тайм-аут в секундах, например 10.", "Код успеха.", "Разбор JSON из строки."]),
        predict("l5_02c_t2", "easy", "Сколько попыток", 'n = 0\nfor i in range(5):\n    try:\n        n += 1\n        if n < 3:\n            raise ConnectionError\n        print("готово")\n        break\n    except ConnectionError:\n        print("ещё")\nprint(n)', "ещё\nещё\nготово\n3", ["Ошибка возникает, пока n меньше трёх."], "На третьей попытке ошибки не было, и break остановил цикл."),
        write("l5_02c_t3", "easy", "Запрос или запасной ответ", "Напишите функцию `safe_get(get, url)`. Она возвращает `get(url, timeout=5)`, а при `ConnectionError` или `TimeoutError` возвращает None.", "def safe_get(get, url):\n    try:\n        return get(url, timeout=5)\n    except (ConnectionError, TimeoutError):\n        return None", ["def ok(url, timeout):\n    return url, timeout\nassert safe_get(ok, 'a') == ('a', 5)", "def bad(url, timeout):\n    raise ConnectionError\nassert safe_get(bad, 'a') is None"], ["Две ошибки перечислите в скобках."]),
        T["l5_02_t4"],
        changed(T["l5_02_t5"], solution="def get_with_retry(opener, url, attempts=3):\n    for i in range(attempts):\n        try:\n            return opener(url, timeout=10)\n        except (TimeoutError, ConnectionError):\n            pass\n    return None"),
    ],
    quiz=[Q["l5_02"][2],
          q("Что делает r.json() в requests?", ["Разбирает ответ в словарь или список", "Сохраняет файл", "Отправляет запрос"], 0, "Заменяет json.loads(r.text)."),
          q("Сколько раз повторять неудачный запрос?", ["Пока не получится", "Ограниченное число раз", "Никогда"], 1, "Иначе программа может пробовать вечно."),
          q("Зачем в функцию передают opener?", ["Чтобы проверять её без сети", "Чтобы ускорить запрос", "Так требует HTTP"], 0, "Вместо сети можно подставить подделку.")],
    sources=[S["l5_02"][0]],
))

L(lesson(
    "l5_03", "REST: как устроены адреса API", 20,
    summary="Понятные правила, по которым сервисы дают доступ к данным.",
    theory=r"""
    ## Что такое API
    Кнопка в приложении «Показать мои заказы» отправляет запрос на сервер и получает JSON. Набор адресов, которые сервер готов обслуживать, называют **API**. Это меню ресторана: что можно заказать и как.

    ## REST: предметы и действия
    Чтобы не запоминать для каждого сервиса свои правила, придумали общий стиль, **REST**. Главная мысль такая:
    - адрес это **предмет** (существительное): `/tasks`, `/users/5`;
    - метод HTTP это **действие** (глагол).

    На примере списка задач:
    - `GET /tasks`: все задачи.
    - `GET /tasks/7`: задача номер 7.
    - `POST /tasks`: создать новую.
    - `PUT /tasks/7`: изменить.
    - `DELETE /tasks/7`: удалить.
    Адресов всего два, а действий пять. Адрес вроде `/deleteTask?id=7` в этом стиле не пишут: глагол уже есть в методе.

    ## Четыре действия с данными
    Создать, прочитать, изменить, удалить. По-английски Create, Read, Update, Delete, сокращённо **CRUD**. Почти любое приложение состоит из них.

    ## Коды ответа
    - `200`: вот данные.
    - `201`: создано.
    - `204`: сделано, показывать нечего. Обычно после удаления.
    - `404`: нет такой задачи.

    ## Каждый запрос сам по себе
    Сервер не помнит, что вы спрашивали минуту назад. Всё нужное, например пропуск для входа, отправляют каждый раз, обычно в заголовке `Authorization`.

    ## Разобрать путь
    ```
    path = "/tasks/7"
    parts = path.strip("/").split("/")
    print(parts)
    ```
    Получим `['tasks', '7']`. Без `strip` первым элементом была бы пустая строка.

    ## Запомните
    - Адрес называет предмет, метод называет действие.
    - `GET`, `POST`, `PUT`, `DELETE`.
    """,
    examples=[
        ex("Кто что делает", 'actions = [("GET", "/books"), ("POST", "/books"), ("DELETE", "/books/3")]\nnames = {"GET": "прочитать", "POST": "создать", "PUT": "изменить", "DELETE": "удалить"}\nfor method, path in actions:\n    print(f"{method} {path}: {names[method]}")', ["Три запроса.", "Что значит каждый метод.", "Перебираем пары.", "Метод подсказывает действие."], "GET /books: прочитать\nPOST /books: создать\nDELETE /books/3: удалить", "По такой строке понятно, что произойдёт, даже без документации."),
        ex("Выводим список задач", 'import json\n\nstatus = 200\nbody = \'[{"id": 1, "title": "Хлеб", "done": true}, {"id": 2, "title": "Уроки", "done": false}]\'\nif status == 200:\n    for t in json.loads(body):\n        mark = "+" if t["done"] else "-"\n        print(mark, t["title"])', ["Модуль.", "Код ответа.", "Так отвечает GET /tasks.", "Всё хорошо?", "Перебираем задачи.", "Отметка о выполнении.", "Показываем."], "+ Хлеб\n- Уроки", "Приложение со списком дел внутри делает ровно это."),
    ],
    note=note("REST", "REST — стиль API: адрес называет предмет, метод называет действие.",
              ["GET /tasks — список, GET /tasks/7 — один.", "POST /tasks — создать (201).", "PUT /tasks/7 — изменить.", "DELETE /tasks/7 — удалить (204)."],
              "GET /tasks/7", 'print("/users/5".strip("/").split("/"))', "['users', '5']", ["Глаголов в адресе быть не должно."]),
    tasks=[
        changed(T["l5_03_t6"], difficulty="easy"),
        changed(T["l5_03_t1"], starter="crud = {'POST': 'C', 'GET': 'R', 'PUT': 'U', 'DELETE': 'D'}\nprint(''.join([crud[m] for m in ['GET', 'POST', 'DELETE']]))", solution="crud = {'POST': 'C', 'GET': 'R', 'PUT': 'U', 'DELETE': 'D'}\nprint(''.join([crud[m] for m in ['GET', 'POST', 'DELETE']]))"),
        changed(T["l5_03_t4"], difficulty="easy"),
        T["l5_03_t2"],
        practical("l5_03_t7", "Кто обработает запрос", "Напишите функцию `route(method, path)` для сервиса книг. Она возвращает строку: `GET /books` → `список`, `POST /books` → `создание`, `GET /books/5` → `книга 5`, `DELETE /books/5` → `удаление 5`. Если путь не про книги или номер не число, `404`. Если метод для этого пути не подходит, `405`.",
                  'def route(method, path):\n    parts = path.strip("/").split("/")\n    if parts[0] != "books" or len(parts) > 2:\n        return "404"\n    if len(parts) == 1:\n        return {"GET": "список", "POST": "создание"}.get(method, "405")\n    number = parts[1]\n    if not number.isdigit():\n        return "404"\n    if method == "GET":\n        return "книга " + number\n    if method == "DELETE":\n        return "удаление " + number\n    return "405"', ["assert route('GET', '/books') == 'список'\nassert route('POST', '/books') == 'создание'\nassert route('GET', '/books/5') == 'книга 5'\nassert route('DELETE', '/books/12') == 'удаление 12'", "assert route('GET', '/cats') == '404'\nassert route('GET', '/books/abc') == '404'\nassert route('DELETE', '/books') == '405'\nassert route('POST', '/books/5') == '405'"], ["Разрежьте путь: path.strip(\"/\").split(\"/\")", "Сначала отсейте чужие пути, потом разберите два случая: с номером и без."]),
    ],
    quiz=[Q["l5_03"][0], Q["l5_03"][1], Q["l5_03"][2], Q["l5_03"][3]],
    sources=S["l5_03"],
))

L(lesson(
    "l5_03b", "Пишем свой маленький API", 25,
    summary="Класс, который отвечает на запросы, и выдача по страницам.",
    theory=r"""
    ## Побудем сервером
    Лучший способ понять API это написать его. Сеть нам не нужна: сделаем класс с методом `handle`, который получает метод и путь, а возвращает код и данные.

    ## Где хранить
    Задачи ищут по номеру, значит, словарь: номер → задача. Номера раздаёт сам сервер, для этого нужен счётчик:
    ```
    class Notes:
        def __init__(self):
            self.items = {}
            self.next_id = 1

        def create(self, text):
            note = {"id": self.next_id, "text": text}
            self.items[self.next_id] = note
            self.next_id += 1
            return 201, note

        def get(self, note_id):
            if note_id not in self.items:
                return 404, None
            return 200, self.items[note_id]

    api = Notes()
    print(api.create("хлеб"))
    print(api.get(1))
    print(api.get(5))
    ```
    Почему не взять номером `len(self.items) + 1`? После удаления такой номер может совпасть с существующим. Счётчик только растёт.

    ## Порядок проверок
    Сначала спрашиваем, тот ли это путь. Потом есть ли запись. И только потом выполняем действие. Каждая неудача сразу возвращает свой код.

    ## Выдача по страницам
    В интернет-магазине миллион товаров, и отдавать их все сразу нельзя. API отдаёт по частям, это называют **пагинацией**: `GET /items?page=2`. Нужную часть берёт срез:
    ```
    items = [10, 20, 30, 40, 50]
    page = 2
    per_page = 2
    start = (page - 1) * per_page
    print(items[start:start + per_page])
    ```
    Для второй страницы начинаем с индекса 2 и получаем `[30, 40]`. Срез за концом списка вернёт пустой список, а не ошибку.

    ## Сколько всего страниц
    Количество делим на размер страницы и округляем **вверх**: `math.ceil(5 / 2)` это 3. На последней странице может быть меньше элементов.

    ## Запомните
    - Номера раздаёт счётчик, он не уменьшается.
    - `start = (page - 1) * per_page`.
    """,
    examples=[
        ex("Все страницы по очереди", 'import math\n\nitems = ["а", "б", "в", "г", "д"]\nper_page = 2\npages = math.ceil(len(items) / per_page)\nfor page in range(1, pages + 1):\n    start = (page - 1) * per_page\n    print(page, items[start:start + per_page])', ["Для округления вверх.", "Данные.", "Размер страницы.", "Сколько страниц.", "Нумерация с единицы.", "Откуда начинаем.", "Показываем кусок."], "1 ['а', 'б']\n2 ['в', 'г']\n3 ['д']", "Так устроена любая лента с кнопкой «Показать ещё»."),
        ex("Счётчик и удаление", 'items = {}\nnext_id = 1\nfor text in ["раз", "два"]:\n    items[next_id] = text\n    next_id += 1\ndel items[1]\nitems[next_id] = "три"\nprint(items)', ["Хранилище.", "Первый номер.", "Две записи.", "Записываем под номером.", "Готовим следующий.", "Удалили первую.", "Новая запись.", "Номера не повторились."], "{2: 'два', 3: 'три'}", "С len(items) + 1 новая запись получила бы номер 2 и стёрла бы «два»."),
    ],
    note=note("Свой API", "Функция получает метод и путь, возвращает код и данные.",
              ["Храните записи в словаре: номер → запись.", "Номера раздаёт счётчик next_id.", "Страница: items[start:start + per_page].", "Число страниц: math.ceil(total / per_page)."],
              "start = (page - 1) * per_page\nchunk = items[start:start + per_page]", "a = [1, 2, 3]\nprint(a[2:4], a[4:6])", "[3] []", ["Срез за границей даёт пустой список."]),
    tasks=[
        fill("l5_03b_t1", "easy", "Вторая страница", "Допишите начало страницы.", "items = list(range(1, 11))\npage = 2\nper_page = 4\nstart = (___ - 1) * ___\nprint(items[start:start + per_page])", "items = list(range(1, 11))\npage = 2\nper_page = 4\nstart = (page - 1) * per_page\nprint(items[start:start + per_page])", [("", "[5, 6, 7, 8]")], ["Сколько элементов нужно пропустить?"]),
        predict("l5_03b_t2", "easy", "Номера записей", 'd = {}\nn = 1\nfor x in ["a", "b", "c"]:\n    d[n] = x\n    n += 1\ndel d[3]\nd[n] = "z"\nprint(d)', "{1: 'a', 2: 'b', 4: 'z'}", ["После трёх записей n равно 4."], "Счётчик не вернулся назад, поэтому номер 3 не использован повторно."),
        write("l5_03b_t3", "easy", "Сколько страниц", "Напишите функцию `pages(total, per_page)`: количество страниц для total элементов.", "import math\n\ndef pages(total, per_page):\n    return math.ceil(total / per_page)", ["assert pages(10, 5) == 2", "assert pages(11, 5) == 3", "assert pages(0, 5) == 0"], ["Округление вверх: math.ceil"]),
        changed(T["l5_03_t5"], difficulty="medium"),
        changed(T["l5_03_t3"], difficulty="hard"),
    ],
    quiz=[q("Почему номер новой записи не берут как len(items) + 1?", ["Это медленно", "После удаления номер может повториться", "len не работает со словарём"], 1, "Счётчик только растёт."),
          q("Какой код вернуть после удаления?", ["201", "204", "404"], 1, "Сделано, показывать нечего."),
          qt("Что выведет код?", "[3, 4]", "Пропустили две, взяли две.", code="a = [1, 2, 3, 4, 5]\nstart = (2 - 1) * 2\nprint(a[start:start + 2])"),
          q("21 товар, по 10 на странице. Сколько страниц?", ["2", "3", "21"], 1, "На третьей один товар.")],
    sources=S["l5_03"],
))

L(lesson(
    "l5_04", "База данных: первая таблица", 25,
    summary="SQLite: создать таблицу, добавить строки, прочитать.",
    theory=r"""
    ## Когда файла мало
    В JSON удобно хранить сто заметок. А если их миллион? Чтобы изменить одну, придётся прочитать и записать весь файл. **База данных** хранит данные в таблицах, быстро находит нужное и меняет только то, что просили.

    ## SQLite
    Самая простая база, она уже есть в Python. Вся база это один файл. Ею пользуются телефоны, браузеры и это приложение.

    ## Подключаемся
    ```
    import sqlite3

    con = sqlite3.connect(":memory:")
    ```
    `connect` открывает базу. Обычно пишут имя файла, `"shop.db"`. Особое имя `":memory:"` создаёт базу в памяти: она исчезнет вместе с программой, для уроков это удобно.

    ## Язык SQL
    С базой говорят на языке **SQL**. Команды пишут строкой и передают в `execute`:
    ```
    import sqlite3

    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE cats (name TEXT, age INTEGER)")
    con.execute("INSERT INTO cats VALUES ('Мурка', 3)")
    for row in con.execute("SELECT name, age FROM cats"):
        print(row)
    ```
    - `CREATE TABLE cats (...)`: создай таблицу. В скобках столбцы и их типы. `TEXT` текст, `INTEGER` целое, `REAL` дробное.
    - `INSERT INTO cats VALUES (...)`: добавь строку.
    - `SELECT name, age FROM cats`: достань эти столбцы.
    Каждая строка приходит кортежем: `('Мурка', 3)`.

    ## Много строк сразу
    `executemany` выполнит команду для каждого кортежа из списка. Вместо значений ставят `?`:
    `con.executemany("INSERT INTO cats VALUES (?, ?)", [("Том", 5), ("Бася", 1)])`

    ## Достать результат
    - `fetchall()`: список всех строк.
    - `fetchone()`: одна строка или `None`.
    Если строка состоит из одного значения, это всё равно кортеж: `(3,)`. Само число лежит в `[0]`.

    ## Запомните
    - `CREATE TABLE`, `INSERT INTO`, `SELECT ... FROM`.
    - Команды SQL принято писать большими буквами, но это не обязательно.
    """,
    examples=[
        ex("Магазин", 'import sqlite3\n\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE goods (name TEXT, price INTEGER)")\ncon.executemany("INSERT INTO goods VALUES (?, ?)", [("чай", 50), ("сыр", 300)])\nrows = con.execute("SELECT name, price FROM goods").fetchall()\nprint(rows)\nfor name, price in rows:\n    print(name, price)', ["Модуль.", "База в памяти.", "Таблица с двумя столбцами.", "Сразу две строки.", "Забираем всё списком.", "Список кортежей.", "Распаковываем.", "Показываем."], "[('чай', 50), ('сыр', 300)]\nчай 50\nсыр 300", "Дальше с данными работают как с обычным списком пар."),
        ex("Сколько строк", 'import sqlite3\n\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE t (n INTEGER)")\ncon.executemany("INSERT INTO t VALUES (?)", [(5,), (7,), (9,)])\nrow = con.execute("SELECT COUNT(*) FROM t").fetchone()\nprint(row)\nprint(row[0])', ["Модуль.", "База.", "Один столбец.", "Кортеж из одного элемента пишут с запятой.", "COUNT(*) считает строки.", "Пришёл кортеж.", "Достали число."], "(3,)\n3", "Запятая в (5,) обязательна: без неё это просто число в скобках."),
    ],
    note=note("SQLite", "SQLite — база данных в одном файле, модуль для неё есть в Python.",
              ["sqlite3.connect(\"файл.db\") — открыть.", "CREATE TABLE t (name TEXT, age INTEGER)", "INSERT INTO t VALUES (?, ?)", "SELECT name FROM t", "fetchall() — все строки, fetchone() — одна."],
              'con = sqlite3.connect("shop.db")\ncon.execute("SELECT * FROM goods").fetchall()', 'import sqlite3\nc = sqlite3.connect(":memory:")\nc.execute("CREATE TABLE t (a TEXT)")\nc.execute("INSERT INTO t VALUES (\'x\')")\nprint(c.execute("SELECT a FROM t").fetchall())', "[('x',)]", ["Строка результата — всегда кортеж."]),
    tasks=[
        changed(T["l5_04_t6"], difficulty="easy"), T["l5_04_t1"], changed(T["l5_04_t4"], difficulty="easy"),
        write("l5_04_t7", "medium", "Имена списком", "Напишите функцию `names(con)`: в базе есть таблица `users (name TEXT, age INTEGER)`, верните список имён строками, а не кортежами.", 'def names(con):\n    rows = con.execute("SELECT name FROM users").fetchall()\n    return [row[0] for row in rows]', ["import sqlite3\nc = sqlite3.connect(':memory:')\nc.execute('CREATE TABLE users (name TEXT, age INTEGER)')\nassert names(c) == []\nc.executemany('INSERT INTO users VALUES (?, ?)', [('Аня', 1), ('Ян', 2)])\nassert names(c) == ['Аня', 'Ян'], names(c)"], ["SELECT name FROM users вернёт кортежи из одного элемента.", "Возьмите row[0] у каждого."]),
        practical("l5_04_t8", "Из списка в базу", "Прочитайте N, затем N строк вида `чай 50`. Создайте в памяти таблицу `goods (name TEXT, price INTEGER)` и запишите туда товары. Затем выведите количество строк, потом сумму цен запросом `SELECT SUM(price) FROM goods`.",
                  'import sqlite3\n\nrows = []\nfor i in range(int(input())):\n    name, price = input().split()\n    rows.append((name, int(price)))\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE goods (name TEXT, price INTEGER)")\ncon.executemany("INSERT INTO goods VALUES (?, ?)", rows)\nprint(con.execute("SELECT COUNT(*) FROM goods").fetchone()[0])\nprint(con.execute("SELECT SUM(price) FROM goods").fetchone()[0])', [("2\nчай 50\nсыр 300", "2\n350"), ("1\na 7", "1\n7", True)], ["Соберите список кортежей и передайте его в executemany.", "Одно число: fetchone()[0]"]),
    ],
    quiz=[Q["l5_04"][0], Q["l5_04"][3],
          q("Какая команда добавляет строку?", ["ADD ROW", "INSERT INTO", "APPEND"], 1, "INSERT INTO таблица VALUES (...)."),
          q("Что придёт в row при SELECT name?", ["Строка с именем", "Кортеж из одного элемента", "Словарь"], 1, "Само имя: row[0].")],
    sources=S["l5_04"],
))

L(lesson(
    "l5_04b", "Безопасные запросы и сохранение", 25,
    summary="Знак вопроса вместо склейки, commit и действия «всё или ничего».",
    theory=r"""
    ## Опасная склейка
    Ищем пользователя по имени, которое ввёл человек. Хочется написать так: `f"SELECT * FROM users WHERE name = '{name}'"`. А теперь представьте, что ввели `' OR '1'='1`. Получится запрос, который вернёт **всех** пользователей. Это называется SQL-инъекция, и через неё крадут базы целиком.

    ## Правильно: знак вопроса
    ```
    import sqlite3

    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE users (name TEXT)")
    con.execute("INSERT INTO users VALUES (?)", ("Аня",))

    name = "Аня"
    row = con.execute("SELECT name FROM users WHERE name = ?", (name,)).fetchone()
    print(row)
    ```
    На месте значения стоит `?`, а сами значения идут вторым аргументом, кортежем. База точно знает, что это данные, а не команда.
    ! Один параметр тоже кортеж, с запятой: `(name,)`.

    ## Номер строки
    Столбец `id INTEGER PRIMARY KEY` база заполняет сама: 1, 2, 3. У каждой строки свой номер. Узнать номер только что добавленной строки можно через `cur.lastrowid`:
    ```
    import sqlite3

    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, text TEXT)")
    cur = con.execute("INSERT INTO notes (text) VALUES (?)", ("хлеб",))
    print(cur.lastrowid)
    ```
    После имени таблицы перечислили столбцы, которые заполняем сами.

    ## Сохранить
    Изменения попадут в файл только после `con.commit()`. Забыли, и после перезапуска записи не будет.

    ## Всё или ничего
    Переводим деньги: у Ани снять, Яну добавить. Если программа упадёт посередине, деньги пропадут. Несколько действий объединяют в **транзакцию**. Пишите их внутри `with con:`. Дошли до конца, всё сохранится. Случилась ошибка, база вернётся к тому, что было.

    ## Запомните
    - Значения передавайте через `?`, никогда не склеивайте.
    - `commit()` сохраняет, `with con:` делает это сам и отменяет при ошибке.
    """,
    examples=[
        ex("Записная книжка", 'import sqlite3\n\ndef add(con, text):\n    cur = con.execute("INSERT INTO notes (text) VALUES (?)", (text,))\n    con.commit()\n    return cur.lastrowid\n\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, text TEXT)")\nprint(add(con, "хлеб"))\nprint(add(con, "it\'s ok"))\nprint(con.execute("SELECT * FROM notes").fetchall())', ["Модуль.", "Функция добавления.", "Значение через знак вопроса.", "Сохранили.", "Номер новой строки.", "База.", "Таблица с номером.", "Первая запись.", "Кавычка внутри текста не помешала.", "Звёздочка значит «все столбцы»."], "1\n2\n[(1, 'хлеб'), (2, \"it's ok\")]", "Со склейкой строк запись it's ok сломала бы запрос."),
        ex("Отмена при ошибке", 'import sqlite3\n\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE bank (name TEXT, money INTEGER)")\ncon.execute("INSERT INTO bank VALUES (\'Аня\', 100)")\ncon.commit()\ntry:\n    with con:\n        con.execute("UPDATE bank SET money = money - 70")\n        raise ValueError("свет погас")\nexcept ValueError:\n    print("отменили")\nprint(con.execute("SELECT money FROM bank").fetchone()[0])', ["Модуль.", "База.", "Счета.", "У Ани сто.", "Сохранили.", "Ждём ошибку.", "Начали транзакцию.", "Сняли 70.", "И тут сбой.", "Ловим.", "Сообщаем.", "Деньги на месте."], "отменили\n100", "Без with деньги списались бы, а получатель их не увидел."),
    ],
    note=note("Параметры и транзакции", "Знак ? защищает запрос, транзакция сохраняет всё или ничего.",
              ["execute(\"... WHERE name = ?\", (name,))", "id INTEGER PRIMARY KEY — номер ставит база.", "cur.lastrowid — номер новой строки.", "con.commit() — сохранить.", "with con: — сохранить или отменить всё."],
              'con.execute("INSERT INTO t (a) VALUES (?)", (x,))\ncon.commit()', 'import sqlite3\nc = sqlite3.connect(":memory:")\nc.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, a TEXT)")\nprint(c.execute("INSERT INTO t (a) VALUES (?)", ("x",)).lastrowid)', "1", ["Не вставляйте в SQL значения через f-строку."]),
    tasks=[
        fill("l5_04b_t1", "easy", "Знак вопроса", "Передайте имя параметром.", 'import sqlite3\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE users (name TEXT, age INTEGER)")\ncon.executemany("INSERT INTO users VALUES (?, ?)", [("Аня", 20), ("Ян", 17)])\nname = input()\nrow = con.execute("SELECT age FROM users WHERE name = ___", (___,)).fetchone()\nprint(row[0])', 'import sqlite3\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE users (name TEXT, age INTEGER)")\ncon.executemany("INSERT INTO users VALUES (?, ?)", [("Аня", 20), ("Ян", 17)])\nname = input()\nrow = con.execute("SELECT age FROM users WHERE name = ?", (name,)).fetchone()\nprint(row[0])', [("Ян", "17"), ("Аня", "20", True)], ["На месте значения ставят один символ.", "Переменная, в которой лежит ввод."]),
        changed(T["l5_04_t2"], difficulty="easy"),
        predict("l5_04b_t2", "easy", "Номера строк", 'import sqlite3\nc = sqlite3.connect(":memory:")\nc.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, a TEXT)")\nfor x in ["да", "нет"]:\n    cur = c.execute("INSERT INTO t (a) VALUES (?)", (x,))\nprint(cur.lastrowid)\nprint(c.execute("SELECT * FROM t").fetchone())', "2\n(1, 'да')", ["База нумерует строки с единицы."], "Последней добавлена вторая строка, а fetchone вернул первую."),
        T["l5_04_t3"],
        T["l5_04_t5"],
    ],
    quiz=[Q["l5_04"][1], Q["l5_04"][2],
          q("Чем опасна склейка запроса из ввода пользователя?", ["Запрос станет длиннее", "Пользователь может подставить свою команду", "Ничем"], 1, "Это SQL-инъекция."),
          q("Что сделает with con:, если внутри ошибка?", ["Сохранит половину", "Отменит все изменения", "Удалит таблицу"], 1, "Всё или ничего.")],
    sources=S["l5_04"],
))

L(lesson(
    "l5_05", "SQL: выбрать и упорядочить", 25,
    summary="SELECT, WHERE, ORDER BY и LIMIT.",
    theory=r"""
    ## Просьба к базе
    SQL читается почти как английская фраза. Мы говорим, **что** хотим получить, а как искать, база решает сама.

    Пусть есть таблица `students` со столбцами `name` и `score`.
    ```
    SELECT name FROM students
    ```
    «Выбери имена из students». Звёздочка вместо имени значит «все столбцы».

    ## Условие: WHERE
    ```
    SELECT name FROM students WHERE score >= 90
    ```
    «... где балл не меньше 90». Условия похожи на Python, но есть отличия:
    - равенство это один знак: `score = 90`;
    - текст в одинарных кавычках: `name = 'Аня'`;
    - условия соединяют `AND` и `OR`;
    - начинается с буквы: `name LIKE 'А%'`. Знак `%` значит «что угодно».

    ## Порядок: ORDER BY
    ```
    SELECT name, score FROM students ORDER BY score DESC
    ```
    «... упорядочи по баллу, по убыванию». `DESC` от descending. Без него будет от меньшего к большему.

    ## Только первые: LIMIT
    ```
    SELECT name FROM students ORDER BY score DESC LIMIT 3
    ```
    Тройка лучших.

    ## Порядок слов важен
    `SELECT`, `FROM`, `WHERE`, `ORDER BY`, `LIMIT`. Переставите, получите ошибку `syntax error`.

    ## Попробуем из Python
    ```
    import sqlite3

    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE students (name TEXT, score INTEGER)")
    con.executemany("INSERT INTO students VALUES (?, ?)", [("Аня", 95), ("Ян", 70), ("Ли", 91)])
    sql = "SELECT name FROM students WHERE score >= 90 ORDER BY name"
    print(con.execute(sql).fetchall())
    ```
    Ответ `[('Аня',), ('Ли',)]`.

    ## Почему не отобрать в Python
    Можно забрать всё и отфильтровать циклом. Но если строк миллион, база сделает это намного быстрее и пришлёт только нужное.

    ## Запомните
    - `SELECT что FROM откуда WHERE какие ORDER BY порядок LIMIT сколько`
    """,
    examples=[
        ex("Дешёвые товары", 'import sqlite3\n\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE goods (name TEXT, price INTEGER)")\ncon.executemany("INSERT INTO goods VALUES (?, ?)", [("чай", 50), ("сыр", 300), ("сок", 90), ("соль", 20)])\nsql = "SELECT name, price FROM goods WHERE price < 100 ORDER BY price"\nfor name, price in con.execute(sql):\n    print(name, price)', ["Модуль.", "База.", "Таблица.", "Четыре товара.", "Дешевле ста, от дешёвых.", "Идём по ответу.", "Показываем."], "соль 20\nчай 50\nсок 90", "Отбор и сортировку сделала база, в Python остался только вывод."),
        ex("Поиск по началу", 'import sqlite3\n\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE goods (name TEXT)")\ncon.executemany("INSERT INTO goods VALUES (?)", [("сок",), ("соль",), ("чай",)])\nstart = "со"\nrows = con.execute("SELECT name FROM goods WHERE name LIKE ? ORDER BY name", (start + "%",))\nprint([r[0] for r in rows])', ["Модуль.", "База.", "Один столбец.", "Три товара.", "Что ввёл человек.", "Процент добавляем к параметру.", "Достаём названия."], "['сок', 'соль']", "Даже для LIKE значение передаётся через знак вопроса."),
    ],
    note=note("SELECT", "SELECT достаёт из таблицы нужные строки и столбцы.",
              ["SELECT name FROM t WHERE age > 18", "ORDER BY age — по возрастанию, DESC — по убыванию.", "LIMIT 3 — первые три.", "LIKE 'А%' — начинается с А."],
              "SELECT name FROM students WHERE score >= 90 ORDER BY score DESC LIMIT 3", 'import sqlite3\nc = sqlite3.connect(":memory:")\nc.execute("CREATE TABLE t (n INTEGER)")\nc.executemany("INSERT INTO t VALUES (?)", [(3,), (9,), (5,)])\nprint(c.execute("SELECT n FROM t WHERE n > 3 ORDER BY n DESC").fetchall())', "[(9,), (5,)]", ["В SQL равенство — один знак =."]),
    tasks=[
        changed(T["l5_05_t6"], difficulty="easy"), T["l5_05_t1"],
        predict("l5_05_t7", "easy", "Первые два", 'import sqlite3\nc = sqlite3.connect(":memory:")\nc.execute("CREATE TABLE t (n INTEGER)")\nc.executemany("INSERT INTO t VALUES (?)", [(4,), (1,), (8,), (6,)])\nfor row in c.execute("SELECT n FROM t ORDER BY n DESC LIMIT 2"):\n    print(row[0])', "8\n6", ["DESC: от большего к меньшему."], "После сортировки 8, 6, 4, 1 взяли первые две строки."),
        write("l5_05_t8", "medium", "Поиск по цене", "Напишите функцию `cheap(con, limit)`: из таблицы `goods (name, price)` верните список названий товаров дешевле limit, от дешёвых к дорогим. Число передайте через `?`.", 'def cheap(con, limit):\n    sql = "SELECT name FROM goods WHERE price < ? ORDER BY price"\n    return [row[0] for row in con.execute(sql, (limit,))]', ["import sqlite3\nc = sqlite3.connect(':memory:')\nc.execute('CREATE TABLE goods (name TEXT, price INTEGER)')\nc.executemany('INSERT INTO goods VALUES (?, ?)', [('сыр', 300), ('чай', 50), ('сок', 40)])\nassert cheap(c, 100) == ['сок', 'чай'], cheap(c, 100)\nassert cheap(c, 10) == []"], ["WHERE price < ? ORDER BY price", "Из кортежей возьмите первый элемент."]),
        practical("l5_05_t9", "Поиск с настройками", "Напишите функцию `search(con, text, max_price=None)` для таблицы `goods (name, price)`. Она возвращает список пар (название, цена), где название начинается с text, а если указан max_price, то цена не больше него. Сортировка по цене, затем по названию. Значения только через `?`.",
                  'def search(con, text, max_price=None):\n    sql = "SELECT name, price FROM goods WHERE name LIKE ?"\n    params = [text + "%"]\n    if max_price is not None:\n        sql += " AND price <= ?"\n        params.append(max_price)\n    sql += " ORDER BY price, name"\n    return con.execute(sql, params).fetchall()', ["import sqlite3\nc = sqlite3.connect(':memory:')\nc.execute('CREATE TABLE goods (name TEXT, price INTEGER)')\nc.executemany('INSERT INTO goods VALUES (?, ?)', [('соль', 20), ('сок', 90), ('чай', 50), ('соус', 90)])\nassert search(c, 'со') == [('соль', 20), ('сок', 90), ('соус', 90)], search(c, 'со')\nassert search(c, 'со', 50) == [('соль', 20)]\nassert search(c, '', 50) == [('соль', 20), ('чай', 50)]\nassert search(c, \"'\") == []"], ["Собирайте текст запроса по частям, а значения складывайте в список params.", "Кусок \" AND price <= ?\" добавляйте, только если max_price задан.", "Пробелы в начале кусков обязательны."]),
    ],
    quiz=[Q["l5_05"][0],
          q("Как в SQL записать «имя равно Аня»?", ["name == \"Аня\"", "name = 'Аня'", "name is Аня"], 1, "Один знак и одинарные кавычки."),
          q("Что идёт раньше в запросе?", ["ORDER BY", "WHERE"], 1, "Сначала отбор, потом порядок."),
          q("Что значит DESC?", ["По убыванию", "Описание", "Удалить"], 0, "От большего к меньшему.")],
    sources=S["l5_05"],
))

L(lesson(
    "l5_05b", "SQL: изменить и удалить", 20,
    summary="UPDATE и DELETE. Почему про WHERE забывать нельзя.",
    theory=r"""
    ## Изменить строки
    ```
    UPDATE goods SET price = 60 WHERE name = 'чай'
    ```
    «Обнови goods, поставь цену 60 там, где название чай». Можно менять, опираясь на старое значение: `SET price = price + 10`. И несколько столбцов сразу, через запятую.

    ## Удалить строки
    ```
    DELETE FROM goods WHERE price > 1000
    ```

    ## Самая дорогая ошибка
    ! Забыть `WHERE`. `UPDATE goods SET price = 60` поставит 60 **всем** товарам. `DELETE FROM goods` удалит **всё**. База не переспросит.

    Привычка, которая спасает: сначала напишите `SELECT` с тем же условием и посмотрите, какие строки попадут. Потом замените начало на `UPDATE` или `DELETE`.

    ## Сколько строк изменилось
    ```
    import sqlite3

    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE goods (name TEXT, price INTEGER)")
    con.executemany("INSERT INTO goods VALUES (?, ?)", [("чай", 50), ("сыр", 300)])
    cur = con.execute("UPDATE goods SET price = ? WHERE name = ?", (60, "чай"))
    print(cur.rowcount)
    print(con.execute("SELECT * FROM goods").fetchall())
    ```
    `rowcount` вернёт количество затронутых строк, здесь 1. Если 0, такой строки не нашлось. Порядок значений в кортеже такой же, как порядок знаков `?` в запросе.

    ## Пустые значения
    Отсутствие значения в базе это `NULL`, в Python он придёт как `None`. Проверяют его особым образом: `WHERE phone IS NULL`. Запись `= NULL` никогда не сработает.

    ## Запомните
    - `UPDATE таблица SET столбец = значение WHERE условие`
    - `DELETE FROM таблица WHERE условие`
    - Без `WHERE` изменится всё.
    """,
    examples=[
        ex("Сначала посмотреть", 'import sqlite3\n\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE tasks (title TEXT, done INTEGER)")\ncon.executemany("INSERT INTO tasks VALUES (?, ?)", [("хлеб", 1), ("уроки", 0), ("звонок", 1)])\nprint(con.execute("SELECT title FROM tasks WHERE done = 1").fetchall())\ncon.execute("DELETE FROM tasks WHERE done = 1")\nprint(con.execute("SELECT title FROM tasks").fetchall())', ["Модуль.", "База.", "Задачи: 1 сделана, 0 нет.", "Три задачи.", "Смотрим, что удалим.", "Удаляем с тем же условием.", "Осталась одна."], "[('хлеб',), ('звонок',)]\n[('уроки',)]", "Отдельного типа для True и False в SQLite нет, используют 1 и 0."),
        ex("Была ли такая строка", 'import sqlite3\n\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE users (name TEXT, age INTEGER)")\ncon.execute("INSERT INTO users VALUES (\'Аня\', 20)")\nfor name in ["Аня", "Ян"]:\n    cur = con.execute("UPDATE users SET age = age + 1 WHERE name = ?", (name,))\n    print(name, "обновлено:", cur.rowcount)', ["Модуль.", "База.", "Таблица.", "Одна строка.", "Проверяем двоих.", "Увеличиваем возраст.", "Сколько строк затронуто."], "Аня обновлено: 1\nЯн обновлено: 0", "Ошибки для Яна не было, поэтому результат стоит проверять."),
    ],
    note=note("UPDATE и DELETE", "UPDATE меняет строки, DELETE удаляет. WHERE говорит, какие.",
              ["UPDATE t SET a = 1 WHERE id = 5", "DELETE FROM t WHERE id = 5", "cur.rowcount — сколько строк затронуто.", "Пустое значение: IS NULL."],
              "UPDATE goods SET price = price + 10 WHERE name = 'чай'", 'import sqlite3\nc = sqlite3.connect(":memory:")\nc.execute("CREATE TABLE t (n INTEGER)")\nc.executemany("INSERT INTO t VALUES (?)", [(1,), (2,)])\nprint(c.execute("DELETE FROM t WHERE n = 2").rowcount)', "1", ["Сначала проверьте условие через SELECT."]),
    tasks=[
        fill("l5_05b_t1", "easy", "Новая цена", "Поменяйте цену только у сыра.", 'import sqlite3\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE goods (name TEXT, price INTEGER)")\ncon.executemany("INSERT INTO goods VALUES (?, ?)", [("чай", 50), ("сыр", 300)])\ncon.execute("___ goods SET price = 250 ___ name = \'сыр\'")\nprint(con.execute("SELECT price FROM goods").fetchall())', 'import sqlite3\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE goods (name TEXT, price INTEGER)")\ncon.executemany("INSERT INTO goods VALUES (?, ?)", [("чай", 50), ("сыр", 300)])\ncon.execute("UPDATE goods SET price = 250 WHERE name = \'сыр\'")\nprint(con.execute("SELECT price FROM goods").fetchall())', [("", "[(50,), (250,)]")], ["Слово «обновить» и слово «где»."]),
        predict("l5_05b_t2", "easy", "Кто остался", 'import sqlite3\nc = sqlite3.connect(":memory:")\nc.execute("CREATE TABLE t (n INTEGER)")\nc.executemany("INSERT INTO t VALUES (?)", [(5,), (10,), (15,)])\nc.execute("DELETE FROM t WHERE n > 7")\nprint(c.execute("SELECT n FROM t").fetchall())', "[(5,)]", ["Удаляются 10 и 15."], "Осталась одна строка, она пришла кортежем в списке."),
        changed(T["l5_05_t3"], difficulty="easy"),
        write("l5_05b_t3", "medium", "Задача выполнена", "Напишите функцию `complete(con, task_id)` для таблицы `tasks (id INTEGER PRIMARY KEY, title TEXT, done INTEGER)`: поставьте `done = 1` задаче с этим номером, сохраните и верните True. Если такой задачи нет, верните False.", 'def complete(con, task_id):\n    cur = con.execute("UPDATE tasks SET done = 1 WHERE id = ?", (task_id,))\n    con.commit()\n    return cur.rowcount > 0', ["import sqlite3\nc = sqlite3.connect(':memory:')\nc.execute('CREATE TABLE tasks (id INTEGER PRIMARY KEY, title TEXT, done INTEGER)')\nc.executemany('INSERT INTO tasks (title, done) VALUES (?, 0)', [('а',), ('б',)])\nassert complete(c, 2) is True\nassert complete(c, 9) is False\nassert c.execute('SELECT id, done FROM tasks').fetchall() == [(1, 0), (2, 1)]"], ["cur.rowcount подскажет, нашлась ли строка."]),
        practical("l5_05b_t4", "Склад", "Таблица `stock (name TEXT PRIMARY KEY, count INTEGER)`. Напишите функцию `sell(con, name, n)`: она уменьшает количество товара. Если товара нет или его меньше n, поднимите `ValueError` и ничего не меняйте. Если после продажи осталось 0, удалите строку. Верните остаток.",
                  'def sell(con, name, n):\n    row = con.execute("SELECT count FROM stock WHERE name = ?", (name,)).fetchone()\n    if row is None or row[0] < n:\n        raise ValueError("не хватает товара")\n    left = row[0] - n\n    with con:\n        if left == 0:\n            con.execute("DELETE FROM stock WHERE name = ?", (name,))\n        else:\n            con.execute("UPDATE stock SET count = ? WHERE name = ?", (left, name))\n    return left', ["import sqlite3\nc = sqlite3.connect(':memory:')\nc.execute('CREATE TABLE stock (name TEXT PRIMARY KEY, count INTEGER)')\nc.executemany('INSERT INTO stock VALUES (?, ?)', [('чай', 5), ('сок', 2)])\nassert sell(c, 'чай', 3) == 2\nassert sell(c, 'сок', 2) == 0\nassert c.execute('SELECT * FROM stock').fetchall() == [('чай', 2)]\nfor name, n in [('чай', 9), ('мёд', 1)]:\n    try:\n        sell(c, name, n)\n        assert False\n    except ValueError:\n        pass\nassert c.execute('SELECT * FROM stock').fetchall() == [('чай', 2)]"], ["Сначала узнайте остаток через SELECT и fetchone.", "None значит, что товара нет.", "Дальше выбор: DELETE или UPDATE."]),
    ],
    quiz=[Q["l5_05"][2], Q["l5_05"][3],
          q("Что показывает rowcount?", ["Число столбцов", "Сколько строк затронуто", "Номер строки"], 1, "Ноль значит, что ничего не нашлось."),
          q("Что стоит сделать перед DELETE?", ["SELECT с тем же условием", "Удалить базу", "Ничего"], 0, "Увидите, что именно исчезнет.")],
    sources=S["l5_05"],
))

L(lesson(
    "l5_05c", "SQL: посчитать по группам", 25,
    summary="COUNT, SUM, AVG и GROUP BY.",
    theory=r"""
    ## Одно число из многих строк
    ```
    SELECT COUNT(*), SUM(price), AVG(price), MAX(price) FROM goods
    ```
    - `COUNT(*)` сколько строк;
    - `SUM` сумма;
    - `AVG` среднее (average);
    - `MIN` и `MAX` наименьшее и наибольшее.
    В ответе будет одна строка.

    ## По категориям
    Сколько потратили на еду, а сколько на книги? В Python мы заводили словарь и складывали в цикле. В SQL это `GROUP BY`, «сгруппируй по»:
    ```
    SELECT category, SUM(price) FROM buys GROUP BY category
    ```
    Представьте чеки, которые раскладывают по кучкам: еда сюда, книги туда. Потом для каждой кучки считают сумму. В ответе одна строка на кучку.
    ```
    import sqlite3

    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE buys (category TEXT, price INTEGER)")
    con.executemany("INSERT INTO buys VALUES (?, ?)", [("еда", 100), ("книги", 500), ("еда", 50)])
    sql = "SELECT category, SUM(price) FROM buys GROUP BY category ORDER BY category"
    print(con.execute(sql).fetchall())
    ```
    Ответ `[('еда', 150), ('книги', 500)]`.

    ## Отбор готовых кучек
    Нужны только категории, где покупок больше одной. `WHERE` не подойдёт: он отбирает отдельные чеки, ещё до раскладки. Для кучек есть `HAVING`:
    ```
    SELECT category, COUNT(*) FROM buys GROUP BY category HAVING COUNT(*) > 1
    ```

    ## Имя для столбца
    `SUM(price) AS total` даёт столбцу имя, и его можно использовать дальше: `ORDER BY total DESC`.

    ## Порядок слов
    `SELECT`, `FROM`, `WHERE`, `GROUP BY`, `HAVING`, `ORDER BY`, `LIMIT`.

    ## Запомните
    - `GROUP BY` раскладывает по кучкам, `SUM` или `COUNT` считает внутри каждой.
    - `WHERE` отбирает строки, `HAVING` отбирает кучки.
    """,
    examples=[
        ex("Одной строкой", 'import sqlite3\n\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE marks (name TEXT, mark INTEGER)")\ncon.executemany("INSERT INTO marks VALUES (?, ?)", [("Аня", 5), ("Ян", 3), ("Аня", 4)])\nn, avg, top = con.execute("SELECT COUNT(*), AVG(mark), MAX(mark) FROM marks").fetchone()\nprint(n, avg, top)', ["Модуль.", "База.", "Оценки.", "Три строки.", "Одна строка с тремя числами, сразу распаковали.", "Количество, среднее и лучшая."], "3 4.0 5", "Функции SQL сами прошли по всем строкам."),
        ex("Средний балл каждого", 'import sqlite3\n\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE marks (name TEXT, mark INTEGER)")\ncon.executemany("INSERT INTO marks VALUES (?, ?)", [("Аня", 5), ("Ян", 3), ("Аня", 4), ("Ян", 4), ("Ли", 5)])\nsql = """SELECT name, AVG(mark) AS average FROM marks\nGROUP BY name HAVING COUNT(*) > 1 ORDER BY average DESC"""\nfor name, average in con.execute(sql):\n    print(name, average)', ["Модуль.", "База.", "Оценки.", "Пять строк.", "Длинный запрос удобно писать в тройных кавычках.", "У Ли одна оценка, HAVING её отсеет.", "Идём по кучкам.", "Показываем."], "Аня 4.5\nЯн 3.5", "Строка в тройных кавычках может занимать несколько строк."),
    ],
    note=note("GROUP BY", "GROUP BY собирает строки в группы и считает по каждой.",
              ["COUNT(*), SUM(x), AVG(x), MIN(x), MAX(x)", "GROUP BY category — по категориям.", "HAVING COUNT(*) > 1 — отбор групп.", "SUM(x) AS total — имя столбца."],
              "SELECT category, SUM(price) FROM buys GROUP BY category", 'import sqlite3\nc = sqlite3.connect(":memory:")\nc.execute("CREATE TABLE t (k TEXT, n INTEGER)")\nc.executemany("INSERT INTO t VALUES (?, ?)", [("a", 1), ("b", 5), ("a", 2)])\nprint(c.execute("SELECT k, SUM(n) FROM t GROUP BY k").fetchall())', "[('a', 3), ('b', 5)]", ["WHERE — до группировки, HAVING — после."]),
    tasks=[
        fill("l5_05c_t1", "easy", "Сумма по городам", "Допишите запрос.", 'import sqlite3\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE sales (city TEXT, sum INTEGER)")\ncon.executemany("INSERT INTO sales VALUES (?, ?)", [("Омск", 10), ("Тверь", 5), ("Омск", 7)])\nfor row in con.execute("SELECT city, ___(sum) FROM sales ___ BY city ORDER BY city"):\n    print(row)', 'import sqlite3\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE sales (city TEXT, sum INTEGER)")\ncon.executemany("INSERT INTO sales VALUES (?, ?)", [("Омск", 10), ("Тверь", 5), ("Омск", 7)])\nfor row in con.execute("SELECT city, SUM(sum) FROM sales GROUP BY city ORDER BY city"):\n    print(row)', [("", "('Омск', 17)\n('Тверь', 5)")], ["Функция сложения.", "Слово «группировать»."]),
        predict("l5_05c_t2", "easy", "Сколько в каждой", 'import sqlite3\nc = sqlite3.connect(":memory:")\nc.execute("CREATE TABLE pets (kind TEXT)")\nc.executemany("INSERT INTO pets VALUES (?)", [("кот",), ("пёс",), ("кот",)])\nprint(c.execute("SELECT kind, COUNT(*) FROM pets GROUP BY kind ORDER BY kind").fetchall())', "[('кот', 2), ('пёс', 1)]", ["По одной строке на каждый вид."], "Две строки «кот» собрались в одну группу."),
        write("l5_05c_t3", "easy", "Самое большое число", "Напишите в переменной `QUERY` запрос, который возвращает количество строк и наибольшую цену в таблице `goods (name, price)`.", 'QUERY = "SELECT COUNT(*), MAX(price) FROM goods"', ["import sqlite3\nd = sqlite3.connect(':memory:')\nd.execute('CREATE TABLE goods (name TEXT, price INTEGER)')\nd.executemany('INSERT INTO goods VALUES (?, ?)', [('a', 5), ('b', 9), ('c', 1)])\nassert d.execute(QUERY).fetchall() == [(3, 9)], d.execute(QUERY).fetchall()"], ["COUNT(*) и MAX(price) через запятую."]),
        T["l5_05_t2"],
        practical("l5_05c_t4", "Лучшие покупатели", "В таблице `orders (name TEXT, total INTEGER, paid INTEGER)` столбец paid равен 1, если заказ оплачен. Напишите функцию `top(con, n)`: список из n пар (имя, сумма оплаченных заказов), от большей суммы, а при равной сумме по имени.",
                  'def top(con, n):\n    sql = """SELECT name, SUM(total) AS s FROM orders\n    WHERE paid = 1 GROUP BY name ORDER BY s DESC, name LIMIT ?"""\n    return con.execute(sql, (n,)).fetchall()', ["import sqlite3\nc = sqlite3.connect(':memory:')\nc.execute('CREATE TABLE orders (name TEXT, total INTEGER, paid INTEGER)')\nc.executemany('INSERT INTO orders VALUES (?, ?, ?)', [('Ян', 100, 1), ('Аня', 60, 1), ('Аня', 40, 1), ('Ли', 900, 0), ('Ли', 5, 1)])\nassert top(c, 2) == [('Аня', 100), ('Ян', 100)], top(c, 2)\nassert top(c, 9)[-1] == ('Ли', 5)"], ["Неоплаченные отсеивает WHERE, до группировки.", "Сортировка по двум столбцам: ORDER BY s DESC, name"]),
    ],
    quiz=[Q["l5_05"][1],
          q("Что считает AVG?", ["Сумму", "Среднее", "Количество"], 1, "Average."),
          q("Сколько строк вернёт GROUP BY city, если городов три, а продаж сто?", ["100", "3", "1"], 1, "По одной на город."),
          q("Где отобрать только оплаченные заказы до подсчёта?", ["В HAVING", "В WHERE"], 1, "WHERE работает со строками до группировки.")],
    sources=S["l5_05"],
))

L(lesson(
    "l5_05d", "SQL: соединить две таблицы", 25,
    summary="JOIN: пользователи отдельно, заказы отдельно, а ответ вместе.",
    theory=r"""
    ## Почему таблиц две
    Аня сделала десять заказов. Если в каждой строке писать её имя, телефон и адрес, данные повторятся десять раз. Сменит телефон, придётся менять в десяти местах. Поэтому хранят раздельно:
    - `users`: номер и имя;
    - `orders`: сумма и **номер** пользователя, `user_id`.
    Как бирка в гардеробе: на вешалке только номер, а кто хозяин, записано в журнале.

    ## Соединяем
    ```
    SELECT users.name, orders.total
    FROM orders
    JOIN users ON orders.user_id = users.id
    ```
    `JOIN` значит «присоедини». После `ON` пишут, как найти пару: номер в заказе равен номеру пользователя. Имена столбцов пишут с таблицей через точку, чтобы не перепутать.
    ```
    import sqlite3

    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE users (id INTEGER, name TEXT)")
    con.execute("CREATE TABLE orders (user_id INTEGER, total INTEGER)")
    con.executemany("INSERT INTO users VALUES (?, ?)", [(1, "Аня"), (2, "Ян")])
    con.executemany("INSERT INTO orders VALUES (?, ?)", [(1, 100), (1, 50)])
    sql = "SELECT users.name, orders.total FROM orders JOIN users ON orders.user_id = users.id"
    print(con.execute(sql).fetchall())
    ```
    Ответ `[('Аня', 100), ('Аня', 50)]`.

    ## Короткие имена
    `FROM orders o JOIN users u` даёт таблицам прозвища, дальше пишут `u.name` и `o.total`.

    ## А где Ян?
    У него заказов нет, пары не нашлось, и в ответ он не попал. Если нужны **все** пользователи, берут `LEFT JOIN`: он сохраняет каждую строку левой таблицы, а где пары нет, ставит `NULL`.
    ```
    SELECT u.name, o.total FROM users u LEFT JOIN orders o ON o.user_id = u.id
    ```
    Теперь появится строка `('Ян', None)`. Добавьте `WHERE o.user_id IS NULL`, и останутся только те, у кого заказов нет.

    ## Вместе с группировкой
    Соединили, сгруппировали по пользователю, сложили: `GROUP BY u.id` и `SUM(o.total)`.

    ## Запомните
    - `JOIN ... ON` соединяет по совпадающему номеру.
    - `LEFT JOIN` сохраняет и тех, у кого пары нет.
    """,
    examples=[
        ex("Книги и авторы", 'import sqlite3\n\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE authors (id INTEGER, name TEXT)")\ncon.execute("CREATE TABLE books (title TEXT, author_id INTEGER)")\ncon.executemany("INSERT INTO authors VALUES (?, ?)", [(1, "Гоголь"), (2, "Чехов")])\ncon.executemany("INSERT INTO books VALUES (?, ?)", [("Нос", 1), ("Каштанка", 2), ("Вий", 1)])\nsql = """SELECT b.title, a.name FROM books b\nJOIN authors a ON b.author_id = a.id ORDER BY b.title"""\nfor title, name in con.execute(sql):\n    print(f"{title}, {name}")', ["Модуль.", "База.", "Авторы с номерами.", "Книги с номером автора.", "Два автора.", "Три книги.", "b и a это короткие имена таблиц.", "Как найти пару и порядок.", "Идём по ответу.", "Название и имя."], "Вий, Гоголь\nКаштанка, Чехов\nНос, Гоголь", "Имя автора записано один раз, а видно у каждой книги."),
        ex("Все, даже без заказов", 'import sqlite3\n\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE users (id INTEGER, name TEXT)")\ncon.execute("CREATE TABLE orders (user_id INTEGER, total INTEGER)")\ncon.executemany("INSERT INTO users VALUES (?, ?)", [(1, "Аня"), (2, "Ян")])\ncon.execute("INSERT INTO orders VALUES (1, 100)")\nsql = "SELECT u.name, COUNT(o.total) FROM users u LEFT JOIN orders o ON o.user_id = u.id GROUP BY u.id"\nprint(con.execute(sql).fetchall())', ["Модуль.", "База.", "Пользователи.", "Заказы.", "Двое.", "Заказ только у Ани.", "COUNT(o.total) не считает пустые значения.", "У Яна ноль."], "[('Аня', 1), ('Ян', 0)]", "С обычным JOIN Яна в ответе не было бы."),
    ],
    note=note("JOIN", "JOIN соединяет строки двух таблиц по совпадающему значению.",
              ["FROM orders o JOIN users u ON o.user_id = u.id", "LEFT JOIN оставляет строки без пары, вместо данных NULL.", "WHERE o.id IS NULL — те, у кого пары нет."],
              "SELECT u.name, o.total\nFROM users u JOIN orders o ON o.user_id = u.id", 'import sqlite3\nc = sqlite3.connect(":memory:")\nc.execute("CREATE TABLE a (id INTEGER, x TEXT)")\nc.execute("CREATE TABLE b (a_id INTEGER, y TEXT)")\nc.execute("INSERT INTO a VALUES (1, \'да\')")\nc.execute("INSERT INTO b VALUES (1, \'нет\')")\nprint(c.execute("SELECT a.x, b.y FROM a JOIN b ON b.a_id = a.id").fetchone())', "('да', 'нет')", ["Повторяющиеся данные держат в отдельной таблице."]),
    tasks=[
        fill("l5_05d_t1", "easy", "Кто хозяин", "Соедините питомцев с хозяевами.", 'import sqlite3\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE people (id INTEGER, name TEXT)")\ncon.execute("CREATE TABLE pets (pet TEXT, owner_id INTEGER)")\ncon.executemany("INSERT INTO people VALUES (?, ?)", [(1, "Аня"), (2, "Ян")])\ncon.executemany("INSERT INTO pets VALUES (?, ?)", [("Том", 2), ("Рекс", 1)])\nsql = "SELECT pets.pet, people.name FROM pets ___ people ___ pets.owner_id = people.id ORDER BY pets.pet"\nfor row in con.execute(sql):\n    print(*row)', 'import sqlite3\ncon = sqlite3.connect(":memory:")\ncon.execute("CREATE TABLE people (id INTEGER, name TEXT)")\ncon.execute("CREATE TABLE pets (pet TEXT, owner_id INTEGER)")\ncon.executemany("INSERT INTO people VALUES (?, ?)", [(1, "Аня"), (2, "Ян")])\ncon.executemany("INSERT INTO pets VALUES (?, ?)", [("Том", 2), ("Рекс", 1)])\nsql = "SELECT pets.pet, people.name FROM pets JOIN people ON pets.owner_id = people.id ORDER BY pets.pet"\nfor row in con.execute(sql):\n    print(*row)', [("", "Рекс Аня\nТом Ян")], ["«Присоединить» и «по условию»."]),
        predict("l5_05d_t2", "easy", "Есть ли пара", 'import sqlite3\nc = sqlite3.connect(":memory:")\nc.execute("CREATE TABLE a (id INTEGER, x TEXT)")\nc.execute("CREATE TABLE b (a_id INTEGER)")\nc.executemany("INSERT INTO a VALUES (?, ?)", [(1, "раз"), (2, "два"), (3, "три")])\nc.executemany("INSERT INTO b VALUES (?)", [(3,), (1,)])\nsql = "SELECT a.x FROM a JOIN b ON b.a_id = a.id ORDER BY a.id"\nprint([r[0] for r in c.execute(sql)])', "['раз', 'три']", ["Для какого id нет пары в таблице b?"], "Для номера 2 пары нет, и строка в ответ не попала."),
        write("l5_05d_t3", "easy", "Оценки с именами", "Таблицы `students (id, name)` и `marks (student_id, mark)`. Напишите `QUERY`: имя и оценка для каждой строки marks, по имени, затем по оценке.", 'QUERY = "SELECT s.name, m.mark FROM marks m JOIN students s ON m.student_id = s.id ORDER BY s.name, m.mark"', ["import sqlite3\nd = sqlite3.connect(':memory:')\nd.execute('CREATE TABLE students (id INTEGER, name TEXT)')\nd.execute('CREATE TABLE marks (student_id INTEGER, mark INTEGER)')\nd.executemany('INSERT INTO students VALUES (?, ?)', [(1, 'Ян'), (2, 'Аня')])\nd.executemany('INSERT INTO marks VALUES (?, ?)', [(1, 5), (2, 4), (1, 3)])\nassert d.execute(QUERY).fetchall() == [('Аня', 4), ('Ян', 3), ('Ян', 5)], d.execute(QUERY).fetchall()"], ["JOIN students ON marks.student_id = students.id"]),
        changed(T["l5_05_t4"], difficulty="medium"),
        T["l5_05_t5"],
    ],
    quiz=[q("Зачем данные делят на две таблицы?", ["Чтобы не повторять одно и то же", "Чтобы база была больше", "SQL не умеет хранить имена и числа вместе"], 0, "Телефон хранится и меняется в одном месте."),
          q("Что пишут после ON?", ["Название таблицы", "Как найти пару строк", "Порядок сортировки"], 1, "Обычно это равенство номеров."),
          q("Чем LEFT JOIN отличается от JOIN?", ["Он быстрее", "Оставляет строки без пары", "Соединяет слева направо"], 1, "Вместо данных пары придёт NULL."),
          q("Что придёт в Python вместо NULL?", ["0", "None", "\"NULL\""], 1, "Пустое значение.")],
    sources=S["l5_05"],
))
