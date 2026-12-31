from course_lib import *

LEVEL = {
    "id": 5,
    "title": "Практический Python",
    "description": "То, с чем программист работает каждый день: запросы к сайтам, базы данных, Git, установка библиотек, тесты и поиск ошибок.",
    "lessons": [],
}
L = LEVEL["lessons"]

L.append(lesson(
    "l5_01", "JSON", 20,
    summary="Формат обмена данными: json.dumps, json.loads, файлы JSON.",
    theory="""
    ## Что такое JSON
    **JSON** (JavaScript Object Notation) — текстовый формат обмена данными. Его используют почти все веб-API, конфигурационные файлы, мобильные приложения.
    ```
    {
      "name": "Аня",
      "age": 20,
      "skills": ["Python", "SQL"],
      "student": true,
      "address": null
    }
    ```

    ## Соответствие типов
    - объект `{}` ↔ `dict`
    - массив `[]` ↔ `list`
    - строка ↔ `str` (только **двойные** кавычки!)
    - число ↔ `int` / `float`
    - `true`/`false` ↔ `True`/`False`
    - `null` ↔ `None`

    ## Модуль json
    - `json.dumps(obj)` — Python → строка JSON.
    - `json.loads(text)` — строка JSON → Python.
    - `json.dump(obj, f)` / `json.load(f)` — то же для файлов.
    - `ensure_ascii=False` — чтобы русские буквы не превращались в `\\u0410`.
    - `indent=2` — красивый многострочный вывод.

    ## Частые ошибки новичков
    ! Одинарные кавычки в JSON: `{'a': 1}` — это не JSON, `json.loads` выдаст JSONDecodeError.
    ! Запятая после последнего элемента — в JSON запрещена.
    ! Путать dumps/loads: s в конце — «string» (работа со строкой).
    ! Пытаться сохранить в JSON множество или объект своего класса — TypeError. Преобразуйте в list/dict.
    """,
    examples=[
        ex("Python ↔ JSON",
           """
           import json
           user = {"name": "Аня", "age": 20, "active": True, "tags": ["python"]}
           text = json.dumps(user, ensure_ascii=False)
           print(text)
           back = json.loads(text)
           print(back["tags"][0], type(back))
           """,
           ["Подключаем модуль.", "Словарь Python.", "Превращаем в строку JSON.", "Видим JSON: true вместо True.", "Обратно в Python.", "Работаем как со словарём."],
           """
           {"name": "Аня", "age": 20, "active": true, "tags": ["python"]}
           python <class 'dict'>
           """,
           "dumps заменил True на true и одинарные кавычки на двойные; loads вернул обычный словарь."),
        ex("Сохранение в файл",
           """
           import json
           settings = {"theme": "dark", "goal_minutes": 30}
           with open("settings.json", "w", encoding="utf-8") as f:
               json.dump(settings, f, indent=2)
           with open("settings.json", encoding="utf-8") as f:
               print(json.load(f)["goal_minutes"])
           """,
           ["Модуль json.", "Настройки.", "Открываем файл.", "Записываем с отступами.", "Читаем файл…", "…и берём значение."],
           "30",
           "json.dump/json.load работают с файлами напрямую."),
    ],
    note=note(
        "JSON",
        "JSON — текстовый формат обмена данными, похожий на словари и списки Python.",
        ["import json.",
         "json.dumps(obj, ensure_ascii=False, indent=2) → строка.",
         "json.loads(строка) → объект Python.",
         "json.dump(obj, f) / json.load(f) — файлы.",
         "true/false/null ↔ True/False/None."],
        "json.loads(text)\njson.dumps(obj, ensure_ascii=False)",
        """
        import json
        data = json.loads('{"a": [1, 2], "ok": true}')
        print(data["a"][1], data["ok"])
        """,
        "2 True",
        ["В JSON только двойные кавычки.", "Множества и свои классы — не сериализуются."]),
    tasks=[
        task("l5_01_t1", "easy", "write", "Разбор JSON",
             'Прочитайте строку JSON вида `{"name": "...", "age": N}` и выведите `ИМЯ — N лет`.',
             'import json\nd = json.loads(input())\nprint(f"{d[\'name\']} — {d[\'age\']} лет")',
             [io('{"name": "Аня", "age": 20}', "Аня — 20 лет"), io('{"age": 5, "name": "Ли"}', "Ли — 5 лет", hidden=True)], ["json.loads(input())"]),
        task("l5_01_t2", "easy", "write", "В JSON",
             "Прочитайте слова через пробел и выведите JSON-объект `{\"words\": [...], \"count\": N}` (русские буквы без экранирования).",
             'import json\nw = input().split()\nprint(json.dumps({"words": w, "count": len(w)}, ensure_ascii=False))',
             [io("кот пёс", '{"words": ["кот", "пёс"], "count": 2}'), io("a", '{"words": ["a"], "count": 1}', hidden=True)], ["ensure_ascii=False"]),
        task("l5_01_t3", "medium", "fix", "Это не JSON",
             "Программа падает с JSONDecodeError. Исправьте строку данных, чтобы был выведен `3`.",
             'import json\ndata = \'{"items": [1, 2, 3]}\'\nprint(len(json.loads(data)["items"]))',
             [io("", "3")], ["В JSON строки и ключи — только в двойных кавычках.", "Лишняя запятая в конце массива тоже запрещена."],
             starter="import json\ndata = \"{'items': [1, 2, 3,]}\"\nprint(len(json.loads(data)['items']))"),
        task("l5_01_t4", "medium", "write", "Ответ API",
             """
             Функция `top_city(text)` принимает JSON вида `{"cities": [{"name": "...", "population": N}, ...]}` и возвращает название самого большого города.
             """,
             'import json\n\ndef top_city(text):\n    cities = json.loads(text)["cities"]\n    return max(cities, key=lambda c: c["population"])["name"]',
             [asrt('assert top_city(\'{"cities": [{"name": "Казань", "population": 1300000}, {"name": "Москва", "population": 13000000}]}\') == "Москва"'),
              asrt('assert top_city(\'{"cities": [{"name": "А", "population": 1}]}\') == "А"', hidden=True)],
             ["json.loads → словарь; cities — список словарей.", "max(..., key=lambda c: c[\"population\"])"]),
        task("l5_01_t5", "hard", "practical", "Хранилище заметок",
             """
             Напишите функции для заметок в файле `notes.json`:
             - `load()` — возвращает список заметок; если файла нет или он повреждён — пустой список;
             - `save(notes)` — сохраняет список в JSON (ensure_ascii=False);
             - `add(text)` — добавляет заметку `{"id": N, "text": text}` с id на 1 больше максимального (первая — 1) и возвращает её id.
             """,
             'import json\n\nFILE = "notes.json"\n\ndef load():\n    try:\n        with open(FILE, encoding="utf-8") as f:\n            return json.load(f)\n    except (FileNotFoundError, json.JSONDecodeError):\n        return []\n\ndef save(notes):\n    with open(FILE, "w", encoding="utf-8") as f:\n        json.dump(notes, f, ensure_ascii=False)\n\ndef add(text):\n    notes = load()\n    new_id = max((n["id"] for n in notes), default=0) + 1\n    notes.append({"id": new_id, "text": text})\n    save(notes)\n    return new_id',
             [asrt("import os\nif os.path.exists('notes.json'):\n    os.remove('notes.json')\nassert load() == []\nassert add('Купить тетрадь') == 1\nassert add('Переписать конспект') == 2\nassert [n['text'] for n in load()] == ['Купить тетрадь', 'Переписать конспект']"),
              asrt("open('notes.json', 'w').write('{битый')\nassert load() == []", hidden=True)],
             ["Ловите FileNotFoundError и json.JSONDecodeError.", "max(..., default=0) — для пустого списка."]),
    ],
    quiz=[
        q("Как в JSON записывается None?", ["None", "null", "nil"], 1, "null ↔ None."),
        q("Что делает json.loads?", ["Python → JSON-строка", "JSON-строка → Python", "Загружает файл из сети"], 1, "loads — load string."),
        q("Какая строка — корректный JSON?", ["{'a': 1}", '{"a": 1}', '{"a": 1,}'], 1, "Двойные кавычки и без лишней запятой."),
        qt("Что выведет код?", "true", "dumps превращает True в true.", code="import json\nprint(json.dumps(True))"),
    ],
    sources=[docs("json — JSON encoder and decoder", "library/json.html"), src("JSON.org", "https://www.json.org/json-ru.html")],
))

L.append(lesson(
    "l5_02", "HTTP-запросы", 25,
    summary="Как устроен веб: запрос, ответ, методы, коды статуса, urllib.",
    theory="""
    ## Что такое HTTP
    **HTTP** — протокол, по которому браузеры и программы общаются с серверами. Клиент отправляет **запрос**, сервер возвращает **ответ**.

    ## Из чего состоит запрос
    - **URL** — адрес: `https://api.github.com/users/python`.
    - **Метод**: `GET` — получить, `POST` — создать, `PUT`/`PATCH` — изменить, `DELETE` — удалить.
    - **Заголовки** (headers): тип данных, авторизация, язык.
    - **Тело** (body) — данные для POST/PUT, часто в JSON.

    ## Ответ
    - **Код статуса**: `200` OK, `201` создано, `400` неверный запрос, `401` нужна авторизация, `403` запрещено, `404` не найдено, `429` слишком много запросов, `500` ошибка сервера.
    - Заголовки и тело (HTML, JSON, картинка…).

    ## Части URL
    `https://example.com:443/search?q=python&page=2`
    - схема `https`, хост `example.com`, путь `/search`, параметры запроса `q=python&page=2`.
    `urllib.parse` помогает собирать и разбирать URL: `urlencode`, `urlparse`, `parse_qs`.

    ## Запрос из Python (стандартная библиотека)
    ```
    from urllib.request import urlopen
    import json
    with urlopen("https://api.github.com/repos/python/cpython", timeout=10) as r:
        data = json.loads(r.read().decode("utf-8"))
    print(data["stargazers_count"])
    ```
    Популярная внешняя библиотека — `requests`: `requests.get(url, timeout=10).json()`.

    ## Важно
    - Всегда указывайте **timeout** — иначе программа может зависнуть.
    - Сеть ненадёжна: обрабатывайте `URLError`, `HTTPError`, `TimeoutError`.
    - Не храните пароли и токены в коде.

    ## Частые ошибки новичков
    ! Не проверять код ответа и пытаться разобрать HTML-страницу ошибки как JSON.
    ! Вставлять параметры в URL вручную без кодирования — пробелы и русские буквы ломают адрес. Используйте `urlencode`.
    """,
    examples=[
        ex("Сборка URL",
           """
           from urllib.parse import urlencode, urlparse, parse_qs
           params = {"q": "python учебник", "page": 2}
           url = "https://example.com/search?" + urlencode(params)
           print(url)
           parts = urlparse(url)
           print(parts.netloc, parts.path, parse_qs(parts.query)["page"])
           """,
           ["Инструменты для URL.", "Параметры запроса.", "Кодируем их в строку запроса.", "Видим закодированный адрес.", "Разбираем URL на части.", "Хост, путь и параметр page."],
           """
           https://example.com/search?q=python+%D1%83%D1%87%D0%B5%D0%B1%D0%BD%D0%B8%D0%BA&page=2
           example.com /search ['2']
           """,
           "urlencode заменил пробел на + и закодировал русские буквы. parse_qs возвращает списки значений."),
        ex("Настоящий GET-запрос (нужен интернет)",
           """
           from urllib.request import urlopen, Request
           import json
           req = Request("https://api.github.com/repos/python/cpython", headers={"User-Agent": "PythonAcademy"})
           with urlopen(req, timeout=10) as r:
               print(r.status)
               data = json.loads(r.read().decode("utf-8"))
           print(data["full_name"])
           """,
           ["Функции для запросов.", "Разбор JSON.", "Запрос с заголовком User-Agent (GitHub его требует).", "Отправляем запрос с тайм-аутом.", "Код статуса.", "Читаем и разбираем тело.", "Поле ответа."],
           """
           200
           python/cpython
           """,
           "Запустите этот пример в редакторе при подключённом интернете — он обращается к реальному GitHub API."),
    ],
    note=note(
        "HTTP",
        "HTTP — протокол запросов и ответов между клиентом и сервером.",
        ["Методы: GET, POST, PUT/PATCH, DELETE.",
         "Коды: 2xx — успех, 4xx — ошибка клиента, 5xx — ошибка сервера.",
         "URL: схема://хост/путь?параметры.",
         "urlencode — кодирование параметров.",
         "Всегда указывайте timeout."],
        'urlopen(url, timeout=10)\nrequests.get(url, timeout=10)',
        """
        from urllib.parse import urlencode
        print(urlencode({"city": "Moscow", "days": 3}))
        """,
        "city=Moscow&days=3",
        ["404 — не найдено, 500 — сбой сервера.", "Не храните токены в коде."]),
    tasks=[
        task("l5_02_t1", "easy", "write", "Категория статуса",
             "Напишите функцию `status_kind(code)`: 200–299 → `успех`, 300–399 → `перенаправление`, 400–499 → `ошибка клиента`, 500–599 → `ошибка сервера`, иначе `неизвестно`.",
             'def status_kind(code):\n    if 200 <= code < 300:\n        return "успех"\n    if 300 <= code < 400:\n        return "перенаправление"\n    if 400 <= code < 500:\n        return "ошибка клиента"\n    if 500 <= code < 600:\n        return "ошибка сервера"\n    return "неизвестно"',
             [asrt("assert status_kind(200) == 'успех' and status_kind(201) == 'успех'"), asrt("assert status_kind(404) == 'ошибка клиента'"), asrt("assert status_kind(503) == 'ошибка сервера' and status_kind(301) == 'перенаправление'"), asrt("assert status_kind(99) == 'неизвестно'", hidden=True)],
             ["Цепочка сравнений 200 <= code < 300."]),
        task("l5_02_t2", "medium", "write", "Конструктор URL",
             "Напишите функцию `build_url(base, path, params)`, возвращающую URL: base + path + `?` + закодированные параметры (если params пуст — без `?`).",
             'from urllib.parse import urlencode\n\ndef build_url(base, path, params):\n    url = base.rstrip("/") + "/" + path.lstrip("/")\n    if params:\n        url += "?" + urlencode(params)\n    return url',
             [asrt("assert build_url('https://api.site.ru', '/users', {'page': 2}) == 'https://api.site.ru/users?page=2'"),
              asrt("assert build_url('https://a.ru/', 'x', {}) == 'https://a.ru/x'"),
              asrt("assert build_url('https://a.ru', 'q', {'s': 'кот пёс'}) == 'https://a.ru/q?s=%D0%BA%D0%BE%D1%82+%D0%BF%D1%91%D1%81'", hidden=True)],
             ["urlencode(params)", "Аккуратно со слэшами: rstrip/lstrip."]),
        task("l5_02_t3", "medium", "write", "Разбор параметров",
             "Прочитайте URL и выведите все параметры запроса в формате `ключ=значение`, по одному на строку, в порядке появления. Используйте urlparse и parse_qsl.",
             "from urllib.parse import urlparse, parse_qsl\nfor k, v in parse_qsl(urlparse(input()).query):\n    print(f\"{k}={v}\")",
             [io("https://x.ru/s?q=python&page=3", "q=python\npage=3"), io("https://x.ru/a?name=%D0%90%D0%BD%D1%8F", "name=Аня"), io("https://x.ru/", "", hidden=True)],
             ["parse_qsl возвращает список пар и декодирует значения."]),
        task("l5_02_t4", "medium", "fix", "Запрос без тайм-аута и проверки",
             """
             Функция `fetch_json(opener, url)` получает функцию `opener(url, timeout)` (имитация urlopen) и должна: передавать timeout=10, проверять `response.status == 200` (иначе ValueError) и возвращать разобранный JSON. Исправьте.
             """,
             "import json\n\ndef fetch_json(opener, url):\n    response = opener(url, timeout=10)\n    if response.status != 200:\n        raise ValueError(f'HTTP {response.status}')\n    return json.loads(response.body)",
             [asrt("class R:\n    def __init__(self, s, b): self.status, self.body = s, b\ncalls = []\ndef op(url, timeout=None):\n    calls.append(timeout)\n    return R(200, '{\"ok\": true}')\nassert fetch_json(op, 'u') == {'ok': True}\nassert calls == [10], 'timeout=10 обязателен'"),
              asrt("class R:\n    def __init__(self, s, b): self.status, self.body = s, b\ntry:\n    fetch_json(lambda url, timeout=None: R(404, 'Not found'), 'u')\n    assert False, 'Нужен ValueError при статусе не 200'\nexcept ValueError:\n    pass")],
             ["opener(url, timeout=10)", "Проверьте response.status перед json.loads."],
             starter="import json\n\ndef fetch_json(opener, url):\n    response = opener(url)\n    return json.loads(response.body)"),
        task("l5_02_t5", "hard", "practical", "Безопасный GET с повторами",
             """
             Напишите функцию `get_with_retry(opener, url, attempts=3)`. opener(url, timeout) может бросать `TimeoutError` или `ConnectionError`. Делайте до attempts попыток; при успехе возвращайте результат, после всех неудач возвращайте `None`. Другие исключения не перехватывайте.
             """,
             "def get_with_retry(opener, url, attempts=3):\n    for _ in range(attempts):\n        try:\n            return opener(url, timeout=10)\n        except (TimeoutError, ConnectionError):\n            continue\n    return None",
             [asrt("n = {'c': 0}\ndef op(url, timeout):\n    n['c'] += 1\n    if n['c'] < 3:\n        raise TimeoutError\n    return 'данные'\nassert get_with_retry(op, 'u') == 'данные' and n['c'] == 3"),
              asrt("def bad(url, timeout):\n    raise ConnectionError\nassert get_with_retry(bad, 'u', attempts=2) is None"),
              asrt("def boom(url, timeout):\n    raise KeyError('x')\ntry:\n    get_with_retry(boom, 'u')\n    assert False\nexcept KeyError:\n    pass", hidden=True)],
             ["except (TimeoutError, ConnectionError):", "return внутри try при успехе."]),
    ],
    quiz=[
        q("Какой метод HTTP используется для получения данных?", ["POST", "GET", "DELETE"], 1, "GET — получить ресурс."),
        q("Что означает код 404?", ["Успех", "Не найдено", "Ошибка сервера"], 1, "404 Not Found."),
        q("Зачем указывать timeout?", ["Ускорить запрос", "Чтобы программа не зависла при проблемах сети", "Это требование Python"], 1, "Без тайм-аута запрос может ждать бесконечно."),
        q("Что такое ?q=python&page=2 в URL?", ["Путь", "Параметры запроса", "Хост"], 1, "Query string — параметры."),
    ],
    sources=[docs("urllib.request", "library/urllib.request.html"), docs("urllib.parse", "library/urllib.parse.html"), src("MDN: HTTP response status codes", "https://developer.mozilla.org/ru/docs/Web/HTTP/Status", "CC-BY-SA 2.5, Mozilla Contributors")],
))
L[-1]["examples"][1]["noRun"] = True

L.append(lesson(
    "l5_03", "REST API", 20,
    summary="Ресурсы, эндпоинты, CRUD и правила проектирования API.",
    theory="""
    ## Что такое API
    **API** (Application Programming Interface) — способ, которым одна программа предоставляет свои возможности другой. Веб-API работает через HTTP.

    ## REST
    **REST** — популярный стиль проектирования веб-API:
    - Всё — **ресурсы** с адресами: `/users`, `/users/42`, `/users/42/orders`.
    - Действие определяется **методом HTTP**, а не адресом.
    - Данные передаются обычно в **JSON**.
    - Сервер не хранит состояние клиента между запросами (stateless): каждый запрос самодостаточен.

    ## CRUD через HTTP
    - **C**reate — `POST /tasks` → 201 Created
    - **R**ead — `GET /tasks`, `GET /tasks/5` → 200 OK
    - **U**pdate — `PUT /tasks/5` (целиком) или `PATCH /tasks/5` (частично)
    - **D**elete — `DELETE /tasks/5` → 204 No Content

    ## Хорошие правила
    - Существительные во множественном числе: `/tasks`, а не `/getTasks`.
    - Фильтры и пагинация — параметрами: `/tasks?done=true&page=2`.
    - Понятные коды ошибок: 400 — неверные данные, 404 — нет ресурса, 401/403 — нет доступа.
    - Версия в адресе: `/api/v1/...`.

    ## Аутентификация
    Обычно токен в заголовке: `Authorization: Bearer <токен>`. Токены **нельзя** хранить в коде, который публикуется (в том числе в мобильном приложении) — их держат на сервере или в переменных окружения.

    ## Документация
    Хорошие API описаны в документации (часто OpenAPI/Swagger): список эндпоинтов, параметры, примеры ответов, лимиты запросов.

    ## Частые ошибки новичков
    ! Глаголы в адресах: `/deleteUser?id=5` вместо `DELETE /users/5`.
    ! Возвращать 200 с текстом «ошибка» вместо правильного кода статуса.
    """,
    examples=[
        ex("Маршрутизация запросов",
           """
           def route(method, path):
               parts = path.strip("/").split("/")
               if parts[0] != "tasks":
                   return 404
               if method == "GET":
                   return 200
               if method == "POST" and len(parts) == 1:
                   return 201
               if method == "DELETE" and len(parts) == 2:
                   return 204
               return 405

           print(route("GET", "/tasks"), route("POST", "/tasks"), route("DELETE", "/tasks/3"), route("GET", "/users"))
           """,
           ["Функция определяет код ответа.", "Разбиваем путь на части.", "Неизвестный ресурс…", "…404.", "Чтение…", "…200.", "Создание в коллекции…", "…201.", "Удаление конкретной задачи…", "…204.", "Метод не поддерживается.", "Проверяем разные запросы."],
           "200 201 204 404",
           "Так упрощённо работает маршрутизатор веб-фреймворка: метод + путь → обработчик и код ответа."),
        ex("Запрос к реальному REST API GitHub (нужен интернет)",
           """
           from urllib.request import urlopen, Request
           import json
           url = "https://api.github.com/search/repositories?q=language:python&sort=stars&per_page=3"
           req = Request(url, headers={"User-Agent": "PythonAcademy", "Accept": "application/vnd.github+json"})
           with urlopen(req, timeout=10) as r:
               items = json.loads(r.read().decode())["items"]
           for repo in items:
               print(repo["full_name"])
           """,
           ["Функции запросов.", "JSON.", "Эндпоинт поиска репозиториев с параметрами.", "Заголовки: клиент и формат.", "GET-запрос.", "Список найденных репозиториев.", "Перебираем…", "…выводим названия."],
           """
           (названия трёх самых популярных Python-репозиториев)
           """,
           "Это настоящий эндпоинт GitHub REST API. Без токена действует лимит 60 запросов в час."),
    ],
    note=note(
        "REST API",
        "REST — стиль веб-API, где ресурсы имеют адреса, а действия задаются методами HTTP.",
        ["Ресурсы — существительные: /tasks, /tasks/5.",
         "POST — создать (201), GET — прочитать (200).",
         "PUT/PATCH — изменить, DELETE — удалить (204).",
         "Фильтры — параметры: ?done=true.",
         "Токен — в заголовке Authorization, не в коде."],
        "МЕТОД /ресурс/id?параметры",
        """
        endpoints = {("GET", "/tasks"): "список", ("POST", "/tasks"): "создать"}
        print(endpoints[("POST", "/tasks")])
        """,
        "создать",
        ["Не используйте глаголы в адресах.", "Возвращайте правильные коды статуса."]),
    tasks=[
        predict("l5_03_t1", "easy", "CRUD", "crud = {'POST': 'C', 'GET': 'R', 'PUT': 'U', 'DELETE': 'D'}\nprint(''.join(crud[m] for m in ['GET', 'POST', 'DELETE']))", "RCD",
                ["Сопоставьте методы буквам CRUD."], "GET → R, POST → C, DELETE → D."),
        task("l5_03_t2", "medium", "write", "Разбор эндпоинта",
             "Напишите функцию `parse_endpoint(path)`, возвращающую кортеж (ресурс, id): `/users/42` → `('users', 42)`, `/users` → `('users', None)`. id — число.",
             'def parse_endpoint(path):\n    parts = path.strip("/").split("/")\n    resource = parts[0]\n    item_id = int(parts[1]) if len(parts) > 1 else None\n    return resource, item_id',
             [asrt("assert parse_endpoint('/users/42') == ('users', 42)"), asrt("assert parse_endpoint('/tasks') == ('tasks', None)"), asrt("assert parse_endpoint('/orders/7/') == ('orders', 7)", hidden=True)],
             ["strip(\"/\").split(\"/\")"]),
        task("l5_03_t3", "medium", "write", "Хранилище задач (CRUD)",
             """
             Класс `TaskAPI` имитирует REST API в памяти. Метод `handle(method, path, body=None)` возвращает кортеж (код, данные):
             - `POST /tasks` с body `{"title": ...}` → (201, задача с новым id, начиная с 1, и `"done": False`);
             - `GET /tasks` → (200, список задач);
             - `GET /tasks/ID` → (200, задача) или (404, None);
             - `DELETE /tasks/ID` → (204, None) или (404, None).
             """,
             'class TaskAPI:\n    def __init__(self):\n        self.tasks = {}\n        self.next_id = 1\n    def handle(self, method, path, body=None):\n        parts = path.strip("/").split("/")\n        if parts[0] != "tasks":\n            return 404, None\n        if len(parts) == 1:\n            if method == "GET":\n                return 200, list(self.tasks.values())\n            if method == "POST":\n                task = {"id": self.next_id, "title": body["title"], "done": False}\n                self.tasks[self.next_id] = task\n                self.next_id += 1\n                return 201, task\n            return 405, None\n        tid = int(parts[1])\n        if tid not in self.tasks:\n            return 404, None\n        if method == "GET":\n            return 200, self.tasks[tid]\n        if method == "DELETE":\n            del self.tasks[tid]\n            return 204, None\n        return 405, None',
             [asrt("api = TaskAPI()\ncode, t = api.handle('POST', '/tasks', {'title': 'Урок'})\nassert code == 201 and t == {'id': 1, 'title': 'Урок', 'done': False}\napi.handle('POST', '/tasks', {'title': 'Тест'})\ncode, items = api.handle('GET', '/tasks')\nassert code == 200 and len(items) == 2"),
              asrt("api = TaskAPI()\napi.handle('POST', '/tasks', {'title': 'A'})\nassert api.handle('GET', '/tasks/1')[0] == 200\nassert api.handle('DELETE', '/tasks/1') == (204, None)\nassert api.handle('GET', '/tasks/1') == (404, None)\nassert api.handle('DELETE', '/tasks/9') == (404, None)")],
             ["Храните задачи в словаре id → задача.", "Разберите путь на части."]),
        task("l5_03_t4", "medium", "fix", "Глаголы в адресах",
             "Функция `endpoint_for(action, task_id)` возвращает пару (метод, путь) для действий `list`, `create`, `delete`. Сейчас адреса нарушают REST. Исправьте: list → (`GET`, `/tasks`), create → (`POST`, `/tasks`), delete → (`DELETE`, `/tasks/ID`).",
             'def endpoint_for(action, task_id=None):\n    if action == "list":\n        return ("GET", "/tasks")\n    if action == "create":\n        return ("POST", "/tasks")\n    if action == "delete":\n        return ("DELETE", f"/tasks/{task_id}")',
             [asrt("assert endpoint_for('list') == ('GET', '/tasks')\nassert endpoint_for('create') == ('POST', '/tasks')\nassert endpoint_for('delete', 5) == ('DELETE', '/tasks/5')")],
             ["Действие — в методе, ресурс — в пути."],
             starter='def endpoint_for(action, task_id=None):\n    if action == "list":\n        return ("GET", "/getTasks")\n    if action == "create":\n        return ("GET", "/createTask")\n    if action == "delete":\n        return ("GET", f"/deleteTask?id={task_id}")'),
        task("l5_03_t5", "hard", "practical", "Пагинация",
             """
             Напишите функцию `paginate(items, page, per_page)`, возвращающую словарь как в настоящем API:
             `{"page": page, "per_page": per_page, "total": N, "pages": число_страниц, "items": элементы_страницы}`.
             Страницы нумеруются с 1. Если page вне диапазона — items пустой. pages для пустого списка — 0.
             """,
             'import math\n\ndef paginate(items, page, per_page):\n    total = len(items)\n    start = (page - 1) * per_page\n    chunk = items[start:start + per_page] if page >= 1 else []\n    return {"page": page, "per_page": per_page, "total": total, "pages": math.ceil(total / per_page), "items": chunk}',
             [asrt("r = paginate(list(range(1, 11)), 2, 3)\nassert r == {'page': 2, 'per_page': 3, 'total': 10, 'pages': 4, 'items': [4, 5, 6]}, r"),
              asrt("assert paginate(list(range(5)), 3, 2)['items'] == [4]"), asrt("assert paginate([], 1, 10) == {'page': 1, 'per_page': 10, 'total': 0, 'pages': 0, 'items': []}"),
              asrt("assert paginate([1, 2], 5, 2)['items'] == []", hidden=True)],
             ["Начало страницы: (page - 1) * per_page.", "Число страниц: math.ceil(total / per_page)."]),
    ],
    quiz=[
        q("Какой адрес соответствует REST?", ["/getUsers", "/users", "/user_list_all"], 1, "Ресурс — существительное, действие — метод."),
        q("Какой код вернуть при успешном создании ресурса?", ["200", "201", "204"], 1, "201 Created."),
        q("Где передают токен доступа?", ["В адресе URL", "В заголовке Authorization", "В имени ресурса"], 1, "Authorization: Bearer <токен>."),
        q("Что значит stateless в REST?", ["Сервер не хранит данные", "Каждый запрос самодостаточен", "API без базы данных"], 1, "Сервер не помнит состояние клиента между запросами."),
    ],
    sources=[src("GitHub REST API documentation", "https://docs.github.com/en/rest", "© GitHub, документация CC-BY 4.0"), src("MDN: HTTP request methods", "https://developer.mozilla.org/ru/docs/Web/HTTP/Methods", "CC-BY-SA 2.5, Mozilla Contributors")],
))
L[-1]["examples"][1]["noRun"] = True

L.append(lesson(
    "l5_04", "Базы данных и SQLite", 20,
    summary="Зачем нужны базы данных, таблицы и модуль sqlite3.",
    theory="""
    ## Зачем нужна база данных
    Файлы JSON удобны для небольших данных. Но когда записей тысячи и нужно быстро искать, фильтровать, связывать таблицы и не терять данные при сбоях — используют **базы данных (БД)**.

    ## Реляционная БД
    Данные хранятся в **таблицах**: строки — записи, столбцы — поля с типами.
    ```
    users
    | id | name | age |
    |----|------|-----|
    | 1  | Аня  | 20  |
    ```
    Таблицы связываются через ключи: `orders.user_id → users.id`.

    ## SQLite
    **SQLite** — встроенная БД в одном файле, без отдельного сервера. Модуль `sqlite3` есть в стандартной библиотеке. SQLite работает в каждом Android-телефоне — даже это приложение хранит ваш прогресс в SQLite (через библиотеку Room).

    ## Работа из Python
    ```
    import sqlite3
    conn = sqlite3.connect("app.db")    # или ":memory:" — БД в памяти
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, age INTEGER)")
    cur.execute("INSERT INTO users (name, age) VALUES (?, ?)", ("Аня", 20))
    conn.commit()                        # сохранить изменения
    print(cur.execute("SELECT * FROM users").fetchall())
    conn.close()
    ```

    ## Параметры запросов — защита от SQL-инъекций
    **Никогда** не вставляйте данные пользователя в SQL через f-строки. Используйте `?`:
    `cur.execute("SELECT * FROM users WHERE name = ?", (name,))`.

    ## Контекстный менеджер
    `with conn:` автоматически делает commit или rollback при ошибке.

    ## Частые ошибки новичков
    ! Забыть `conn.commit()` — изменения не сохранятся.
    ! Склеивать SQL из строк — уязвимость SQL-инъекции.
    ! `(name)` вместо `(name,)` — параметры передаются кортежем.
    """,
    examples=[
        ex("Таблица в памяти",
           """
           import sqlite3
           conn = sqlite3.connect(":memory:")
           conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, age INTEGER)")
           conn.executemany("INSERT INTO users (name, age) VALUES (?, ?)", [("Аня", 20), ("Ян", 31)])
           conn.commit()
           for row in conn.execute("SELECT id, name, age FROM users"):
               print(row)
           """,
           ["Модуль SQLite.", "БД в оперативной памяти.", "Создаём таблицу.", "Вставляем две строки с параметрами.", "Сохраняем.", "Читаем все строки…", "…каждая — кортеж."],
           """
           (1, 'Аня', 20)
           (2, 'Ян', 31)
           """,
           "INTEGER PRIMARY KEY автоматически нумерует записи. Каждая строка результата — кортеж."),
        ex("Безопасный поиск",
           """
           import sqlite3
           conn = sqlite3.connect(":memory:")
           conn.execute("CREATE TABLE users (name TEXT, age INTEGER)")
           conn.execute("INSERT INTO users VALUES ('Аня', 20)")
           name = "Аня' OR '1'='1"
           print(conn.execute("SELECT * FROM users WHERE name = ?", (name,)).fetchall())
           """,
           ["Модуль.", "БД в памяти.", "Таблица.", "Одна запись.", "Злонамеренный ввод.", "Параметр ? передаёт строку целиком как значение."],
           "[]",
           "С параметром ? Python ищет пользователя с буквальным именем «Аня' OR '1'='1» и не находит. Если бы мы склеили строку, условие стало бы всегда истинным."),
    ],
    note=note(
        "SQLite и sqlite3",
        "SQLite — встроенная реляционная база данных в одном файле; sqlite3 — модуль Python для работы с ней.",
        ["conn = sqlite3.connect(\"file.db\").",
         "conn.execute(SQL, параметры).",
         "Параметры — через ?, кортежем: (x,).",
         "conn.commit() — сохранить.",
         "fetchall(), fetchone() — результаты."],
        """
        import sqlite3
        conn = sqlite3.connect("app.db")
        conn.execute("INSERT INTO t VALUES (?)", (x,))
        conn.commit()
        """,
        """
        import sqlite3
        c = sqlite3.connect(":memory:")
        c.execute("CREATE TABLE t (x INTEGER)")
        c.execute("INSERT INTO t VALUES (?)", (5,))
        print(c.execute("SELECT x * 2 FROM t").fetchone())
        """,
        "(10,)",
        ["Никаких f-строк в SQL!", "Без commit изменения потеряются."]),
    tasks=[
        task("l5_04_t1", "easy", "write", "Первая таблица",
             "Создайте в памяти таблицу `books (title TEXT, year INTEGER)`, добавьте две книги: `Python` 1991 и `SQL` 1974 и выведите количество строк в таблице (SELECT COUNT(*)).",
             'import sqlite3\nconn = sqlite3.connect(":memory:")\nconn.execute("CREATE TABLE books (title TEXT, year INTEGER)")\nconn.executemany("INSERT INTO books VALUES (?, ?)", [("Python", 1991), ("SQL", 1974)])\nprint(conn.execute("SELECT COUNT(*) FROM books").fetchone()[0])',
             [io("", "2")], ["fetchone() возвращает кортеж — возьмите [0]."]),
        task("l5_04_t2", "medium", "fix", "SQL-инъекция",
             "Функция `find_user(conn, name)` склеивает SQL из строки — это уязвимость. Перепишите её с параметром `?`. Функция возвращает список найденных строк.",
             'def find_user(conn, name):\n    return conn.execute("SELECT name FROM users WHERE name = ?", (name,)).fetchall()',
             [asrt("import sqlite3\nc = sqlite3.connect(':memory:')\nc.execute('CREATE TABLE users (name TEXT)')\nc.executemany('INSERT INTO users VALUES (?)', [('Аня',), ('Ян',)])\nassert find_user(c, 'Аня') == [('Аня',)]\nassert find_user(c, \"x' OR '1'='1\") == [], 'Инъекция не должна сработать'")],
             ["conn.execute(SQL, (name,))", "Кортеж из одного элемента — с запятой."],
             starter='def find_user(conn, name):\n    return conn.execute(f"SELECT name FROM users WHERE name = \'{name}\'").fetchall()'),
        task("l5_04_t3", "medium", "write", "Хранилище контактов",
             """
             Напишите функции:
             - `init(conn)` — создаёт таблицу `contacts (id INTEGER PRIMARY KEY, name TEXT NOT NULL, phone TEXT)`;
             - `add(conn, name, phone)` — добавляет контакт и возвращает его id (`cursor.lastrowid`);
             - `get_phone(conn, name)` — возвращает телефон или None.
             """,
             'def init(conn):\n    conn.execute("CREATE TABLE IF NOT EXISTS contacts (id INTEGER PRIMARY KEY, name TEXT NOT NULL, phone TEXT)")\n\ndef add(conn, name, phone):\n    cur = conn.execute("INSERT INTO contacts (name, phone) VALUES (?, ?)", (name, phone))\n    conn.commit()\n    return cur.lastrowid\n\ndef get_phone(conn, name):\n    row = conn.execute("SELECT phone FROM contacts WHERE name = ?", (name,)).fetchone()\n    return row[0] if row else None',
             [asrt("import sqlite3\nc = sqlite3.connect(':memory:')\ninit(c)\nassert add(c, 'Аня', '111') == 1\nassert add(c, 'Ян', '222') == 2\nassert get_phone(c, 'Ян') == '222'\nassert get_phone(c, 'Ли') is None")],
             ["cursor.lastrowid — id последней вставленной строки.", "fetchone() вернёт None, если строк нет."]),
        predict("l5_04_t4", "medium", "fetchone и fetchall", "import sqlite3\nc = sqlite3.connect(':memory:')\nc.execute('CREATE TABLE t (n INTEGER)')\nc.executemany('INSERT INTO t VALUES (?)', [(3,), (1,), (2,)])\nprint(c.execute('SELECT n FROM t').fetchone())\nprint(len(c.execute('SELECT n FROM t').fetchall()))",
                "(3,)\n3", ["fetchone — первая строка, fetchall — все."], "Первая вставленная строка — (3,); всего строк 3."),
        task("l5_04_t5", "hard", "practical", "Перевод с транзакцией",
             """
             Таблица `accounts (name TEXT PRIMARY KEY, balance INTEGER)`. Напишите `transfer(conn, src, dst, amount)`: списать у src и зачислить dst в одной транзакции (`with conn:`). Если у src не хватает денег или кого-то нет — вызвать ValueError, а балансы не должны измениться.
             """,
             'def transfer(conn, src, dst, amount):\n    with conn:\n        row = conn.execute("SELECT balance FROM accounts WHERE name = ?", (src,)).fetchone()\n        if row is None or conn.execute("SELECT 1 FROM accounts WHERE name = ?", (dst,)).fetchone() is None:\n            raise ValueError("Нет такого счёта")\n        if row[0] < amount:\n            raise ValueError("Недостаточно средств")\n        conn.execute("UPDATE accounts SET balance = balance - ? WHERE name = ?", (amount, src))\n        conn.execute("UPDATE accounts SET balance = balance + ? WHERE name = ?", (amount, dst))',
             [asrt("import sqlite3\nc = sqlite3.connect(':memory:')\nc.execute('CREATE TABLE accounts (name TEXT PRIMARY KEY, balance INTEGER)')\nc.executemany('INSERT INTO accounts VALUES (?, ?)', [('a', 100), ('b', 0)])\nc.commit()\ntransfer(c, 'a', 'b', 40)\nassert dict(c.execute('SELECT * FROM accounts')) == {'a': 60, 'b': 40}\nfor args in (('a', 'b', 1000), ('a', 'zzz', 1)):\n    try:\n        transfer(c, *args)\n        assert False\n    except ValueError:\n        pass\nassert dict(c.execute('SELECT * FROM accounts')) == {'a': 60, 'b': 40}")],
             ["with conn: — commit при успехе, rollback при исключении.", "Проверьте существование обоих счетов и баланс."]),
    ],
    quiz=[
        q("Что такое SQLite?", ["Облачная БД", "Встроенная БД в одном файле", "Язык программирования"], 1, "SQLite не требует сервера."),
        q("Как правильно передать параметр в запрос?", ['f"... WHERE name = \'{name}\'"', '"... WHERE name = ?", (name,)', '"... WHERE name = " + name'], 1, "Только параметры ? защищают от инъекций."),
        q("Что произойдёт без conn.commit()?", ["Изменения сохранятся", "Изменения не сохранятся в файле", "Ошибка"], 1, "Транзакция не будет зафиксирована."),
        q("Что возвращает fetchone(), если строк нет?", ["[]", "None", "0"], 1, "fetchone возвращает None."),
    ],
    sources=[docs("sqlite3 — DB-API 2.0 interface for SQLite", "library/sqlite3.html"), src("SQLite: About", "https://www.sqlite.org/about.html", "SQLite — public domain")],
))

L.append(lesson(
    "l5_05", "Язык SQL", 25,
    summary="SELECT, WHERE, ORDER BY, GROUP BY, JOIN, UPDATE, DELETE.",
    theory="""
    ## Что такое SQL
    **SQL** — язык запросов к реляционным базам данных. Он декларативный: вы описываете, **что** нужно получить, а БД сама решает, как.

    ## Создание и изменение данных
    ```
    CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, price REAL, category TEXT);
    INSERT INTO products (name, price, category) VALUES ('Чай', 120, 'напитки');
    UPDATE products SET price = 150 WHERE name = 'Чай';
    DELETE FROM products WHERE price > 1000;
    ```
    ! UPDATE и DELETE без WHERE изменят/удалят **все** строки.

    ## Выборка
    ```
    SELECT name, price FROM products
    WHERE category = 'напитки' AND price < 200
    ORDER BY price DESC
    LIMIT 5;
    ```
    - `WHERE` — фильтр: `=`, `<>`, `<`, `>`, `BETWEEN`, `IN (...)`, `LIKE 'Ч%'`, `IS NULL`.
    - `ORDER BY ... ASC/DESC` — сортировка.
    - `LIMIT` — ограничение количества.

    ## Агрегация
    `COUNT(*)`, `SUM(x)`, `AVG(x)`, `MIN(x)`, `MAX(x)`.
    ```
    SELECT category, COUNT(*), AVG(price) FROM products GROUP BY category HAVING COUNT(*) > 1;
    ```
    `GROUP BY` группирует строки, `HAVING` фильтрует группы.

    ## JOIN — соединение таблиц
    ```
    SELECT users.name, orders.total
    FROM orders JOIN users ON orders.user_id = users.id;
    ```
    `LEFT JOIN` сохраняет строки левой таблицы, даже если пары нет (поля справа будут NULL).

    ## Частые ошибки новичков
    ! Строки в SQL — в **одинарных** кавычках: `'Аня'`.
    ! Путать WHERE (фильтр строк) и HAVING (фильтр групп).
    ! Сравнивать с NULL через `=`: правильно `IS NULL`.
    """,
    examples=[
        ex("Фильтр, сортировка, агрегация",
           """
           import sqlite3
           db = sqlite3.connect(":memory:")
           db.execute("CREATE TABLE p (name TEXT, price INTEGER, cat TEXT)")
           db.executemany("INSERT INTO p VALUES (?, ?, ?)", [("Чай", 120, "напитки"), ("Кофе", 300, "напитки"), ("Хлеб", 50, "еда"), ("Сыр", 400, "еда")])
           print(db.execute("SELECT name FROM p WHERE price < 200 ORDER BY price").fetchall())
           print(db.execute("SELECT cat, COUNT(*), SUM(price) FROM p GROUP BY cat ORDER BY cat").fetchall())
           """,
           ["Модуль.", "БД в памяти.", "Таблица товаров.", "Четыре товара.", "Дешевле 200 по возрастанию цены.", "Количество и сумма по категориям."],
           """
           [('Хлеб',), ('Чай',)]
           [('еда', 2, 450), ('напитки', 2, 420)]
           """,
           "WHERE отобрал два товара, ORDER BY упорядочил их. GROUP BY собрал строки по категориям."),
        ex("JOIN двух таблиц",
           """
           import sqlite3
           db = sqlite3.connect(":memory:")
           db.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)")
           db.execute("CREATE TABLE orders (user_id INTEGER, total INTEGER)")
           db.executemany("INSERT INTO users (name) VALUES (?)", [("Аня",), ("Ян",)])
           db.executemany("INSERT INTO orders VALUES (?, ?)", [(1, 500), (1, 200), (2, 100)])
           q = "SELECT u.name, SUM(o.total) FROM users u JOIN orders o ON o.user_id = u.id GROUP BY u.name ORDER BY 2 DESC"
           print(db.execute(q).fetchall())
           """,
           ["Модуль.", "БД.", "Пользователи.", "Заказы со ссылкой на пользователя.", "Два пользователя.", "Три заказа.", "Соединяем, группируем, сортируем по сумме.", "Результат."],
           "[('Аня', 700), ('Ян', 100)]",
           "JOIN связал каждый заказ с пользователем по user_id; u и o — короткие псевдонимы таблиц."),
    ],
    note=note(
        "SQL",
        "SQL — язык запросов для создания, изменения и выборки данных в реляционных БД.",
        ["SELECT поля FROM таблица WHERE условие.",
         "ORDER BY поле DESC, LIMIT n.",
         "COUNT, SUM, AVG, MIN, MAX + GROUP BY.",
         "HAVING — фильтр групп.",
         "JOIN ... ON — соединение таблиц.",
         "UPDATE/DELETE — всегда с WHERE!"],
        """
        SELECT cat, COUNT(*) FROM p
        WHERE price > 100
        GROUP BY cat
        ORDER BY 2 DESC;
        """,
        """
        import sqlite3
        d = sqlite3.connect(":memory:")
        d.execute("CREATE TABLE t (x INTEGER)")
        d.executemany("INSERT INTO t VALUES (?)", [(1,), (5,), (3,)])
        print(d.execute("SELECT MAX(x), AVG(x) FROM t").fetchone())
        """,
        "(5, 3.0)",
        ["Строки — в одинарных кавычках.", "NULL проверяют через IS NULL."]),
    tasks=[
        task("l5_05_t1", "easy", "write", "Отличники",
             "Дана функция-подготовка (уже в коде). Напишите SQL-запрос в переменной `QUERY`, выбирающий имена студентов с баллом не меньше 90, отсортированные по имени.",
             'QUERY = "SELECT name FROM students WHERE score >= 90 ORDER BY name"',
             [asrt("import sqlite3\nd = sqlite3.connect(':memory:')\nd.execute('CREATE TABLE students (name TEXT, score INTEGER)')\nd.executemany('INSERT INTO students VALUES (?, ?)', [('Ян', 95), ('Аня', 90), ('Ли', 70)])\nassert d.execute(QUERY).fetchall() == [('Аня',), ('Ян',)], d.execute(QUERY).fetchall()")],
             ["WHERE score >= 90", "ORDER BY name"], starter='QUERY = "SELECT ..."'),
        task("l5_05_t2", "medium", "write", "Статистика по категориям",
             "Напишите `QUERY`, возвращающий для каждой категории таблицы `products(name, price, category)` пары (категория, средняя цена), только для категорий, где больше одного товара, по алфавиту категорий.",
             'QUERY = "SELECT category, AVG(price) FROM products GROUP BY category HAVING COUNT(*) > 1 ORDER BY category"',
             [asrt("import sqlite3\nd = sqlite3.connect(':memory:')\nd.execute('CREATE TABLE products (name TEXT, price REAL, category TEXT)')\nd.executemany('INSERT INTO products VALUES (?, ?, ?)', [('a', 10, 'x'), ('b', 20, 'x'), ('c', 5, 'y'), ('d', 1, 'z'), ('e', 3, 'z')])\nassert d.execute(QUERY).fetchall() == [('x', 15.0), ('z', 2.0)], d.execute(QUERY).fetchall()")],
             ["GROUP BY category", "HAVING COUNT(*) > 1"], starter='QUERY = ""'),
        task("l5_05_t3", "medium", "fix", "Опасный UPDATE",
             "Запрос должен поднять цену только чаю на 10%, но меняет цены всех товаров. Исправьте `QUERY`.",
             "QUERY = \"UPDATE products SET price = price * 1.1 WHERE name = 'Чай'\"",
             [asrt("import sqlite3\nd = sqlite3.connect(':memory:')\nd.execute('CREATE TABLE products (name TEXT, price REAL)')\nd.executemany('INSERT INTO products VALUES (?, ?)', [('Чай', 100), ('Кофе', 200)])\nd.execute(QUERY)\nassert [round(p) for (p,) in d.execute('SELECT price FROM products ORDER BY name DESC')] == [110, 200]")],
             ["UPDATE без WHERE меняет все строки."], starter='QUERY = "UPDATE products SET price = price * 1.1"'),
        task("l5_05_t4", "hard", "practical", "Покупатели без заказов",
             "Таблицы `users(id, name)` и `orders(id, user_id, total)`. Напишите `QUERY`, возвращающий имена пользователей, у которых нет ни одного заказа, по алфавиту. Используйте LEFT JOIN и IS NULL.",
             'QUERY = "SELECT u.name FROM users u LEFT JOIN orders o ON o.user_id = u.id WHERE o.id IS NULL ORDER BY u.name"',
             [asrt("import sqlite3\nd = sqlite3.connect(':memory:')\nd.execute('CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)')\nd.execute('CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER, total INTEGER)')\nd.executemany('INSERT INTO users (name) VALUES (?)', [('Ян',), ('Аня',), ('Ли',), ('Боб',)])\nd.executemany('INSERT INTO orders (user_id, total) VALUES (?, ?)', [(1, 10), (1, 5), (3, 7)])\nassert d.execute(QUERY).fetchall() == [('Аня',), ('Боб',)], d.execute(QUERY).fetchall()")],
             ["LEFT JOIN оставляет пользователей без пары; у них o.id будет NULL.", "WHERE o.id IS NULL"], starter='QUERY = ""'),
        task("l5_05_t5", "hard", "practical", "Топ клиентов",
             "Напишите `QUERY` по тем же таблицам: имя и сумма заказов каждого пользователя с заказами, только если сумма больше 100, сортировка по сумме по убыванию, максимум 3 строки.",
             'QUERY = "SELECT u.name, SUM(o.total) AS s FROM users u JOIN orders o ON o.user_id = u.id GROUP BY u.id HAVING s > 100 ORDER BY s DESC LIMIT 3"',
             [asrt("import sqlite3\nd = sqlite3.connect(':memory:')\nd.execute('CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT)')\nd.execute('CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INTEGER, total INTEGER)')\nd.executemany('INSERT INTO users (name) VALUES (?)', [('a',), ('b',), ('c',), ('d',), ('e',)])\nd.executemany('INSERT INTO orders (user_id, total) VALUES (?, ?)', [(1, 50), (1, 70), (2, 500), (3, 90), (4, 200), (5, 101)])\nassert d.execute(QUERY).fetchall() == [('b', 500), ('d', 200), ('a', 120)], d.execute(QUERY).fetchall()")],
             ["JOIN + GROUP BY + HAVING + ORDER BY + LIMIT.", "Псевдоним: SUM(o.total) AS s."], starter='QUERY = ""'),
    ],
    quiz=[
        q("Какая команда выбирает данные?", ["GET", "SELECT", "FETCH"], 1, "SELECT ... FROM ..."),
        q("Чем HAVING отличается от WHERE?", ["Ничем", "HAVING фильтрует группы после GROUP BY", "HAVING сортирует"], 1, "WHERE — строки, HAVING — группы."),
        q("Что сделает DELETE FROM users; без WHERE?", ["Ничего", "Удалит всех пользователей", "Удалит таблицу"], 1, "Удалятся все строки."),
        q("Как проверить, что значение отсутствует?", ["= NULL", "IS NULL", "== None"], 1, "С NULL сравнивают через IS NULL."),
    ],
    sources=[src("SQLite SQL Language Reference", "https://www.sqlite.org/lang.html", "SQLite — public domain")],
))

L.append(lesson(
    "l5_06", "Git и GitHub", 25,
    summary="Контроль версий: commit, branch, merge, remote, pull request.",
    theory="""
    ## Зачем нужен Git
    **Git** — система контроля версий. Она хранит историю изменений проекта: можно вернуться к любой версии, понять, кто и зачем изменил строку, работать в команде без «итоговая_версия_точно_последняя2.py».

    **GitHub** — сайт для хранения Git-репозиториев в облаке, совместной работы и публикации проектов (портфолио программиста!).

    ## Основные понятия
    - **Репозиторий** — папка проекта с историей (`.git`).
    - **Коммит** — сохранённый снимок изменений с сообщением.
    - **Ветка** (branch) — независимая линия разработки.
    - **Remote** — удалённая копия (например, на GitHub).

    ## Базовые команды (в терминале)
    ```
    git init                      # создать репозиторий
    git status                    # что изменилось
    git add main.py               # добавить файл в коммит (git add . — все)
    git commit -m "Добавил меню"  # сохранить снимок
    git log --oneline             # история
    git diff                      # разница
    ```

    ## Ветки
    ```
    git switch -c feature-login   # создать ветку и перейти
    git switch main               # вернуться
    git merge feature-login       # влить изменения
    ```

    ## GitHub
    ```
    git remote add origin https://github.com/user/project.git
    git push -u origin main       # отправить
    git pull                      # получить чужие изменения
    git clone URL                 # скачать проект
    ```
    **Pull request** — предложение влить ветку в основную: коллеги просматривают код и оставляют комментарии.

    ## .gitignore
    Файл со списком того, что **не** нужно хранить в Git: `__pycache__/`, `.venv/`, `.env` (секреты!), `*.log`.

    ## Хорошие коммиты
    Маленькие и осмысленные, сообщение в повелительном наклонении: «Добавить проверку пароля», а не «изменения».

    ## Частые ошибки новичков
    ! Коммитить пароли и токены. Даже после удаления они остаются в истории.
    ! Огромные коммиты «всё за неделю».
    ! Забыть `git add` перед commit.
    """,
    examples=[
        ex("Типичный рабочий цикл (команды терминала)",
           """
           commands = [
               "git switch -c add-quiz",
               "git add quiz.py",
               'git commit -m "Добавить викторину"',
               "git push -u origin add-quiz",
           ]
           for i, c in enumerate(commands, 1):
               print(i, c)
           """,
           ["Список команд…", "…создать ветку…", "…подготовить файл…", "…сохранить снимок…", "…отправить на GitHub.", "Конец списка.", "Выводим по шагам…", "…с номерами."],
           """
           1 git switch -c add-quiz
           2 git add quiz.py
           3 git commit -m "Добавить викторину"
           4 git push -u origin add-quiz
           """,
           "Эти команды выполняются в терминале компьютера, а не в Python. Здесь мы просто выводим шпаргалку. После push на GitHub можно открыть pull request."),
        ex("Как .gitignore выбирает файлы",
           """
           from fnmatch import fnmatch
           patterns = ["*.log", ".env", "__pycache__/*"]
           files = ["main.py", "debug.log", ".env", "__pycache__/main.pyc"]
           for f in files:
               ignored = any(fnmatch(f, p) for p in patterns)
               print(f, "— игнор" if ignored else "— в Git")
           """,
           ["Сопоставление по шаблонам.", "Правила игнорирования.", "Файлы проекта.", "Для каждого файла…", "…подходит ли под шаблон…", "…выводим решение."],
           """
           main.py — в Git
           debug.log — игнор
           .env — игнор
           __pycache__/main.pyc — игнор
           """,
           "Git использует похожие шаблоны: * — любые символы. Так .env с секретами не попадёт в репозиторий."),
    ],
    note=note(
        "Git и GitHub",
        "Git — система контроля версий; GitHub — облачный сервис для Git-репозиториев и совместной работы.",
        ["git init, status, add, commit -m.",
         "git log --oneline, git diff.",
         "git switch -c ветка, git merge.",
         "git push, git pull, git clone.",
         "Pull request — проверка и слияние кода.",
         ".gitignore — что не хранить."],
        """
        git add .
        git commit -m "Сообщение"
        git push
        """,
        """
        print("git add . && git commit -m 'Первый коммит'")
        """,
        "git add . && git commit -m 'Первый коммит'",
        ["Никогда не коммитьте секреты.", "Маленькие коммиты с понятными сообщениями."]),
    tasks=[
        task("l5_06_t1", "easy", "write", "Порядок команд",
             "Выведите (по одной на строку) команды в правильном порядке для первой публикации проекта: `git init`, `git add .`, `git commit -m \"init\"`, `git remote add origin URL`, `git push -u origin main`.",
             'print("git init")\nprint("git add .")\nprint(\'git commit -m "init"\')\nprint("git remote add origin URL")\nprint("git push -u origin main")',
             [io("", 'git init\ngit add .\ngit commit -m "init"\ngit remote add origin URL\ngit push -u origin main')], ["Сначала репозиторий, потом add, commit, remote и push."]),
        task("l5_06_t2", "medium", "write", "Проверка .gitignore",
             "Напишите функцию `is_ignored(path, patterns)`, возвращающую True, если путь подходит хотя бы под один шаблон (используйте fnmatch). Шаблон, оканчивающийся на `/`, означает папку: под него подходят все пути, начинающиеся с этой папки.",
             "from fnmatch import fnmatch\n\ndef is_ignored(path, patterns):\n    for p in patterns:\n        if p.endswith('/'):\n            if path.startswith(p) or ('/' + p) in ('/' + path):\n                return True\n        elif fnmatch(path, p) or fnmatch(path.split('/')[-1], p):\n            return True\n    return False",
             [asrt("pats = ['*.log', '.env', '.venv/', '__pycache__/']\nassert is_ignored('app.log', pats)\nassert is_ignored('.env', pats)\nassert is_ignored('.venv/lib/x.py', pats)\nassert is_ignored('src/__pycache__/a.pyc', pats)\nassert not is_ignored('main.py', pats)\nassert is_ignored('logs/today.log', pats)")],
             ["fnmatch(имя, шаблон)", "Для папки проверяйте вхождение 'папка/' в путь."]),
        task("l5_06_t3", "medium", "write", "Хорошее сообщение коммита",
             """
             Напишите функцию `check_commit(msg)`, возвращающую список проблем (пустой, если всё хорошо):
             - `пусто`, если сообщение пустое (после strip);
             - `длинно`, если первая строка длиннее 72 символов;
             - `неинформативно`, если сообщение (без регистра) — одно из: `fix`, `update`, `изменения`, `правки`, `wip`.
             """,
             "def check_commit(msg):\n    msg = msg.strip()\n    if not msg:\n        return ['пусто']\n    problems = []\n    first = msg.split('\\n')[0]\n    if len(first) > 72:\n        problems.append('длинно')\n    if msg.lower() in ('fix', 'update', 'изменения', 'правки', 'wip'):\n        problems.append('неинформативно')\n    return problems",
             [asrt("assert check_commit('Добавить проверку пароля') == []"), asrt("assert check_commit('   ') == ['пусто']"), asrt("assert check_commit('Fix') == ['неинформативно']"), asrt("assert check_commit('а' * 80) == ['длинно']")],
             ["Проверяйте условия по порядку и добавляйте проблемы в список."]),
        task("l5_06_t4", "medium", "fix", "Секрет в репозитории",
             "Функция `make_gitignore(extra)` должна возвращать текст .gitignore: строки `__pycache__/`, `.venv/`, `.env` и затем элементы extra — каждая на своей строке. Сейчас `.env` забыт, и секреты попадут в Git. Исправьте.",
             "def make_gitignore(extra):\n    lines = ['__pycache__/', '.venv/', '.env'] + list(extra)\n    return '\\n'.join(lines)",
             [asrt("t = make_gitignore(['*.log'])\nassert t.split('\\n') == ['__pycache__/', '.venv/', '.env', '*.log']")], ["Добавьте .env в базовый список."],
             starter="def make_gitignore(extra):\n    lines = ['__pycache__/', '.venv/'] + list(extra)\n    return '\\n'.join(lines)"),
        task("l5_06_t5", "hard", "practical", "Мини-история версий",
             """
             Реализуйте класс `MiniGit`: `commit(content, message)` сохраняет снимок (строку) и возвращает номер коммита (с 1); `log()` — список строк `N: message` от новых к старым; `checkout(n)` — возвращает содержимое коммита n (KeyError для несуществующего); `diff(a, b)` — список строк, которые есть в b, но нет в a, с префиксом `+`, и строк из a, которых нет в b, с префиксом `-` (сначала `-`, потом `+`, в порядке появления).
             """,
             "class MiniGit:\n    def __init__(self):\n        self.commits = []\n    def commit(self, content, message):\n        self.commits.append((content, message))\n        return len(self.commits)\n    def log(self):\n        return [f'{i}: {m}' for i, (_, m) in reversed(list(enumerate(self.commits, 1)))]\n    def checkout(self, n):\n        if not 1 <= n <= len(self.commits):\n            raise KeyError(n)\n        return self.commits[n - 1][0]\n    def diff(self, a, b):\n        old = self.checkout(a).split('\\n')\n        new = self.checkout(b).split('\\n')\n        return ['-' + l for l in old if l not in new] + ['+' + l for l in new if l not in old]",
             [asrt("g = MiniGit()\nassert g.commit('print(1)', 'Первый') == 1\nassert g.commit('print(1)\\nprint(2)', 'Добавить print(2)') == 2\nassert g.log() == ['2: Добавить print(2)', '1: Первый']\nassert g.checkout(1) == 'print(1)'\nassert g.diff(1, 2) == ['+print(2)']"),
              asrt("g = MiniGit()\ng.commit('a\\nb', 'x'); g.commit('b\\nc', 'y')\nassert g.diff(1, 2) == ['-a', '+c']\ntry:\n    g.checkout(5)\n    assert False\nexcept KeyError:\n    pass")],
             ["Храните коммиты списком кортежей (content, message).", "reversed + enumerate для log."]),
    ],
    quiz=[
        q("Что делает git commit?", ["Отправляет код на GitHub", "Сохраняет снимок изменений в истории", "Создаёт ветку"], 1, "commit сохраняет изменения локально."),
        q("Какая команда отправляет коммиты на GitHub?", ["git pull", "git push", "git send"], 1, "push — отправить, pull — получить."),
        q("Зачем .gitignore?", ["Удалить файлы", "Исключить файлы из контроля версий", "Скрыть проект"], 1, "Например, .venv и .env."),
        q("Что такое pull request?", ["Скачивание проекта", "Предложение влить изменения ветки с обсуждением", "Ошибка Git"], 1, "PR — инструмент код-ревью."),
    ],
    sources=[src("Pro Git book (на русском)", "https://git-scm.com/book/ru/v2", "CC BY-NC-SA 3.0, Scott Chacon & Ben Straub"), src("GitHub Docs: Hello World", "https://docs.github.com/en/get-started/start-your-journey/hello-world", "© GitHub, CC-BY 4.0")],
))

L.append(lesson(
    "l5_07", "Виртуальные окружения, pip и установка библиотек", 20,
    summary="venv, pip install, requirements.txt, версии пакетов.",
    theory="""
    ## Зачем виртуальное окружение
    Разным проектам нужны разные версии библиотек: одному — Django 4, другому — Django 5. Если ставить всё в систему, проекты будут мешать друг другу. **Виртуальное окружение** (venv) — отдельная папка со своим набором библиотек для каждого проекта.

    ## Создание и активация
    ```
    python -m venv .venv               # создать
    .venv\\Scripts\\activate             # Windows
    source .venv/bin/activate          # macOS / Linux
    deactivate                         # выйти
    ```
    После активации в начале строки терминала появляется `(.venv)`.

    ## pip — менеджер пакетов
    **PyPI** (pypi.org) — каталог из сотен тысяч библиотек Python.
    ```
    pip install requests               # установить
    pip install "requests==2.32.3"     # конкретную версию
    pip install --upgrade requests     # обновить
    pip uninstall requests             # удалить
    pip list                           # что установлено
    pip show requests                  # информация о пакете
    ```

    ## requirements.txt
    Список зависимостей проекта, чтобы другой человек мог повторить окружение:
    ```
    pip freeze > requirements.txt      # сохранить
    pip install -r requirements.txt    # установить всё
    ```
    Пример содержимого:
    ```
    requests==2.32.3
    python-dotenv>=1.0
    ```

    ## Версии (SemVer)
    `МАЖОР.МИНОР.ПАТЧ`: 2.32.3. Мажорная версия может ломать совместимость, минорная добавляет функции, патч исправляет ошибки.

    ## Безопасность
    Устанавливайте пакеты только из проверенных источников, проверяйте название (злоумышленники публикуют пакеты с похожими именами: `reqeusts`).

    ## В этом приложении
    Встроенный Python содержит стандартную библиотеку. Внешние пакеты через pip устанавливаются на компьютере — команды из урока выполняйте там.

    ## Частые ошибки новичков
    ! Ставить пакеты, не активировав окружение, — они попадают в систему.
    ! Добавлять папку `.venv` в Git — её добавляют в .gitignore, а в Git кладут requirements.txt.
    """,
    examples=[
        ex("Разбор requirements.txt",
           """
           text = "requests==2.32.3\\npython-dotenv>=1.0\\n# комментарий\\nrich"
           for line in text.splitlines():
               line = line.strip()
               if not line or line.startswith("#"):
                   continue
               for op in ("==", ">="):
                   if op in line:
                       name, ver = line.split(op)
                       print(name, op, ver)
                       break
               else:
                   print(line, "любая версия")
           """,
           ["Содержимое файла.", "Перебираем строки…", "…убираем пробелы.", "Пустые и комментарии…", "…пропускаем.", "Ищем оператор версии.", "Если нашли…", "…делим на имя и версию.", "Выводим.", "Выходим из внутреннего цикла.", "Если оператора нет…", "…версия не зафиксирована."],
           """
           requests == 2.32.3
           python-dotenv >= 1.0
           rich любая версия
           """,
           "Так pip читает requirements.txt: имя пакета и ограничение версии."),
        ex("Сравнение версий",
           """
           def parse(v):
               return tuple(int(x) for x in v.split("."))

           print(parse("2.10.0") > parse("2.9.5"))
           print("2.10.0" > "2.9.5")
           """,
           ["Превращаем строку версии в кортеж чисел.", "Каждая часть — число.", "Сравниваем кортежи: (2, 10, 0) > (2, 9, 5).", "Сравнение строк — посимвольное: '1' < '9'."],
           """
           True
           False
           """,
           "Версии нельзя сравнивать как строки: «2.10» по алфавиту «меньше» «2.9». Кортежи чисел сравниваются правильно."),
    ],
    note=note(
        "venv и pip",
        "venv — изолированное окружение проекта; pip — установщик пакетов из PyPI.",
        ["python -m venv .venv — создать.",
         "activate / deactivate.",
         "pip install пакет==версия.",
         "pip freeze > requirements.txt.",
         "pip install -r requirements.txt.",
         ".venv — в .gitignore."],
        """
        python -m venv .venv
        source .venv/bin/activate
        pip install -r requirements.txt
        """,
        """
        v = "3.13.0"
        major, minor, patch = map(int, v.split("."))
        print(major, minor + 1)
        """,
        "3 14",
        ["Проверяйте названия пакетов.", "Версии сравнивайте как числа."]),
    tasks=[
        task("l5_07_t1", "easy", "write", "Команда установки",
             "Прочитайте имя пакета и версию (две строки) и выведите команду pip для установки именно этой версии: `pip install \"ИМЯ==ВЕРСИЯ\"`.",
             'name = input()\nver = input()\nprint(f\'pip install "{name}=={ver}"\')',
             [io("requests\n2.32.3", 'pip install "requests==2.32.3"'), io("rich\n13.0", 'pip install "rich==13.0"', hidden=True)], ["f-строка с кавычками внутри."]),
        task("l5_07_t2", "medium", "write", "Сравнение версий",
             "Напишите функцию `compare(a, b)`: возвращает -1, если версия a старше (меньше) b, 0 — если равны, 1 — если a новее. Версии вида `X.Y.Z` (могут иметь разное число частей: `1.2` == `1.2.0`).",
             "def compare(a, b):\n    pa = [int(x) for x in a.split('.')]\n    pb = [int(x) for x in b.split('.')]\n    n = max(len(pa), len(pb))\n    pa += [0] * (n - len(pa))\n    pb += [0] * (n - len(pb))\n    return (pa > pb) - (pa < pb)",
             [asrt("assert compare('2.10.0', '2.9.5') == 1"), asrt("assert compare('1.0.0', '1.0.1') == -1"), asrt("assert compare('1.2', '1.2.0') == 0"), asrt("assert compare('10.0', '9.99.99') == 1", hidden=True)],
             ["Дополните короткую версию нулями.", "(a > b) - (a < b) даёт 1, 0 или -1."]),
        task("l5_07_t3", "medium", "write", "Разбор requirements",
             "Функция `parse_requirements(text)` возвращает словарь пакет → версия для строк вида `name==ver`; строки с другими операторами или без версии дают значение None; комментарии и пустые строки пропускаются. Имена приводите к нижнему регистру.",
             "def parse_requirements(text):\n    res = {}\n    for line in text.splitlines():\n        line = line.split('#')[0].strip()\n        if not line:\n            continue\n        if '==' in line:\n            name, ver = line.split('==', 1)\n            res[name.strip().lower()] = ver.strip()\n        else:\n            for op in ('>=', '<=', '~=', '>', '<'):\n                line = line.split(op)[0]\n            res[line.strip().lower()] = None\n    return res",
             [asrt("t = 'Requests==2.32.3\\n# c\\n\\nrich>=13\\nflask'\nassert parse_requirements(t) == {'requests': '2.32.3', 'rich': None, 'flask': None}, parse_requirements(t)"),
              asrt("assert parse_requirements('numpy==2.1.0  # быстрый\\n') == {'numpy': '2.1.0'}", hidden=True)],
             ["Отрежьте комментарий: line.split('#')[0].", "Проверьте '==' в строке."]),
        task("l5_07_t4", "medium", "fix", "Опечатка в пакете",
             "Функция `suspicious(name, known)` должна возвращать True, если name не входит в known, но отличается от какого-то известного пакета ровно перестановкой двух соседних букв (как `reqeusts`). Сейчас она возвращает True для любого неизвестного имени. Исправьте.",
             "def suspicious(name, known):\n    if name in known:\n        return False\n    for k in known:\n        if len(k) == len(name):\n            for i in range(len(k) - 1):\n                swapped = k[:i] + k[i + 1] + k[i] + k[i + 2:]\n                if swapped == name:\n                    return True\n    return False",
             [asrt("k = ['requests', 'numpy', 'django']\nassert suspicious('reqeusts', k) is True\nassert suspicious('requests', k) is False\nassert suspicious('flask', k) is False\nassert suspicious('nupmy', k) is True")],
             ["Перебирайте известные пакеты той же длины.", "Меняйте местами соседние буквы i и i+1."],
             starter="def suspicious(name, known):\n    return name not in known"),
        task("l5_07_t5", "hard", "practical", "Проверка совместимости",
             """
             Функция `satisfies(version, spec)` проверяет, подходит ли версия под ограничение. spec — строка из условий через запятую: `>=1.2, <2.0`, `==3.1.4`, `!=1.5`. Поддержите операторы `==, !=, >=, <=, >, <`. Версии сравнивайте как кортежи чисел (с дополнением нулями).
             """,
             "def _v(s):\n    return [int(x) for x in s.strip().split('.')]\n\ndef _cmp(a, b):\n    a, b = _v(a), _v(b)\n    n = max(len(a), len(b))\n    a += [0] * (n - len(a)); b += [0] * (n - len(b))\n    return (a > b) - (a < b)\n\ndef satisfies(version, spec):\n    ops = {'==': lambda c: c == 0, '!=': lambda c: c != 0, '>=': lambda c: c >= 0, '<=': lambda c: c <= 0, '>': lambda c: c > 0, '<': lambda c: c < 0}\n    for cond in spec.split(','):\n        cond = cond.strip()\n        for op in ('==', '!=', '>=', '<=', '>', '<'):\n            if cond.startswith(op):\n                if not ops[op](_cmp(version, cond[len(op):])):\n                    return False\n                break\n    return True",
             [asrt("assert satisfies('1.5.0', '>=1.2, <2.0')"), asrt("assert not satisfies('2.0', '>=1.2, <2.0')"), asrt("assert satisfies('3.1.4', '==3.1.4') and not satisfies('3.1.5', '==3.1.4')"),
              asrt("assert not satisfies('1.5', '!=1.5.0') and satisfies('1.10', '>1.9')", hidden=True)],
             ["Сначала проверяйте двухсимвольные операторы, потом > и <.", "Все условия должны выполняться."]),
    ],
    quiz=[
        q("Зачем нужно виртуальное окружение?", ["Ускорить Python", "Изолировать библиотеки проекта", "Запускать Python без интернета"], 1, "У каждого проекта — свои версии пакетов."),
        q("Какая команда устанавливает зависимости из файла?", ["pip install requirements.txt", "pip install -r requirements.txt", "pip freeze"], 1, "-r — читать список из файла."),
        q("Нужно ли добавлять папку .venv в Git?", ["Да", "Нет, её добавляют в .gitignore"], 1, "В Git хранят requirements.txt."),
        qt("Какая версия новее: 2.9 или 2.10? Впишите.", "2.10", "Сравниваются числа: 10 > 9."),
    ],
    sources=[docs("Virtual Environments and Packages", "tutorial/venv.html"), src("pip documentation", "https://pip.pypa.io/en/stable/user_guide/", "MIT License, PyPA"), src("Semantic Versioning", "https://semver.org/lang/ru/", "CC BY 3.0")],
))

L.append(lesson(
    "l5_08", "Работа с внешними API", 25,
    summary="Документация API, ключи, лимиты, обработка ответов и ошибок.",
    theory="""
    ## Как начать работу с API
    1. **Прочитать документацию**: адреса, параметры, формат ответа, лимиты, условия использования.
    2. **Получить ключ**, если нужен (регистрация на сайте сервиса).
    3. Сделать тестовый запрос, посмотреть на JSON.
    4. Написать код с обработкой ошибок.

    ## Ключи и секреты
    - Ключ — как пароль. **Не пишите его в коде** и не публикуйте на GitHub.
    - Храните в переменных окружения: `os.environ.get("WEATHER_API_KEY")`, или в файле `.env` (добавленном в .gitignore).
    - В мобильных приложениях ключ из APK можно извлечь, поэтому платные ключи держат на своём сервере, а приложение обращается к нему.

    ## Лимиты (rate limits)
    Многие API ограничивают число запросов: GitHub без токена — 60 в час. При превышении — код **429** или **403**. Решения: кэшировать ответы, делать паузы, повторять с увеличивающейся задержкой (exponential backoff).

    ## Надёжный клиент
    - `timeout` у каждого запроса.
    - Проверка кода статуса.
    - Обработка `URLError`, `HTTPError`, `TimeoutError`, `json.JSONDecodeError`.
    - Проверка наличия полей: `data.get("main", {}).get("temp")`.
    - **Кэш** и **оффлайн-режим**: сохраняйте последний удачный ответ.

    ## Примеры бесплатных API
    - GitHub REST API — репозитории, пользователи.
    - Open-Meteo — погода без ключа.
    - Frankfurter (ECB) — курсы валют без ключа.

    ## Частые ошибки новичков
    ! Ключ в коде, опубликованный на GitHub.
    ! Нет обработки ошибок — приложение падает при пропаже сети.
    ! Запрос в цикле без пауз — блокировка по лимиту.
    """,
    examples=[
        ex("Ключ из переменной окружения",
           """
           import os
           key = os.environ.get("WEATHER_API_KEY")
           if key is None:
               print("Ключ не задан: укажите переменную окружения WEATHER_API_KEY")
           else:
               print("Ключ найден, длина", len(key))
           """,
           ["Модуль os.", "Читаем ключ из окружения (не из кода!).", "Если его нет…", "…понятное сообщение.", "Иначе…", "…никогда не печатаем сам ключ."],
           "Ключ не задан: укажите переменную окружения WEATHER_API_KEY",
           "Код можно публиковать: ключа в нём нет. Сам ключ даже в логах не выводят целиком."),
        ex("Кэш ответов с временем жизни",
           """
           import time

           class Cache:
               def __init__(self, ttl):
                   self.ttl = ttl
                   self.data = {}
               def get(self, key, now):
                   item = self.data.get(key)
                   if item and now - item[1] < self.ttl:
                       return item[0]
                   return None
               def put(self, key, value, now):
                   self.data[key] = (value, now)

           c = Cache(ttl=60)
           c.put("/weather?city=Moscow", {"t": -3}, now=1000)
           print(c.get("/weather?city=Moscow", now=1030), c.get("/weather?city=Moscow", now=1100))
           """,
           ["Модуль времени (в реальном коде now = time.time()).", "Класс кэша.", "Конструктор.", "Время жизни записи в секундах.", "Хранилище.", "Чтение по ключу.", "Достаём запись.", "Если есть и не устарела…", "…возвращаем значение.", "Иначе — нет данных.", "Запись.", "Сохраняем значение и время.", "Кэш на минуту.", "Кладём ответ.", "Через 30 с — из кэша, через 100 с — устарел."],
           "{'t': -3} None",
           "Кэш уменьшает число запросов к API и помогает работать без сети."),
    ],
    note=note(
        "Внешние API",
        "Внешний API — сервис другой компании, к которому программа обращается по HTTP по правилам из документации.",
        ["Сначала документация и условия использования.",
         "Ключи — в переменных окружения, не в коде.",
         "Лимиты: 429 → пауза и повтор.",
         "timeout + проверка статуса + обработка ошибок.",
         "Кэш и оффлайн-режим."],
        'key = os.environ.get("API_KEY")\ndata.get("поле", значение_по_умолчанию)',
        """
        resp = {"main": {"temp": 21.5}}
        print(resp.get("main", {}).get("temp"), resp.get("wind", {}).get("speed"))
        """,
        "21.5 None",
        ["Не публикуйте ключи.", "Не делайте запросы в цикле без пауз."]),
    tasks=[
        task("l5_08_t1", "easy", "write", "Безопасное чтение полей",
             'Функция `temp_of(resp)` принимает словарь ответа погоды и возвращает `resp["current"]["temperature"]`, а если каких-то ключей нет — None (без исключений).',
             'def temp_of(resp):\n    return resp.get("current", {}).get("temperature")',
             [asrt("assert temp_of({'current': {'temperature': -2.5}}) == -2.5"), asrt("assert temp_of({}) is None"), asrt("assert temp_of({'current': {}}) is None")],
             ["Цепочка get с {} по умолчанию."]),
        task("l5_08_t2", "medium", "write", "Экспоненциальная задержка",
             "Напишите функцию `backoff_delays(attempts, base=1, cap=30)`, возвращающую список задержек перед повторами: base, base·2, base·4, … но не больше cap.",
             "def backoff_delays(attempts, base=1, cap=30):\n    return [min(cap, base * 2 ** i) for i in range(attempts)]",
             [asrt("assert backoff_delays(5) == [1, 2, 4, 8, 16]"), asrt("assert backoff_delays(7) == [1, 2, 4, 8, 16, 30, 30]"), asrt("assert backoff_delays(3, base=0.5) == [0.5, 1.0, 2.0]"), asrt("assert backoff_delays(0) == []", hidden=True)],
             ["base * 2 ** i", "min(cap, ...)"]),
        task("l5_08_t3", "medium", "fix", "Ключ в коде",
             "Функция `auth_headers()` содержит ключ прямо в коде. Перепишите её: брать ключ из `os.environ['SERVICE_TOKEN']`, а если переменной нет — вызывать RuntimeError с понятным сообщением. Возвращать `{\"Authorization\": \"Bearer <ключ>\"}`.",
             'import os\n\ndef auth_headers():\n    token = os.environ.get("SERVICE_TOKEN")\n    if not token:\n        raise RuntimeError("Задайте переменную окружения SERVICE_TOKEN")\n    return {"Authorization": f"Bearer {token}"}',
             [asrt("import os\nos.environ['SERVICE_TOKEN'] = 'abc'\nassert auth_headers() == {'Authorization': 'Bearer abc'}"),
              asrt("import os\nos.environ.pop('SERVICE_TOKEN', None)\ntry:\n    auth_headers()\n    assert False, 'Нужен RuntimeError'\nexcept RuntimeError:\n    pass")],
             ["os.environ.get(\"SERVICE_TOKEN\")"],
             starter='def auth_headers():\n    return {"Authorization": "Bearer sk_live_123456SECRET"}'),
        task("l5_08_t4", "hard", "practical", "Клиент с кэшем и оффлайн-режимом",
             """
             Класс `ApiClient(fetch, ttl)`: fetch(url) — функция запроса (может бросить ConnectionError). Метод `get(url, now)`:
             - если в кэше есть свежий ответ (моложе ttl) — вернуть его, не вызывая fetch;
             - иначе вызвать fetch, сохранить ответ и время, вернуть ответ;
             - если fetch упал с ConnectionError, а в кэше есть хоть какой-то (даже устаревший) ответ — вернуть его; иначе пробросить ошибку.
             """,
             "class ApiClient:\n    def __init__(self, fetch, ttl):\n        self.fetch = fetch\n        self.ttl = ttl\n        self.cache = {}\n    def get(self, url, now):\n        cached = self.cache.get(url)\n        if cached and now - cached[1] < self.ttl:\n            return cached[0]\n        try:\n            value = self.fetch(url)\n        except ConnectionError:\n            if cached:\n                return cached[0]\n            raise\n        self.cache[url] = (value, now)\n        return value",
             [asrt("calls = []\ndef f(url):\n    calls.append(url)\n    return {'n': len(calls)}\nc = ApiClient(f, ttl=60)\nassert c.get('/a', 0) == {'n': 1}\nassert c.get('/a', 30) == {'n': 1} and len(calls) == 1\nassert c.get('/a', 100) == {'n': 2}"),
              asrt("state = {'online': True}\ndef f(url):\n    if not state['online']:\n        raise ConnectionError\n    return 'свежие данные'\nc = ApiClient(f, ttl=10)\nc.get('/x', 0)\nstate['online'] = False\nassert c.get('/x', 500) == 'свежие данные'\ntry:\n    c.get('/новый', 500)\n    assert False\nexcept ConnectionError:\n    pass")],
             ["Кэш: url → (значение, время).", "raise без аргументов пробрасывает текущее исключение."]),
        task("l5_08_t5", "medium", "write", "Курс валют из ответа",
             'Ответ API курсов: `{"base": "USD", "rates": {"RUB": 80.5, "EUR": 0.9}}`. Напишите `convert(resp, amount, to)`: сумму в базовой валюте перевести в валюту to (округлить до 2 знаков). Если валюты нет — ValueError.',
             'def convert(resp, amount, to):\n    rate = resp.get("rates", {}).get(to)\n    if rate is None:\n        raise ValueError(f"Нет курса для {to}")\n    return round(amount * rate, 2)',
             [asrt("r = {'base': 'USD', 'rates': {'RUB': 80.5, 'EUR': 0.9}}\nassert convert(r, 10, 'RUB') == 805.0\nassert convert(r, 3, 'EUR') == 2.7"),
              asrt("try:\n    convert({'rates': {}}, 1, 'JPY')\n    assert False\nexcept ValueError:\n    pass")],
             ["resp.get(\"rates\", {}).get(to)"]),
    ],
    quiz=[
        q("Где хранить ключ API?", ["В коде программы", "В переменной окружения или .env вне Git", "В имени файла"], 1, "Ключ — секрет."),
        q("Что означает код 429?", ["Не найдено", "Слишком много запросов", "Успех"], 1, "Превышен лимит запросов."),
        q("Зачем кэшировать ответы API?", ["Чтобы обойти лицензию", "Меньше запросов и работа без сети", "Это обязательно"], 1, "Кэш экономит лимиты и помогает оффлайн."),
        q("Что делать в первую очередь при работе с новым API?", ["Писать код", "Читать документацию и условия использования", "Искать ключ в интернете"], 1, "Документация — основа."),
    ],
    sources=[src("Open-Meteo API (без ключа)", "https://open-meteo.com/en/docs", "CC BY 4.0"), src("Frankfurter — курсы валют ЕЦБ", "https://frankfurter.dev/", "Открытый API"), src("GitHub REST API: rate limits", "https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api", "© GitHub, CC-BY 4.0")],
))

L.append(lesson(
    "l5_09", "Основы тестирования", 25,
    summary="assert, unittest, тестовые случаи, граничные значения.",
    theory="""
    ## Зачем тесты
    **Тест** — код, который проверяет другой код. Тесты ловят ошибки раньше пользователя и позволяют менять программу без страха что-то сломать. Проверка заданий в этом приложении — тоже тесты!

    ## assert
    Простейшая проверка: если условие ложно — AssertionError.
    ```
    assert add(2, 3) == 5, "2 + 3 должно быть 5"
    ```

    ## Модуль unittest
    ```
    import unittest

    class TestMath(unittest.TestCase):
        def test_add(self):
            self.assertEqual(add(2, 3), 5)
        def test_negative(self):
            self.assertEqual(add(-1, -1), -2)
        def test_type_error(self):
            with self.assertRaises(TypeError):
                add("a", 1)

    unittest.main()
    ```
    Методы проверки: `assertEqual`, `assertTrue`, `assertFalse`, `assertIn`, `assertIsNone`, `assertRaises`, `assertAlmostEqual` (для float).

    На компьютере популярен **pytest**: тесты — обычные функции `test_...` с assert.

    ## Что проверять
    - **Обычные случаи**: типичные входные данные.
    - **Граничные значения**: 0, 1, пустой список, максимальное значение, отрицательные числа.
    - **Ошибочный ввод**: функция должна вызывать правильное исключение.
    - **Разные входные данные**: несколько разных примеров, а не один.

    ## Структура теста: Arrange — Act — Assert
    1. Подготовить данные. 2. Вызвать функцию. 3. Проверить результат.

    ## TDD
    Test-Driven Development: сначала пишут тест, потом код, который его проходит.

    ## Частые ошибки новичков
    ! Тестировать только «хороший» случай.
    ! Сравнивать float через `==`: используйте `assertAlmostEqual` или `round`.
    ! Тесты, зависящие друг от друга или от порядка запуска.
    """,
    examples=[
        ex("unittest в действии",
           """
           import unittest

           def is_even(n):
               return n % 2 == 0

           class TestEven(unittest.TestCase):
               def test_even(self):
                   self.assertTrue(is_even(4))
               def test_odd(self):
                   self.assertFalse(is_even(7))
               def test_zero_and_negative(self):
                   self.assertTrue(is_even(0))
                   self.assertTrue(is_even(-2))

           suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestEven)
           result = unittest.TextTestRunner(stream=open("test.log", "w"), verbosity=0).run(suite)
           print("Тестов:", result.testsRun, "ошибок:", len(result.failures))
           """,
           ["Модуль тестирования.", "Тестируемая функция.", "Чётность.", "Класс тестов.", "Тест обычного случая…", "…ожидаем True.", "Нечётное…", "…ожидаем False.", "Граничные значения…", "…ноль…", "…и отрицательное.", "Собираем тесты класса.", "Запускаем (подробный отчёт пишется в файл).", "Итог."],
           "Тестов: 3 ошибок: 0",
           "Каждый метод test_… — отдельный тест. В обычном проекте пишут просто unittest.main()."),
        ex("Табличные тесты",
           """
           def grade(score):
               if score >= 90:
                   return 5
               if score >= 75:
                   return 4
               if score >= 60:
                   return 3
               return 2

           cases = [(100, 5), (90, 5), (89, 4), (75, 4), (60, 3), (59, 2), (0, 2)]
           failed = [(s, e, grade(s)) for s, e in cases if grade(s) != e]
           print("Провалено:", failed)
           """,
           ["Функция выставления оценки.", "Порог 90…", "…пять.", "Порог 75…", "…четыре.", "Порог 60…", "…три.", "Иначе два.", "Пары (вход, ожидаемое) — включая границы 90/89, 75, 60/59.", "Собираем провалы.", "Пустой список — все тесты прошли."],
           "Провалено: []",
           "Граничные значения (90 и 89, 60 и 59) ловят самые частые ошибки: > вместо >=."),
    ],
    note=note(
        "Тестирование",
        "Тест — код, автоматически проверяющий правильность другого кода.",
        ["assert условие, \"сообщение\".",
         "unittest.TestCase, методы test_…",
         "assertEqual, assertTrue, assertRaises.",
         "Проверяйте границы: 0, 1, пусто, отрицательные.",
         "Arrange — Act — Assert."],
        """
        class TestX(unittest.TestCase):
            def test_case(self):
                self.assertEqual(f(1), 2)
        """,
        """
        def double(x):
            return x * 2
        assert double(0) == 0
        assert double(-3) == -6
        print("все проверки прошли")
        """,
        "все проверки прошли",
        ["float — через assertAlmostEqual.", "Тесты должны быть независимыми."]),
    tasks=[
        task("l5_09_t1", "easy", "write", "Напишите тесты",
             "Дана функция `absolute(x)` (уже в коде). Допишите минимум 4 проверки `assert`: положительное, отрицательное, ноль и дробное число. Программа должна вывести `OK` после всех assert.",
             "def absolute(x):\n    return x if x >= 0 else -x\n\nassert absolute(5) == 5\nassert absolute(-5) == 5\nassert absolute(0) == 0\nassert absolute(-2.5) == 2.5\nprint('OK')",
             [io("", "OK")],
             ["assert absolute(-5) == 5"], starter="def absolute(x):\n    return x if x >= 0 else -x\n\n# ваши assert\nprint('OK')"),
        task("l5_09_t2", "medium", "write", "unittest для палиндрома",
             "Напишите функцию `is_palindrome(s)` (без учёта регистра и пробелов) и класс `TestPalindrome(unittest.TestCase)` минимум с тремя тестами. Проверка запустит ваши тесты и функцию.",
             "import unittest\n\ndef is_palindrome(s):\n    t = s.replace(' ', '').lower()\n    return t == t[::-1]\n\nclass TestPalindrome(unittest.TestCase):\n    def test_simple(self):\n        self.assertTrue(is_palindrome('шалаш'))\n    def test_phrase(self):\n        self.assertTrue(is_palindrome('А роза упала на лапу Азора'))\n    def test_not(self):\n        self.assertFalse(is_palindrome('python'))",
             [asrt("import unittest, io\nsuite = unittest.defaultTestLoader.loadTestsFromTestCase(TestPalindrome)\nassert suite.countTestCases() >= 3, 'Нужно минимум 3 теста'\nr = unittest.TextTestRunner(stream=io.StringIO()).run(suite)\nassert r.wasSuccessful(), 'Ваши тесты не проходят'\nassert is_palindrome('Казак') and is_palindrome('') and not is_palindrome('ab')")],
             ["Класс наследует unittest.TestCase.", "Методы называются test_..."]),
        task("l5_09_t3", "medium", "fix", "Тест ловит ошибку",
             "Тест показывает, что функция `count_vowels` неверно считает гласные в словах с заглавными буквами. Исправьте функцию.",
             "def count_vowels(s):\n    return sum(1 for ch in s.lower() if ch in 'аеёиоуыэюя')\n\nassert count_vowels('Мама') == 2\nassert count_vowels('ОКНО') == 2\nprint('тесты пройдены')",
             [io("", "тесты пройдены")], ["Заглавные гласные не находятся в строке 'аеёиоуыэюя'.", "Приведите строку к нижнему регистру."],
             starter="def count_vowels(s):\n    return sum(1 for ch in s if ch in 'аеёиоуыэюя')\n\nassert count_vowels('Мама') == 2\nassert count_vowels('ОКНО') == 2\nprint('тесты пройдены')"),
        task("l5_09_t4", "hard", "practical", "Найди баг тестами",
             """
             Функция `median(nums)` (дана) содержит ошибку для одного из случаев. Напишите функцию `find_bug()`, которая возвращает список (входные данные), на котором median возвращает неправильный ответ. Подсказка: проверьте списки разной длины и неотсортированные.
             Затем исправьте median и сохраните исправленную версию под именем `median_fixed`.
             """,
             "def median(nums):\n    nums = sorted(nums)\n    n = len(nums)\n    return nums[n // 2]\n\ndef find_bug():\n    return [1, 2, 3, 4]\n\ndef median_fixed(nums):\n    nums = sorted(nums)\n    n = len(nums)\n    if n % 2:\n        return nums[n // 2]\n    return (nums[n // 2 - 1] + nums[n // 2]) / 2",
             [asrt("import statistics\nb = find_bug()\nassert median(b) != statistics.median(b), 'На этих данных median работает правильно — ищите дальше'"),
              asrt("import statistics\nfor data in ([3, 1, 2], [4, 1, 3, 2], [5], [1, 1, 2, 2], [10, -1]):\n    assert median_fixed(data) == statistics.median(data), data")],
             ["Для чётного количества медиана — среднее двух центральных.", "Начните с [1, 2, 3, 4]."],
             starter="def median(nums):\n    nums = sorted(nums)\n    n = len(nums)\n    return nums[n // 2]\n\ndef find_bug():\n    return []\n\ndef median_fixed(nums):\n    pass"),
        predict("l5_09_t5", "easy", "Что поймает assert", "def area(w, h):\n    return w * h\n\nchecks = [area(2, 3) == 6, area(0, 5) == 0, area(-1, 2) == 2]\nprint(checks)", "[True, True, False]",
                ["Посчитайте каждую площадь."], "area(-1, 2) = -2, а не 2 — тест с отрицательным значением нашёл бы проблему с проверкой данных."),
    ],
    quiz=[
        q("Что делает assert, если условие ложно?", ["Ничего", "Вызывает AssertionError", "Возвращает False"], 1, "assert прерывает выполнение."),
        q("Как называются методы-тесты в unittest?", ["check_…", "test_…", "любое имя"], 1, "unittest ищет методы, начинающиеся с test."),
        q("Что такое граничные значения?", ["Случайные данные", "Значения на краях диапазона: 0, пустой список, порог", "Только большие числа"], 1, "Ошибки чаще всего на границах."),
        q("Какой метод проверяет, что вызвано исключение?", ["assertEqual", "assertRaises", "assertError"], 1, "with self.assertRaises(TypeError): ..."),
    ],
    sources=[docs("unittest — Unit testing framework", "library/unittest.html"), src("pytest documentation", "https://docs.pytest.org/", "MIT License")],
))

L.append(lesson(
    "l5_10", "Отладка кода", 20,
    summary="Поиск ошибок: чтение traceback, print-отладка, logging, pdb.",
    theory="""
    ## Что такое отладка
    **Отладка (debugging)** — поиск и исправление ошибок (багов). Программисты тратят на это больше времени, чем на написание кода, поэтому важно делать это системно.

    ## Алгоритм отладки
    1. **Воспроизвести** ошибку: найти входные данные, на которых она появляется.
    2. **Прочитать сообщение**: traceback снизу вверх — тип ошибки и строка.
    3. **Сузить место**: где значения перестают быть такими, как вы ожидаете?
    4. **Выдвинуть гипотезу** и проверить её.
    5. **Исправить** и написать тест, чтобы ошибка не вернулась.

    ## print-отладка
    Самый простой способ — выводить промежуточные значения:
    ```
    print(f"DEBUG: i={i}, total={total}")
    ```
    f-строка с `=` выводит имя и значение: `print(f"{total=}")` → `total=15`.

    ## logging — «умный print»
    ```
    import logging
    logging.basicConfig(level=logging.DEBUG)
    logging.debug("подробности")
    logging.warning("что-то странное")
    ```
    Уровни: DEBUG, INFO, WARNING, ERROR, CRITICAL. Отладочные сообщения можно отключить одной настройкой, не удаляя код.

    ## Отладчик
    `breakpoint()` останавливает программу (на компьютере), и можно пошагово выполнять код и смотреть переменные (pdb, или отладчик в VS Code/PyCharm).

    ## Метод «резиновой уточки»
    Объясните код построчно вслух (хоть игрушке). Часто ошибка находится в процессе объяснения.

    ## Типичные логические ошибки
    - Off-by-one: `range(1, n)` вместо `range(1, n + 1)`.
    - Неправильный отступ: строка внутри цикла вместо после.
    - `=` и `==`, `and` и `or`.
    - Изменение списка во время перебора.
    - Целочисленное деление `//` вместо `/`.

    ## Частые ошибки новичков
    ! Менять код наугад, не понимая причины.
    ! Исправлять много мест сразу — потом непонятно, что помогло.
    """,
    examples=[
        ex("Отладочный вывод с =",
           """
           def average(nums):
               total = 0
               for n in nums:
                   total += n
               print(f"{total=} {len(nums)=}")
               return total / len(nums)

           print(average([2, 4, 9]))
           """,
           ["Функция среднего.", "Сумма.", "Перебор.", "Накопление.", "Отладочный вывод: имя и значение.", "Результат.", "Вызов."],
           """
           total=15 len(nums)=3
           5.0
           """,
           "f\"{x=}\" выводит выражение и его значение — удобно, чтобы быстро проверить гипотезу."),
        ex("Поиск off-by-one",
           """
           def sum_to(n):
               return sum(range(1, n))

           for n, expected in [(1, 1), (3, 6), (4, 10)]:
               got = sum_to(n)
               mark = "OK" if got == expected else "ОШИБКА"
               print(n, expected, got, mark)
           """,
           ["Функция с ошибкой.", "range не включает n.", "Проверяем несколько случаев…", "…получаем результат…", "…сравниваем с ожиданием…", "…выводим."],
           """
           1 1 0 ОШИБКА
           3 6 3 ОШИБКА
           4 10 6 ОШИБКА
           """,
           "Результат всегда меньше ровно на n — значит, последнее число не включается. Исправление: range(1, n + 1)."),
    ],
    note=note(
        "Отладка",
        "Отладка — систематический поиск и исправление ошибок в программе.",
        ["Воспроизвести → прочитать traceback → сузить → гипотеза → исправить → тест.",
         "print(f\"{x=}\") — имя и значение.",
         "logging.debug/info/warning/error.",
         "breakpoint() — отладчик.",
         "Off-by-one, отступы, = и ==."],
        """
        import logging
        logging.basicConfig(level=logging.DEBUG)
        logging.debug("x=%s", x)
        """,
        """
        x = [1, 2, 3]
        print(f"{len(x)=}, {x[-1]=}")
        """,
        "len(x)=3, x[-1]=3",
        ["Меняйте одно место за раз.", "После исправления — тест."]),
    tasks=[
        task("l5_10_t1", "easy", "fix", "Off-by-one",
             "Функция `squares_up_to(n)` должна возвращать квадраты от 1 до n включительно. Исправьте ошибку.",
             "def squares_up_to(n):\n    return [i * i for i in range(1, n + 1)]",
             [asrt("assert squares_up_to(3) == [1, 4, 9]"), asrt("assert squares_up_to(1) == [1]")], ["range не включает конец."],
             starter="def squares_up_to(n):\n    return [i * i for i in range(1, n)]"),
        task("l5_10_t2", "medium", "fix", "Ошибка отступа",
             "Функция `count_positive(nums)` должна считать положительные числа, но возвращает результат после первой итерации. Исправьте.",
             "def count_positive(nums):\n    count = 0\n    for n in nums:\n        if n > 0:\n            count += 1\n    return count",
             [asrt("assert count_positive([1, -2, 3, 4]) == 3"), asrt("assert count_positive([]) == 0"), asrt("assert count_positive([-1, 5]) == 1")],
             ["Где стоит return относительно цикла?"],
             starter="def count_positive(nums):\n    count = 0\n    for n in nums:\n        if n > 0:\n            count += 1\n        return count"),
        task("l5_10_t3", "medium", "fix", "Удаление во время перебора",
             "Функция `remove_short(words)` должна удалять из списка слова короче 3 букв и возвращать список, но пропускает некоторые. Исправьте (верните новый список).",
             "def remove_short(words):\n    return [w for w in words if len(w) >= 3]",
             [asrt("assert remove_short(['я', 'ты', 'кот', 'он', 'собака']) == ['кот', 'собака']"), asrt("assert remove_short(['a', 'b']) == []")],
             ["Изменять список во время for нельзя.", "Создайте новый список."],
             starter="def remove_short(words):\n    for w in words:\n        if len(w) < 3:\n            words.remove(w)\n    return words"),
        task("l5_10_t4", "hard", "fix", "Три бага",
             """
             Функция `stats(text)` должна возвращать словарь: `words` — число слов, `longest` — самое длинное слово (первое из самых длинных), `avg` — средняя длина слова, округлённая до 2 знаков. Для пустого текста: `{"words": 0, "longest": "", "avg": 0}`. В коде три ошибки — найдите их.
             """,
             'def stats(text):\n    words = text.split()\n    if not words:\n        return {"words": 0, "longest": "", "avg": 0}\n    longest = words[0]\n    for w in words:\n        if len(w) > len(longest):\n            longest = w\n    avg = round(sum(len(w) for w in words) / len(words), 2)\n    return {"words": len(words), "longest": longest, "avg": avg}',
             [asrt("assert stats('я учу python') == {'words': 3, 'longest': 'python', 'avg': 3.33}, stats('я учу python')"), asrt("assert stats('') == {'words': 0, 'longest': '', 'avg': 0}"), asrt("assert stats('ab cd') == {'words': 2, 'longest': 'ab', 'avg': 2.0}")],
             ["Проверьте пустой текст.", "Сравнение >= заменяет первое самое длинное слово.", "Среднее — сумма длин, делённая на количество слов, а не символов."],
             starter='def stats(text):\n    words = text.split(" ")\n    longest = words[0]\n    for w in words:\n        if len(w) >= len(longest):\n            longest = w\n    avg = round(sum(len(w) for w in words) / len(text), 2)\n    return {"words": len(words), "longest": longest, "avg": avg}'),
        predict("l5_10_t5", "easy", "Отладочный вывод", "x = 7\ny = x // 2\nprint(f'{x=} {y=} {x % 2=}')", "x=7 y=3 x % 2=1",
                ["f\"{выражение=}\" выводит само выражение и значение."], "7 // 2 = 3, 7 % 2 = 1."),
    ],
    quiz=[
        q("С чего начинать отладку?", ["Переписать код", "Воспроизвести ошибку и прочитать сообщение", "Удалить строку с ошибкой"], 1, "Сначала понять, где и когда возникает ошибка."),
        q("Что выведет print(f'{a=}') при a = 5?", ["5", "a=5", "{a=}"], 1, "Спецификатор = выводит имя и значение."),
        q("Чем logging лучше print для отладки?", ["Быстрее", "Уровни сообщений, можно отключить без удаления кода", "Ничем"], 1, "Уровень DEBUG можно выключить настройкой."),
        q("Что такое off-by-one?", ["Ошибка на единицу в границах цикла или индекса", "Ошибка памяти", "Синтаксическая ошибка"], 0, "Например, range(1, n) вместо range(1, n + 1)."),
    ],
    sources=[docs("pdb — The Python Debugger", "library/pdb.html"), docs("Logging HOWTO", "howto/logging.html")],
))
