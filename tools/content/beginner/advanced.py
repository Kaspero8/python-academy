"""Уровень 4: итераторы, генераторы, декораторы, with, мини-проект."""
from course_lib import *
from level4_bank import QUIZ as Q, SOURCES as S, TASKS as T

LESSONS = []
L = LESSONS.append

L(lesson(
    "l4_11", "Итераторы: как работает for", 20,
    summary="Заглядываем внутрь цикла. Функции iter и next.",
    theory=r"""
    ## Закладка в книге
    Вы читаете книгу и оставляете закладку. Открыли, прочитали страницу, переложили закладку дальше. Книга та же, а закладка помнит место.

    Список похож на книгу. Закладка называется **итератор**. Функция `iter` ставит закладку в начало, а `next` читает следующий элемент и сдвигает её:
    ```
    colors = ["красный", "синий"]
    it = iter(colors)
    print(next(it))
    print(next(it))
    ```
    Выведется `красный`, потом `синий`.

    ## Страницы кончились
    Третий `next(it)` поднимет ошибку `StopIteration`: читать больше нечего.

    ## Что делает for
    Цикл `for x in colors` на самом деле работает так: берёт `iter(colors)`, вызывает `next`, пока не придёт `StopIteration`, и спокойно останавливается. Вы всё это время пользовались итераторами, просто не видели их.

    ## Одноразовые вещи
    У списка можно попросить новую закладку сколько угодно раз. А `zip`, `map`, `filter` и открытый файл сами и есть закладка. Прошли до конца, и больше ничего нет:
    ```
    m = map(str, [1, 2])
    print(list(m))
    print(list(m))
    ```
    Сначала `['1', '2']`, потом `[]`. Нужны данные дважды? Сохраните в список.

    ## Запасное значение
    `next(it, "конец")` вместо ошибки вернёт второй аргумент.

    ## Зачем это знать
    `next` пригодится, чтобы забрать первую строку файла или первый подходящий элемент. А в следующих уроках мы сделаем собственные итераторы.

    ## Запомните
    - `iter(a)` ставит закладку, `next(it)` читает дальше.
    - Конец это `StopIteration`.
    - `map`, `zip`, `filter`, файл проходят один раз.
    """,
    examples=[
        ex("for вручную", 'it = iter([10, 20])\nwhile True:\n    try:\n        x = next(it)\n    except StopIteration:\n        break\n    print(x)', ["Закладка в начале списка.", "Повторяем.", "Пробуем.", "Берём следующий.", "Кончились?", "Выходим.", "Тело цикла."], "10\n20", "Семь строк делают то же, что for x in [10, 20]: print(x)."),
        ex("Первый подходящий", 'words = ["кот", "жираф", "слон"]\nlong_words = filter(lambda w: len(w) > 3, words)\nprint(next(long_words))\nprint(next(long_words))\nprint(next(long_words, "больше нет"))', ["Слова.", "Отбираем длинные.", "Первое подходящее.", "Следующее.", "Запас на случай, если кончились."], "жираф\nслон\nбольше нет", "next берёт ровно столько элементов, сколько нужно, остальное не проверяется."),
    ],
    note=note("Итератор", "Итератор помнит место и отдаёт элементы по одному.",
              ["it = iter(a) — получить итератор.", "next(it) — следующий элемент.", "next(it, запас) — без ошибки в конце.", "map, zip, filter и файлы одноразовые."],
              "it = iter([1, 2])\nnext(it)", 'it = iter("аб")\nprint(next(it), next(it), next(it, "-"))', "а б -", ["Элементы кончились — StopIteration."]),
    tasks=[
        changed(T["l4_11_t6"], difficulty="easy"), T["l4_11_t1"],
        predict("l4_11_t7", "easy", "Где закладка", 'it = iter([1, 2, 3, 4])\nnext(it)\nnext(it)\nprint(next(it))\nprint(list(it))', "3\n[4]", ["Два элемента уже прочитали."], "list забрал всё, что осталось после третьего элемента."),
        T["l4_11_t2"],
        practical("l4_11_t8", "Соседи", "Напишите функцию `pairs(items)`. Она берёт элементы по два с помощью `iter` и `next` и возвращает список кортежей: `[1, 2, 3, 4]` → `[(1, 2), (3, 4)]`. Если элементов нечётное количество, у последнего пара None.",
                  "def pairs(items):\n    it = iter(items)\n    result = []\n    while True:\n        try:\n            first = next(it)\n        except StopIteration:\n            return result\n        result.append((first, next(it, None)))", ["assert pairs([1, 2, 3, 4]) == [(1, 2), (3, 4)]", "assert pairs('абв') == [('а', 'б'), ('в', None)]", "assert pairs([]) == []"], ["Первый элемент пары берите через next в try.", "Второй через next(it, None): если его нет, получится None."]),
    ],
    quiz=[Q["l4_11"][0], Q["l4_11"][1], Q["l4_11"][3],
          q("Почему второй list(m) для m = map(...) пуст?", ["Это ошибка Python", "map проходит один раз", "list портит данные"], 1, "Закладка уже в конце.")],
    sources=S["l4_11"],
))

L(lesson(
    "l4_11b", "Свой итератор", 25,
    summary="Класс, по которому можно пройти циклом for.",
    theory=r"""
    ## Чего ждёт for
    Циклу нужны два метода:
    - `__iter__` отвечает на `iter(...)` и возвращает итератор;
    - `__next__` отвечает на `next(...)`: отдаёт следующий элемент или поднимает `StopIteration`.

    ## Обратный отсчёт
    ```
    class Countdown:
        def __init__(self, start):
            self.n = start
        def __iter__(self):
            return self
        def __next__(self):
            if self.n == 0:
                raise StopIteration
            self.n -= 1
            return self.n + 1

    for x in Countdown(3):
        print(x)
    ```
    Выведется `3`, `2`, `1`.

    ## По шагам
    - `for` вызывает `__iter__`. Объект сам себе итератор, поэтому возвращает `self`.
    - Дальше `for` раз за разом вызывает `__next__`.
    - Объект помнит место в `self.n`: было 3, стало 2, отдали 3.
    - Когда `n` дошло до нуля, `raise StopIteration`, и цикл закончился.

    ! Если забыть `StopIteration`, цикл будет бесконечным. А если забыть менять `self.n`, он будет вечно отдавать одно и то же.

    ## Можно ли пройти дважды
    Такой объект одноразовый: `n` уже ноль. Чтобы перебирать много раз, `__iter__` должен каждый раз отдавать **новый** итератор. Самое простое: вернуть итератор готового списка.
    ```
    class Team:
        def __init__(self, *names):
            self.names = list(names)
        def __iter__(self):
            return iter(self.names)

    t = Team("Аня", "Ян")
    print(list(t), list(t))
    ```
    Оба раза весь состав. И `__next__` писать не пришлось.

    ## Стоит ли писать самому
    Редко. Через урок вы увидите генераторы: тот же результат в три строки. Но теперь понятно, что у них внутри.

    ## Запомните
    - `__iter__` возвращает итератор, `__next__` следующий элемент.
    - Конец: `raise StopIteration`.
    """,
    examples=[
        ex("Чётные без конца", 'class Even:\n    def __init__(self):\n        self.n = 0\n    def __iter__(self):\n        return self\n    def __next__(self):\n        self.n += 2\n        return self.n\n\nfor x in Even():\n    if x > 6:\n        break\n    print(x)', ["Чётные числа.", "Начало.", "Помним последнее.", "Сам себе итератор.", "Возвращаем себя.", "Следующее число.", "Сдвигаемся.", "Отдаём. Остановки нет.", "Перебираем.", "Останавливаемся сами.", "Выходим.", "Печатаем."], "2\n4\n6", "Итератор может быть бесконечным: числа создаются по одному и память не занимают."),
        ex("Страницы книги", 'class Book:\n    def __init__(self, *pages):\n        self.pages = pages\n    def __iter__(self):\n        return iter(self.pages)\n\nb = Book("начало", "конец")\nfor p in b:\n    print(p)\nprint("конец" in b)', ["Книга.", "Любое число страниц.", "Сохраняем.", "Для цикла.", "Отдаём новый итератор.", "Книга из двух страниц.", "Перебираем.", "Страница.", "in тоже пользуется __iter__."], "начало\nконец\nTrue", "Один метод __iter__, и объект понимают for, in, list и sorted."),
    ],
    note=note("Свой итератор", "Объект с методами __iter__ и __next__ можно перебирать циклом.",
              ["__iter__ возвращает итератор (часто self).", "__next__ возвращает элемент.", "raise StopIteration — элементы кончились.", "return iter(self.items) — перебирать много раз."],
              "def __next__(self):\n    if self.n == 0:\n        raise StopIteration\n    self.n -= 1\n    return self.n", 'class A:\n    def __iter__(self):\n        return iter([1, 2])\n\nprint(list(A()))', "[1, 2]", ["Проще всего вернуть iter(список)."]),
    tasks=[
        fill("l4_11b_t1", "easy", "До пяти", "Допишите остановку и возврат.", 'class Five:\n    def __init__(self):\n        self.n = 0\n    def __iter__(self):\n        return self\n    def __next__(self):\n        if self.n == 5:\n            raise ___\n        self.n += 1\n        return ___\n\nprint(list(Five()))', 'class Five:\n    def __init__(self):\n        self.n = 0\n    def __iter__(self):\n        return self\n    def __next__(self):\n        if self.n == 5:\n            raise StopIteration\n        self.n += 1\n        return self.n\n\nprint(list(Five()))', [("", "[1, 2, 3, 4, 5]")], ["Ошибка, которой заканчивается перебор.", "Отдаём текущее число."]),
        predict("l4_11b_t2", "easy", "Перебор объекта", 'class Bag:\n    def __init__(self):\n        self.items = ["ключ", "мяч"]\n    def __iter__(self):\n        return iter(self.items)\n\nfor x in Bag():\n    print(len(x))', "4\n3", ["В цикл приходят слова из списка."], "__iter__ отдал итератор списка."),
        write("l4_11b_t3", "easy", "Плейлист", "Создайте класс `Playlist` с методом `add(song)`. По объекту можно пройти циклом, и песни идут в порядке добавления.", "class Playlist:\n    def __init__(self):\n        self.songs = []\n    def add(self, song):\n        self.songs.append(song)\n    def __iter__(self):\n        return iter(self.songs)", ["p = Playlist()\np.add('А')\np.add('Б')\nassert list(p) == ['А', 'Б']\nassert list(p) == ['А', 'Б'], 'Перебрать можно несколько раз'"], ["Верните iter(self.songs)."]),
        T["l4_11_t3"], T["l4_11_t4"],
        changed(T["l4_11_t5"], solution="class Pages:\n    def __init__(self, items, size):\n        self.items = list(items)\n        self.size = size\n    def __iter__(self):\n        pages = []\n        for i in range(0, len(self.items), self.size):\n            pages.append(self.items[i:i + self.size])\n        return iter(pages)"),
    ],
    quiz=[Q["l4_11"][2],
          q("Что будет, если никогда не поднимать StopIteration?", ["Цикл бесконечный", "Ошибка при создании", "Цикл пройдёт один раз"], 0, "for не узнает, что пора остановиться."),
          q("Как позволить перебирать объект много раз?", ["Вернуть из __iter__ новый итератор", "Вернуть self", "Никак"], 0, "Например, iter(self.items)."),
          qt("Что выведет код?", "6", "sum перебрал объект.", code="class A:\n    def __iter__(self):\n        return iter([1, 2, 3])\n\nprint(sum(A()))")],
    sources=S["l4_11"],
))

L(lesson(
    "l4_12", "Генераторы: yield", 25,
    summary="Функция, которая отдаёт значения по одному и засыпает между ними.",
    theory=r"""
    ## Не всё сразу
    Книга рецептов на тысячу страниц тяжёлая. Удобнее, когда вам присылают по одному рецепту в день: сделали, попросили следующий. Обычная функция отдаёт всю книгу разом через `return`. **Генератор** присылает по странице.

    ## Слово yield
    ```
    def three():
        yield "раз"
        yield "два"
        yield "три"

    for x in three():
        print(x)
    ```
    `yield` значит «выдать». Функция отдаёт значение и **засыпает** на этой строке. Попросят следующее, проснётся и продолжит с того же места. Все её переменные при этом сохраняются.

    ## Посмотрим на сон
    ```
    def steps():
        print("проснулся")
        yield 1
        print("снова проснулся")
        yield 2

    g = steps()
    print("создан")
    print(next(g))
    print(next(g))
    ```
    Первым появится `создан`! Вызов `steps()` ничего не выполнил, только приготовил генератор. Работа началась с первого `next`.

    ## Обычно yield в цикле
    ```
    def squares(n):
        for i in range(1, n + 1):
            yield i * i

    print(list(squares(4)))
    ```
    Ответ `[1, 4, 9, 16]`. Сравните с итератором из прошлого урока: ни класса, ни `__next__`, ни `StopIteration`. Когда функция заканчивается, генератор останавливается сам.

    ## Без конца
    ```
    def numbers():
        n = 1
        while True:
            yield n
            n += 1

    for x in numbers():
        if x > 3:
            break
        print(x)
    ```
    Бесконечный цикл здесь безопасен: число создаётся, только когда его попросили.

    ## Частая ошибка
    ! Написать `return` вместо `yield`. Функция закончится на первом же элементе.

    ## Запомните
    - `yield` отдаёт значение и ждёт.
    - Вызов функции с `yield` даёт генератор, его перебирают в `for` или через `next`.
    - Как и другие итераторы, он одноразовый.
    """,
    examples=[
        ex("Билеты по одному", 'def tickets(prefix, count):\n    for i in range(1, count + 1):\n        yield f"{prefix}-{i:03}"\n\nt = tickets("A", 100)\nprint(next(t))\nprint(next(t))\nprint(len(list(t)))', ["Номера билетов.", "Счётчик.", "Отдаём один билет, номер из трёх цифр.", "Готовим сто билетов, но пока не создаём.", "Первый.", "Второй.", "Сколько осталось."], "A-001\nA-002\n98", "Два билета уже отдали, list забрал остальные 98."),
        ex("Нарастающая сумма", 'def running(nums):\n    total = 0\n    for x in nums:\n        total += x\n        yield total\n\nprint(list(running([5, 3, 2])))', ["Получаем числа.", "Копилка.", "Перебираем.", "Прибавляем.", "Отдаём, сколько накопилось к этому моменту.", "Собираем в список."], "[5, 8, 10]", "Переменная total не пропадает, пока генератор спит."),
    ],
    note=note("Генератор", "Функция с yield отдаёт значения по одному и помнит, где остановилась.",
              ["yield x — отдать и заснуть.", "Вызов не выполняет код, а создаёт генератор.", "Перебор: for или next().", "Генератор проходит один раз."],
              "def squares(n):\n    for i in range(n):\n        yield i * i", "def g():\n    yield 1\n    yield 2\n\nprint(list(g()))", "[1, 2]", ["while True с yield безопасен."]),
    tasks=[
        changed(T["l4_12_t6"], difficulty="easy"), T["l4_12_t1"], changed(T["l4_12_t2"], difficulty="easy"), T["l4_12_t4"], T["l4_12_t3"],
        practical("l4_12_t7", "График платежей", "Напишите генератор `payments(debt, pay)`: каждый месяц он отдаёт кортеж (номер месяца, сколько осталось после платежа). Последний платёж может быть меньше, остаток не бывает отрицательным. Когда остаток 0, генератор заканчивается.",
                  "def payments(debt, pay):\n    month = 0\n    while debt > 0:\n        month += 1\n        debt = max(0, debt - pay)\n        yield month, debt", ["assert list(payments(100, 40)) == [(1, 60), (2, 20), (3, 0)]", "assert list(payments(0, 10)) == []", "g = payments(10 ** 9, 1)\nassert next(g) == (1, 10 ** 9 - 1), 'Отдавайте значения по одному'"], ["Цикл while debt > 0.", "yield month, debt отдаёт кортеж."]),
    ],
    quiz=[Q["l4_12"][0], Q["l4_12"][2],
          q("Когда начнёт выполняться код генератора?", ["При вызове функции", "При первом next или в цикле", "При импорте"], 1, "Вызов только создаёт генератор."),
          qt("Что выведет код?", "3", "1 + 2.", code="def g():\n    yield 1\n    yield 2\n\nprint(sum(g()))")],
    sources=S["l4_12"],
))

L(lesson(
    "l4_12b", "Генераторы в скобках и цепочки", 20,
    summary="Короткая запись генератора и конвейер из нескольких.",
    theory=r"""
    ## Почти как включение
    Списковое включение пишут в квадратных скобках. Поставьте круглые, и получится генератор:
    ```
    squares = (x * x for x in range(1, 4))
    print(next(squares))
    print(list(squares))
    ```
    Сначала `1`, потом остальное: `[4, 9]`. Список создаёт все элементы сразу, генератор по одному.

    ## Вы это уже писали
    В `any(x > 0 for x in a)` и `sum(p.price for p in goods)` внутри скобок стоит именно генератор. Лишний список не создаётся. Если данных миллион, разница заметна.

    ## Что выбрать
    - Нужно пройти один раз и сложить, проверить, найти: генератор.
    - Нужно вернуться к данным, взять по индексу, узнать длину: список.

    ## Конвейер
    Генераторы можно соединять. Один читает, второй отбирает, третий меняет:
    ```
    def clean(lines):
        for line in lines:
            yield line.strip()

    def not_empty(lines):
        for line in lines:
            if line:
                yield line

    text = ["  а ", "", " б"]
    print(list(not_empty(clean(text))))
    ```
    Ответ `['а', 'б']`. Каждая строка проходит весь путь и только потом берётся следующая. Как на заводе: одна бутылка моется, другая в это время уже закрывается крышкой. Каждый шаг короткий и понятный.

    ## yield from
    Чтобы отдать все элементы другого набора, вместо цикла пишут `yield from`:
    ```
    def all_items():
        yield from [1, 2]
        yield from "аб"

    print(list(all_items()))
    ```
    Получим `[1, 2, 'а', 'б']`.

    ## Запомните
    - `(x for x in a)` это генератор, `[x for x in a]` это список.
    - Генераторы удобно соединять в цепочку.
    """,
    examples=[
        ex("Сумма без списка", 'prices = ["100", "250", "abc", "50"]\ntotal = sum(int(p) for p in prices if p.isdigit())\nprint(total)', ["Среди цен есть мусор.", "Отбираем числа, превращаем и сразу складываем.", "Результат."], "400", "Условие в конце работает так же, как во включении."),
        ex("Числа из текста", 'def words(text):\n    for w in text.split():\n        yield w.strip(".,")\n\ndef numbers(items):\n    for w in items:\n        if w.isdigit():\n            yield int(w)\n\nprint(list(numbers(words("Купил 3 яблока, 10 груш."))))', ["Первый шаг: слова без знаков.", "Режем текст.", "Отдаём чистое слово.", "Второй шаг: только числа.", "Перебираем то, что пришло.", "Это число?", "Отдаём.", "Соединили оба шага."], "[3, 10]", "Каждый шаг можно проверить отдельно и использовать в другом месте."),
    ],
    note=note("Генераторные выражения", "Круглые скобки вместо квадратных: элементы создаются по одному.",
              ["(x * 2 for x in a) — генератор.", "sum(x * 2 for x in a) — вторые скобки не нужны.", "yield from a — отдать все элементы a.", "Генераторы соединяют: b(a(данные))."],
              "total = sum(int(x) for x in parts)", "g = (n * 10 for n in [1, 2])\nprint(next(g), next(g))\nprint(sum(x for x in range(4)))", "10 20\n6", ["Нужны индексы или len() — берите список."]),
    tasks=[
        fill("l4_12b_t1", "easy", "Сумма длин", "Сложите длины слов без создания списка.", 'words = ["кот", "слон"]\nprint(___(___ for w in words))', 'words = ["кот", "слон"]\nprint(sum(len(w) for w in words))', [("", "7")], ["Функция сложения и длина слова."]),
        predict("l4_12b_t2", "easy", "Второй раз", "g = (x for x in [1, 2, 3])\nprint(sum(g))\nprint(sum(g))", "6\n0", ["Генератор одноразовый."], "Во второй раз элементов уже не осталось, сумма пустоты равна 0."),
        write("l4_12b_t3", "easy", "Все страницы", "Напишите генератор `join_all(*lists)`, который по очереди отдаёт все элементы всех переданных списков.", "def join_all(*lists):\n    for items in lists:\n        yield from items", ["assert list(join_all([1, 2], [3], [])) == [1, 2, 3]", "assert list(join_all()) == []"], ["Цикл по lists, внутри yield from."]),
        write("l4_12b_t4", "medium", "Самое длинное число", "Прочитайте слова через пробел. Среди слов из одних цифр найдите наибольшее число и выведите его, а если таких нет, выведите `нет`. Передайте `max` генератор и второй аргумент `default=None`.", 's = input().split()\nbest = max((int(w) for w in s if w.isdigit()), default=None)\nprint("нет" if best is None else best)', [("дом 12 улица 7", "12"), ("нет чисел", "нет"), ("5", "5", True)], ["max(..., default=None) не упадёт на пустом наборе.", "Когда аргументов несколько, генератор берут в скобки."]),
        T["l4_12_t5"],
    ],
    quiz=[Q["l4_12"][1], Q["l4_12"][3],
          q("Что выбрать, если нужен элемент по индексу?", ["Генератор", "Список"], 1, "У генератора индексов нет."),
          qt("Что выведет код?", "4", "Первый элемент уже взяли.", code="g = (x * x for x in [1, 2, 3])\nnext(g)\nprint(next(g))")],
    sources=S["l4_12"],
))

L(lesson(
    "l4_13", "Декоратор: обёртка для функции", 25,
    summary="Добавить действие до и после функции, не трогая её код.",
    theory=r"""
    ## Подарочная упаковка
    Внутри коробки та же игрушка, но сверху бумага и бант. **Декоратор** заворачивает функцию: она работает как прежде, а вокруг появляется что-то новое.

    ## Вспомним две вещи
    Функцию можно передать в другую функцию и вернуть из неё. Имя без скобок это сама функция. Этого достаточно.

    ## Собираем обёртку
    ```
    def polite(func):
        def wrapper():
            print("Здравствуйте!")
            func()
            print("До свидания!")
        return wrapper

    def tell_time():
        print("Сейчас полдень")

    tell_time = polite(tell_time)
    tell_time()
    ```
    На экране три строки: приветствие, время, прощание.

    ## Медленно, по шагам
    - `polite` получает функцию `tell_time` в параметр `func`.
    - Внутри создаётся новая функция `wrapper`, «обёртка». Она здоровается, вызывает старую и прощается.
    - `return wrapper` отдаёт новую функцию. Без скобок, потому что выполнять её рано.
    - Имя `tell_time` теперь указывает на обёртку.
    - Вызываем `tell_time()` и на самом деле запускаем `wrapper`.

    ## Короткая запись
    Строку `tell_time = polite(tell_time)` заменяют значком `@`:
    ```
    def polite(func):
        def wrapper():
            print("Здравствуйте!")
            func()
            print("До свидания!")
        return wrapper

    @polite
    def tell_time():
        print("Сейчас полдень")

    tell_time()
    ```
    Значит это ровно то же самое. Вот что скрывалось за `@property`.

    ## Зачем это нужно
    Одну обёртку можно надеть на десять функций: замерить время, записать в журнал, проверить права. Сами функции при этом не меняются.

    ## Частые ошибки
    ! `return wrapper()` со скобками. Обёртка выполнится сразу, а вместо функции вернётся `None`.
    ! Забыть вызвать `func()` внутри. Тогда исходная функция не сработает вовсе.

    ## Запомните
    - Декоратор получает функцию и возвращает новую.
    - `@polite` над `def f` значит `f = polite(f)`.
    > Перечитайте пример два раза и запустите его в песочнице. Декораторы редко понятны с первого взгляда, это нормально.
    """,
    examples=[
        ex("Повторить дважды", 'def twice(func):\n    def wrapper():\n        func()\n        func()\n    return wrapper\n\n@twice\ndef hop():\n    print("прыг")\n\nhop()', ["Декоратор.", "Новая функция.", "Первый раз.", "Второй раз.", "Отдаём обёртку.", "Надеваем на hop.", "Обычная функция.", "Одно действие.", "Запускаем один раз, а прыгаем дважды."], "прыг\nпрыг", "В самой функции hop про повтор ничего не написано."),
        ex("Две функции, один декоратор", 'def loud(func):\n    def wrapper():\n        return func().upper() + "!"\n    return wrapper\n\n@loud\ndef hello():\n    return "привет"\n\n@loud\ndef bye():\n    return "пока"\n\nprint(hello(), bye())', ["Декоратор для функций, которые возвращают текст.", "Обёртка.", "Берём ответ, меняем и возвращаем.", "Отдаём обёртку.", "Надеваем.", "Первая функция.", "Её ответ.", "Надеваем ещё раз.", "Вторая.", "Её ответ.", "Оба ответа изменились."], "ПРИВЕТ! ПОКА!", "Если функция что-то возвращает, обёртка тоже должна вернуть результат."),
    ],
    note=note("Декоратор", "Декоратор получает функцию и возвращает новую, с добавкой.",
              ["def deco(func): внутри def wrapper(): и return wrapper.", "@deco над def f — это f = deco(f).", "Внутри wrapper вызовите func().", "return wrapper без скобок."],
              "def deco(func):\n    def wrapper():\n        print(\"до\")\n        func()\n        print(\"после\")\n    return wrapper", 'def star(func):\n    def wrapper():\n        return "*" + func() + "*"\n    return wrapper\n\n@star\ndef f():\n    return "ок"\n\nprint(f())', "*ок*", ["Функция без изменений, меняется только обёртка."]),
    tasks=[
        changed(T["l4_13_t6"], difficulty="easy"),
        predict("l4_13_t7", "easy", "В каком порядке", 'def deco(func):\n    def wrapper():\n        print("1")\n        func()\n        print("3")\n    return wrapper\n\n@deco\ndef f():\n    print("2")\n\nf()', "1\n2\n3", ["Сначала выполняется начало обёртки."], "Функция f оказалась внутри обёртки."),
        write("l4_13_t8", "easy", "Восклицание", "Напишите декоратор `excited`. Функция без параметров возвращает строку, а декорированная должна возвращать её с `!!!` на конце.", 'def excited(func):\n    def wrapper():\n        return func() + "!!!"\n    return wrapper', ["@excited\ndef hi():\n    return 'Привет'\nassert hi() == 'Привет!!!'"], ["Внутри wrapper: return func() + \"!!!\""]),
        fix("l4_13_t9", "medium", "Лишние скобки", "Программа падает: `'NoneType' object is not callable`. Исправьте декоратор.", 'def line(func):\n    def wrapper():\n        func()\n        print("------")\n    return wrapper()\n\n@line\ndef title():\n    print("Отчёт")\n\ntitle()', 'def line(func):\n    def wrapper():\n        func()\n        print("------")\n    return wrapper\n\n@line\ndef title():\n    print("Отчёт")\n\ntitle()', [("", "Отчёт\n------")], ["Нужно вернуть саму функцию, а не результат её вызова."]),
        T["l4_13_t4"],
        practical("l4_13_t10", "Только один раз", "Напишите декоратор `once` для функций без параметров: функция выполняется только при первом вызове, а потом возвращается запомненный результат.",
                  "def once(func):\n    results = []\n    def wrapper():\n        if not results:\n            results.append(func())\n        return results[0]\n    return wrapper", ["log = []\n@once\ndef load():\n    log.append(1)\n    return 'данные'\nassert load() == 'данные'\nassert load() == 'данные'\nassert log == [1], 'Функция должна выполниться один раз'", "@once\ndef nothing():\n    return None\nassert nothing() is None and nothing() is None"], ["Заведите список results внутри once, но снаружи wrapper.", "Если он пуст, вызовите функцию и сохраните ответ."]),
    ],
    quiz=[Q["l4_13"][0],
          q("Что возвращает декоратор?", ["Результат функции", "Новую функцию", "Строку"], 1, "Поэтому return wrapper без скобок."),
          q("Меняется ли код самой функции?", ["Да", "Нет, её только заворачивают"], 1, "Декоратор работает снаружи."),
          qt("Что выведет код?", "10", "Обёртка вернула 5 * 2.", code="def d(f):\n    def w():\n        return f() * 2\n    return w\n\n@d\ndef five():\n    return 5\n\nprint(five())")],
    sources=S["l4_13"],
))

L(lesson(
    "l4_13b", "Декоратор для функций с аргументами", 20,
    summary="Обёртка, которая подходит любой функции: *args и **kwargs.",
    theory=r"""
    ## Обёртка не ждёт аргументов
    ```
    def log(func):
        def wrapper():
            print("вызов")
            return func()
        return wrapper
    ```
    Наденем её на `def add(a, b)` и вызовем `add(2, 3)`. Получим `TypeError`: теперь вызывается `wrapper`, а у него в скобках пусто.

    ## Принять всё и передать дальше
    Мы не знаем заранее, сколько аргументов будет. Помните `*args` и `**kwargs`? Они соберут всё:
    ```
    def log(func):
        def wrapper(*args, **kwargs):
            print("вызов с", args)
            return func(*args, **kwargs)
        return wrapper

    @log
    def add(a, b):
        return a + b

    print(add(2, 3))
    ```
    Выведется `вызов с (2, 3)`, потом `5`.
    - В `def wrapper(*args, **kwargs)` звёздочки **собирают** аргументы.
    - В `func(*args, **kwargs)` **раскладывают** их обратно.

    Обёртка похожа на почтальона: посылку не открывает, просто передаёт адресату.

    ## Не потеряйте ответ
    ! Самая частая ошибка: забыть `return` перед `func(...)`. Функция посчитает, но наружу уйдёт `None`.

    ## Заготовка
    Почти любой декоратор начинается одинаково:
    ```
    def deco(func):
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            return result
        return wrapper
    ```
    Дальше дописываете своё до или после вызова.

    ## Имя функции
    `func.__name__` даёт имя функции строкой. Пригодится для журнала.

    ## Память у обёртки
    Функции можно дать атрибут, как объекту: `wrapper.calls = 0`. Так декоратор хранит счётчик.

    ## Запомните
    - `wrapper(*args, **kwargs)` подходит любой функции.
    - `return func(*args, **kwargs)` не забываем.
    """,
    examples=[
        ex("Журнал вызовов", 'def log(func):\n    def wrapper(*args, **kwargs):\n        result = func(*args, **kwargs)\n        print(f"{func.__name__}{args} = {result}")\n        return result\n    return wrapper\n\n@log\ndef power(x, n=2):\n    return x ** n\n\npower(3)\npower(2, 5)', ["Декоратор.", "Принимаем любые аргументы.", "Вызываем настоящую функцию.", "Имя, аргументы и ответ.", "Отдаём ответ.", "Возвращаем обёртку.", "Надеваем.", "Обычная функция.", "Степень.", "С одним аргументом.", "С двумя."], "power(3,) = 9\npower(2, 5) = 32", "Запись (3,) это кортеж из одного элемента."),
        ex("Проверка аргументов", 'def positive(func):\n    def wrapper(*args):\n        if any(a < 0 for a in args):\n            raise ValueError("нужны числа от нуля")\n        return func(*args)\n    return wrapper\n\n@positive\ndef area(w, h):\n    return w * h\n\nprint(area(2, 3))\ntry:\n    area(-1, 5)\nexcept ValueError as e:\n    print(e)', ["Не пускаем отрицательные.", "Все аргументы в кортеже.", "Есть меньше нуля?", "Отказываем.", "Иначе вызываем функцию.", "Возвращаем обёртку.", "Надеваем.", "Площадь.", "Без проверок внутри.", "Обычный вызов.", "Плохой.", "Сработает обёртка.", "Ловим.", "Показываем."], "6\nнужны числа от нуля", "Ту же проверку можно надеть на другие функции одной строкой."),
    ],
    note=note("Декоратор с *args", "Обёртка принимает любые аргументы и передаёт их функции.",
              ["def wrapper(*args, **kwargs):", "return func(*args, **kwargs)", "func.__name__ — имя функции.", "wrapper.calls = 0 — атрибут для счётчика."],
              "def deco(func):\n    def wrapper(*args, **kwargs):\n        return func(*args, **kwargs)\n    return wrapper", 'def plus_one(func):\n    def wrapper(*args):\n        return func(*args) + 1\n    return wrapper\n\n@plus_one\ndef add(a, b):\n    return a + b\n\nprint(add(2, 3))', "6", ["Получили None — забыли return."]),
    tasks=[
        fill("l4_13b_t1", "easy", "Любые аргументы", "Допишите обёртку.", 'def stars(func):\n    def wrapper(___):\n        print("***")\n        return func(___)\n    return wrapper\n\n@stars\ndef add(a, b):\n    return a + b\n\nprint(add(2, 5))', 'def stars(func):\n    def wrapper(*args):\n        print("***")\n        return func(*args)\n    return wrapper\n\n@stars\ndef add(a, b):\n    return a + b\n\nprint(add(2, 5))', [("", "***\n7")], ["Одна и та же запись со звёздочкой в обоих местах."]),
        T["l4_13_t1"],
        predict("l4_13b_t2", "easy", "Какой ответ", 'def limit(func):\n    def wrapper(*args):\n        return min(func(*args), 10)\n    return wrapper\n\n@limit\ndef mul(a, b):\n    return a * b\n\nprint(mul(2, 3))\nprint(mul(5, 5))', "6\n10", ["Обёртка не даёт ответу стать больше 10."], "25 заменилось на 10."),
        T["l4_13_t2"], T["l4_13_t3"],
        practical("l4_13b_t3", "Память", "Напишите декоратор `memo` для функций с обычными аргументами: он запоминает ответы в словаре, где ключ это кортеж аргументов. При повторном вызове с теми же аргументами функция не выполняется.",
                  "def memo(func):\n    cache = {}\n    def wrapper(*args):\n        if args not in cache:\n            cache[args] = func(*args)\n        return cache[args]\n    return wrapper", ["log = []\n@memo\ndef add(a, b):\n    log.append((a, b))\n    return a + b\nassert add(1, 2) == 3\nassert add(1, 2) == 3\nassert add(5, 5) == 10\nassert log == [(1, 2), (5, 5)], log"], ["Словарь cache создайте внутри memo, снаружи wrapper.", "args это кортеж, он может быть ключом."]),
    ],
    quiz=[Q["l4_13"][2],
          q("Что делают звёздочки в func(*args)?", ["Собирают аргументы", "Раскладывают кортеж на аргументы", "Умножают"], 1, "Собирают они в def."),
          q("Как узнать имя функции внутри декоратора?", ["func.__name__", "func.name()", "str(func)"], 0, "Это строка с именем."),
          qt("Что выведет код?", "7", "Обёртка добавила 1 к 6.", code="def d(f):\n    def w(*a):\n        return f(*a) + 1\n    return w\n\n@d\ndef mul(a, b):\n    return a * b\n\nprint(mul(2, 3))")],
    sources=S["l4_13"],
))

L(lesson(
    "l4_13c", "Декоратор с настройкой и готовые декораторы", 25,
    summary="@repeat(3), functools.wraps и память одной строкой.",
    theory=r"""
    ## Настраиваемая обёртка
    Хотим писать `@repeat(3)` или `@repeat(10)`. Значит, `repeat(3)` должен вернуть декоратор. Добавляется ещё один этаж:
    ```
    def repeat(times):
        def decorator(func):
            def wrapper(*args):
                for i in range(times):
                    func(*args)
            return wrapper
        return decorator

    @repeat(3)
    def knock():
        print("тук")

    knock()
    ```
    - `repeat` получает настройку `times`.
    - `decorator` получает функцию.
    - `wrapper` получает аргументы и работает.
    Каждый этаж возвращает следующий. Магазин упаковок: сначала вы выбираете бумагу, потом отдаёте подарок.

    ## Потерянное имя
    После обёртки `knock.__name__` станет `wrapper`. Для справки и журналов это неудобно. Исправляет готовый помощник:
    ```
    from functools import wraps

    def deco(func):
        @wraps(func)
        def wrapper(*args):
            return func(*args)
        return wrapper

    @deco
    def hello():
        return 1

    print(hello.__name__)
    ```
    Снова `hello`. Привычка ставить `@wraps(func)` хорошая, хотя без неё код тоже работает.

    ## Готовая память
    Числа Фибоначчи рекурсией считаются долго: одно и то же вычисляется тысячи раз. Декоратор `lru_cache` запоминает ответы:
    ```
    from functools import lru_cache

    @lru_cache
    def fib(n):
        if n < 2:
            return n
        return fib(n - 1) + fib(n - 2)

    print(fib(80))
    ```
    Без него вы бы ждали годы, а с ним ответ `23416728348467685` появляется сразу.

    ## Запомните
    - Декоратор с настройкой это три функции друг в друге.
    - `@wraps(func)` сохраняет имя.
    - `@lru_cache` запоминает ответы.
    """,
    examples=[
        ex("Рамка из любого символа", 'def frame(symbol):\n    def decorator(func):\n        def wrapper(*args):\n            print(symbol * 6)\n            func(*args)\n            print(symbol * 6)\n        return wrapper\n    return decorator\n\n@frame("#")\ndef say(text):\n    print(text)\n\nsay("Привет")', ["Настройка.", "Сам декоратор.", "Обёртка.", "Верх рамки.", "Функция.", "Низ рамки.", "Отдаём обёртку.", "Отдаём декоратор.", "Рамка из решёток.", "Обычная функция.", "Печать.", "Вызываем."], "######\nПривет\n######", "Замените \"#\" на \"*\", и рамка изменится."),
        ex("Сколько раз считали", 'from functools import lru_cache\n\ncalls = []\n\n@lru_cache\ndef slow_square(n):\n    calls.append(n)\n    return n * n\n\nfor n in [4, 4, 4, 5]:\n    slow_square(n)\nprint(calls)', ["Готовый декоратор.", "Сюда запишем настоящие вычисления.", "Включаем память.", "Функция.", "Отмечаем, что считали.", "Ответ.", "Четыре вызова.", "Просим квадрат.", "Считали только дважды."], "[4, 5]", "Для повторных вызовов ответ взяли из памяти."),
    ],
    note=note("Декоратор с настройкой", "Функция, которая по настройке создаёт декоратор.",
              ["def repeat(n): → def decorator(func): → def wrapper(*args):", "from functools import wraps, lru_cache", "@wraps(func) — сохранить имя функции.", "@lru_cache — запоминать ответы."],
              "@repeat(3)\ndef knock():\n    ...", 'def add(n):\n    def decorator(func):\n        def wrapper(*a):\n            return func(*a) + n\n        return wrapper\n    return decorator\n\n@add(100)\ndef one():\n    return 1\n\nprint(one())', "101", ["lru_cache не подходит, если аргументы — списки."]),
    tasks=[
        fill("l4_13c_t1", "easy", "Быстрый Фибоначчи", "Включите память для функции.", 'from functools import ___\n\n@___\ndef fib(n):\n    if n < 2:\n        return n\n    return fib(n - 1) + fib(n - 2)\n\nprint(fib(50))', 'from functools import lru_cache\n\n@lru_cache\ndef fib(n):\n    if n < 2:\n        return n\n    return fib(n - 1) + fib(n - 2)\n\nprint(fib(50))', [("", "12586269025")], ["Готовый декоратор из модуля functools."]),
        predict("l4_13c_t2", "easy", "Сколько раз", 'def repeat(times):\n    def decorator(func):\n        def wrapper():\n            for i in range(times):\n                func()\n        return wrapper\n    return decorator\n\n@repeat(2)\ndef hi():\n    print("ку")\n\nhi()\nprint("всё")', "ку\nку\nвсё", ["times равно 2."], "Один вызов hi() запустил функцию дважды."),
        write("l4_13c_t3", "easy", "Сохранить имя", "Напишите декоратор `same(func)`, который ничего не меняет в работе функции и сохраняет её имя с помощью `wraps`.", "from functools import wraps\n\ndef same(func):\n    @wraps(func)\n    def wrapper(*args, **kwargs):\n        return func(*args, **kwargs)\n    return wrapper", ["@same\ndef add(a, b):\n    return a + b\nassert add(1, b=2) == 3\nassert add.__name__ == 'add', add.__name__\nassert hasattr(add, '__wrapped__'), 'Нужна обёртка с wraps'"], ["@wraps(func) ставится над wrapper."]),
        write("l4_13c_t4", "medium", "Добавка", "Напишите декоратор с настройкой `suffix(text)`: он дописывает text к строке, которую вернула функция.", "def suffix(text):\n    def decorator(func):\n        def wrapper(*args):\n            return func(*args) + text\n        return wrapper\n    return decorator", ["@suffix(' руб.')\ndef price(n):\n    return str(n)\nassert price(5) == '5 руб.'", "@suffix('!')\ndef hi():\n    return 'Привет'\nassert hi() == 'Привет!'"], ["Три функции друг в друге: suffix, decorator, wrapper."]),
        changed(T["l4_13_t5"], solution="from functools import wraps\n\ndef retry(times):\n    def decorator(func):\n        @wraps(func)\n        def wrapper(*args, **kwargs):\n            for i in range(1, times + 1):\n                try:\n                    return func(*args, **kwargs)\n                except Exception:\n                    if i == times:\n                        raise\n        return wrapper\n    return decorator", hints=["Три этажа: retry(times), decorator(func), wrapper(*args, **kwargs).", "В цикле пробуйте return func(...). Если получилось, функция сразу закончится.", "В except на последней попытке напишите raise без слов: он повторит ту же ошибку."]),
    ],
    quiz=[Q["l4_13"][1], Q["l4_13"][3],
          q("Что должен вернуть repeat(3)?", ["Число", "Декоратор", "Результат функции"], 1, "Его и применит значок @."),
          qt("Что выведет код?", "wrapper", "Без wraps имя берётся у обёртки.", code="def d(f):\n    def wrapper():\n        return f()\n    return wrapper\n\n@d\ndef hello():\n    pass\n\nprint(hello.__name__)")],
    sources=S["l4_13"],
))

L(lesson(
    "l4_14", "Как работает with", 25,
    summary="Свой объект для with: код на входе и код на выходе.",
    theory=r"""
    ## Дверь, которая закрывается сама
    С файлами вы писали `with open(...) as f:`, и файл закрывался сам. Так можно не только с файлами. Всё, что нужно начать и обязательно закончить, подходит: включить и выключить, занять и освободить.

    ## Два метода
    ```
    class Door:
        def __enter__(self):
            print("открыли")
            return self
        def __exit__(self, exc_type, exc, tb):
            print("закрыли")

    with Door():
        print("вошли")
    ```
    Порядок: `открыли`, `вошли`, `закрыли`.
    - `__enter__` выполняется на входе. То, что он вернёт, попадёт в переменную после `as`.
    - `__exit__` выполняется на выходе. Всегда, даже если внутри случилась ошибка.

    Объект с такими методами называют **контекстным менеджером**.

    ## Три странных параметра
    `exc_type`, `exc`, `tb` рассказывают об ошибке: её тип, сама ошибка и место. Если всё прошло хорошо, все три равны `None`. Чаще всего они вам не понадобятся, но написать их надо.
    ```
    class Safe:
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc, tb):
            if exc_type is not None:
                print("была ошибка:", exc)
            return True

    with Safe():
        print(1 / 0)
    print("живём дальше")
    ```

    ## Что возвращает __exit__
    - `True`: ошибка считается обработанной, программа идёт дальше.
    - `False` или ничего: ошибка летит дальше, как обычно. Обычно так и надо.
    ! Прятать все ошибки подряд опасно, как и голый `except`. Проверяйте тип: `issubclass(exc_type, ValueError)` скажет, относится ли ошибка к `ValueError`.

    ## Полезное для словаря
    В одной задаче нужно вернуть словарю старое содержимое. `d.clear()` очищает его, `d.update(other)` добавляет все пары из другого словаря.

    ## Запомните
    - `__enter__` на входе, `__exit__` на выходе.
    - `__exit__` сработает и при ошибке.
    """,
    examples=[
        ex("Отступ в выводе", 'class Block:\n    def __init__(self, title):\n        self.title = title\n    def __enter__(self):\n        print("[", self.title)\n        return self\n    def __exit__(self, exc_type, exc, tb):\n        print("]")\n    def item(self, text):\n        print("  -", text)\n\nwith Block("Покупки") as b:\n    b.item("хлеб")\n    b.item("чай")', ["Блок с заголовком.", "Настройка.", "Сохраняем.", "Вход.", "Открывающая скобка.", "Отдаём объект для as.", "Выход.", "Закрывающая скобка.", "Обычный метод.", "Строка с отступом.", "b это то, что вернул __enter__.", "Первая покупка.", "Вторая."], "[ Покупки\n  - хлеб\n  - чай\n]", "Забыть закрывающую скобку невозможно: её печатает with."),
        ex("Выход при ошибке", 'class Kitchen:\n    def __enter__(self):\n        print("плита включена")\n    def __exit__(self, exc_type, exc, tb):\n        print("плита выключена")\n\ntry:\n    with Kitchen():\n        raise ValueError("пригорело")\nexcept ValueError as e:\n    print("Беда:", e)', ["Кухня.", "Вход.", "Включили.", "Выход.", "Выключили в любом случае.", "Ожидаем ошибку.", "Вошли.", "Внутри всё сломалось.", "Ошибка дошла сюда.", "Но плита уже выключена."], "плита включена\nплита выключена\nБеда: пригорело", "__exit__ ничего не вернул, поэтому ошибка пошла дальше."),
    ],
    note=note("Контекстный менеджер", "Объект для with: __enter__ на входе, __exit__ на выходе.",
              ["Результат __enter__ попадает в переменную после as.", "__exit__(self, exc_type, exc, tb) выполняется всегда.", "return True в __exit__ гасит ошибку."],
              "class Door:\n    def __enter__(self):\n        return self\n    def __exit__(self, exc_type, exc, tb):\n        print(\"закрыли\")", 'class A:\n    def __enter__(self):\n        return 5\n    def __exit__(self, *info):\n        print("выход")\n\nwith A() as x:\n    print(x)', "5\nвыход", ["Нет ошибки — exc_type равен None."]),
    tasks=[
        changed(T["l4_14_t6"], difficulty="easy"), changed(T["l4_14_t2"], difficulty="easy"),
        write("l4_14_t7", "easy", "Свет в комнате", "Создайте класс `Light` с атрибутом `on` (сначала False). При входе в `with` он становится True, при выходе снова False.", "class Light:\n    def __init__(self):\n        self.on = False\n    def __enter__(self):\n        self.on = True\n        return self\n    def __exit__(self, exc_type, exc, tb):\n        self.on = False", ["a = Light()\nassert a.on is False\nwith a:\n    assert a.on is True\nassert a.on is False", "b = Light()\ntry:\n    with b:\n        raise ValueError\nexcept ValueError:\n    pass\nassert b.on is False"], ["Меняйте self.on в __enter__ и __exit__."]),
        T["l4_14_t3"], T["l4_14_t5"],
    ],
    quiz=[Q["l4_14"][0], Q["l4_14"][1], Q["l4_14"][2],
          q("Чему равен exc_type, если ошибки не было?", ["None", "0", "Exception"], 0, "Все три параметра будут None.")],
    sources=S["l4_14"],
))

L(lesson(
    "l4_14b", "with за пять строк: contextmanager", 15,
    summary="Контекстный менеджер из функции с yield.",
    theory=r"""
    ## Короче, чем класс
    Для простых случаев целый класс не нужен. В модуле `contextlib` есть декоратор, который сделает менеджер из функции с `yield`:
    ```
    from contextlib import contextmanager

    @contextmanager
    def door():
        print("открыли")
        yield
        print("закрыли")

    with door():
        print("вошли")
    ```
    Всё, что до `yield`, это вход. Всё, что после, это выход. На самом `yield` функция засыпает, и в это время выполняется тело `with`. Здесь встретились сразу две темы: генератор и декоратор.

    ## Передать значение
    То, что стоит после `yield`, попадает в переменную после `as`:
    ```
    from contextlib import contextmanager

    @contextmanager
    def basket():
        items = []
        yield items
        print("Куплено:", len(items))

    with basket() as b:
        b.append("чай")
        b.append("сыр")
    ```
    Выведется `Куплено: 2`.

    ## Если внутри ошибка
    Ошибка появится на строке `yield`, и до кода под ней дело не дойдёт. Чтобы выход сработал всегда, оберните в `try` и `finally`:
    ```
    from contextlib import contextmanager

    @contextmanager
    def door():
        print("открыли")
        try:
            yield
        finally:
            print("закрыли")
    ```
    Так пишут почти всегда.

    ## Частая ошибка
    ! Написать `yield` два раза. Менеджер входит один раз и выходит один раз, поэтому `yield` ровно один.

    ## Запомните
    - `@contextmanager` над функцией с одним `yield`.
    - Код выхода ставьте в `finally`.
    """,
    examples=[
        ex("Тег", 'from contextlib import contextmanager\n\n@contextmanager\ndef tag(name):\n    print(f"<{name}>")\n    try:\n        yield\n    finally:\n        print(f"</{name}>")\n\nwith tag("ul"):\n    with tag("li"):\n        print("чай")', ["Декоратор.", "Применяем.", "Менеджер с параметром.", "Вход.", "Подстрахуемся.", "Тело with.", "В любом случае.", "Выход.", "Внешний тег.", "Внутренний.", "Содержимое."], "<ul>\n<li>\nчай\n</li>\n</ul>", "Менеджеры можно вкладывать, закрываются они в обратном порядке."),
        ex("Временная настройка", 'from contextlib import contextmanager\n\nsettings = {"язык": "ru"}\n\n@contextmanager\ndef language(name):\n    old = settings["язык"]\n    settings["язык"] = name\n    try:\n        yield\n    finally:\n        settings["язык"] = old\n\nwith language("en"):\n    print(settings["язык"])\nprint(settings["язык"])', ["Декоратор.", "Настройки.", "Применяем.", "Новый язык.", "Запомнили старый.", "Поставили новый.", "Защита.", "Тело with.", "При выходе.", "Вернули как было.", "Внутри другой язык.", "Проверяем.", "Снаружи прежний."], "en\nru", "Вернуть настройку забыть нельзя, это делает сам менеджер."),
    ],
    note=note("contextmanager", "Декоратор превращает функцию с одним yield в менеджер для with.",
              ["До yield — вход, после — выход.", "yield x — значение для as.", "Код выхода — в finally."],
              "@contextmanager\ndef door():\n    print(\"вход\")\n    try:\n        yield\n    finally:\n        print(\"выход\")", 'from contextlib import contextmanager\n\n@contextmanager\ndef m():\n    yield 7\n    print("конец")\n\nwith m() as x:\n    print(x)', "7\nконец", ["yield должен быть ровно один."]),
    tasks=[
        T["l4_14_t1"],
        fill("l4_14b_t1", "easy", "Список на время", "Отдайте список в переменную после `as`.", 'from contextlib import ___\n\n@contextmanager\ndef notes():\n    lines = []\n    ___ lines\n    print(len(lines))\n\nwith notes() as n:\n    n.append("раз")\n    n.append("два")', 'from contextlib import contextmanager\n\n@contextmanager\ndef notes():\n    lines = []\n    yield lines\n    print(len(lines))\n\nwith notes() as n:\n    n.append("раз")\n    n.append("два")', [("", "2")], ["Имя декоратора видно в третьей строке.", "Слово, на котором функция засыпает."]),
        predict("l4_14b_t2", "easy", "Матрёшка", 'from contextlib import contextmanager\n\n@contextmanager\ndef m(n):\n    print("вход", n)\n    yield\n    print("выход", n)\n\nwith m(1):\n    with m(2):\n        print("внутри")', "вход 1\nвход 2\nвнутри\nвыход 2\nвыход 1", ["Вложенный менеджер закрывается первым."], "Сначала закрывается внутренний, потом внешний."),
        T["l4_14_t4"],
        practical("l4_14b_t3", "Черновик файла", "Напишите менеджер `draft(filename)`. Он отдаёт пустой список строк. При удачном выходе записывает строки в файл, каждую на своей строке. Если внутри `with` произошла ошибка, файл не трогает и пропускает ошибку дальше.",
                  'from contextlib import contextmanager\n\n@contextmanager\ndef draft(filename):\n    lines = []\n    yield lines\n    with open(filename, "w", encoding="utf-8") as f:\n        for line in lines:\n            f.write(line + "\\n")', ["with draft('d.txt') as d:\n    d.append('раз')\n    d.append('два')\nassert open('d.txt', encoding='utf-8').read() == 'раз\\nдва\\n'", "import os\ntry:\n    with draft('bad.txt') as d:\n        d.append('x')\n        raise ValueError\nexcept ValueError:\n    pass\nassert not os.path.exists('bad.txt')"], ["Здесь finally не нужен: при ошибке код после yield и не должен выполняться."]),
    ],
    quiz=[Q["l4_14"][3],
          q("Зачем yield оборачивают в try и finally?", ["Чтобы выход сработал и при ошибке", "Чтобы yield был быстрее", "Так требует Python"], 0, "Иначе код после yield пропустится."),
          q("Сколько yield должно быть в такой функции?", ["Сколько угодно", "Ровно один", "Два"], 1, "Один вход и один выход."),
          qt("Что выведет код?", "3", "После as попало то, что отдал yield.", code="from contextlib import contextmanager\n\n@contextmanager\ndef m():\n    yield 3\n\nwith m() as x:\n    print(x)")],
    sources=S["l4_14"],
))

L(lesson(
    "l4_15", "Мини-проект: домашняя библиотека", 45,
    summary="Классы, файлы и обработка ошибок в одной программе.",
    theory=r"""
    ## Что делаем
    Каталог домашних книг. Можно добавить книгу, отдать другу, вернуть на полку, а после закрытия программы всё сохраняется в файл.

    ## Какие нужны классы
    Перечислите предметы из задачи: **книга** и **библиотека**. Это и будут классы.
    - `Book` знает название, автора и у кого она сейчас.
    - `Library` хранит книги и умеет их искать, выдавать, сохранять.

    Книга ничего не знает о библиотеке, а библиотека пользуется книгами. Каждый занят своим.

    ## Книга
    ```
    class Book:
        def __init__(self, title, author):
            self.title = title
            self.author = author
            self.reader = None

        @property
        def is_free(self):
            return self.reader is None

        def __str__(self):
            place = "на полке" if self.is_free else f"у {self.reader}"
            return f"{self.title} ({self.author}), {place}"

    print(Book("Нос", "Гоголь"))
    ```
    `reader` хранит имя друга или `None`, если книга дома. Свойство `is_free` считается само и не устареет.

    ## Библиотека
    Ей нужны список книг, поиск по названию и выдача. Что делать, если книги нет? Поднять ошибку: молчать нельзя. Подойдёт `KeyError` для «нет такой книги» и `ValueError` для «уже выдана».

    ## Сохранение
    Удобен CSV: в каждой строке название, автор и читатель. Для свободной книги в столбце читателя пустая строка. При загрузке пустую строку превращаем обратно в `None`.

    ## Порядок работы
    1. Класс `Book` и его вывод.
    2. `Library.add` и поиск.
    3. Выдача и возврат с ошибками.
    4. Сохранение в файл и загрузка.
    Проверяйте после каждого шага. Задачи ниже идут в том же порядке.

    ## Что добавить самим
    Дату выдачи из модуля `datetime`, поиск по автору, список должников.
    """,
    examples=[
        ex("Библиотека в памяти", 'class Book:\n    def __init__(self, title):\n        self.title = title\n        self.reader = None\n\nclass Library:\n    def __init__(self):\n        self.books = {}\n    def add(self, book):\n        self.books[book.title] = book\n    def lend(self, title, reader):\n        book = self.books[title]\n        if book.reader:\n            raise ValueError(f"Книгу уже читает {book.reader}")\n        book.reader = reader\n\nlib = Library()\nlib.add(Book("Нос"))\nlib.lend("Нос", "Аня")\ntry:\n    lib.lend("Нос", "Ян")\nexcept ValueError as e:\n    print(e)', ["Книга.", "Создание.", "Название.", "Пока дома.", "Библиотека.", "Создание.", "Словарь: название → книга.", "Добавить.", "Кладём по названию.", "Выдать.", "Находим книгу, без неё будет KeyError.", "Уже выдана?", "Говорим, у кого.", "Записываем читателя.", "Библиотека.", "Одна книга.", "Отдали Ане.", "Пробуем ещё раз.", "Второй раз нельзя.", "Ловим.", "Объясняем."], "Книгу уже читает Аня", "Поиск по словарю короче, чем перебор списка."),
        ex("None и файл", 'import csv\nimport io\n\ntext = "title,reader\\nНос,Аня\\nМуму,\\n"\nfor row in csv.DictReader(io.StringIO(text)):\n    reader = row["reader"] or None\n    print(row["title"], reader)', ["Модуль таблиц.", "Строка вместо файла.", "У второй книги читателя нет.", "Читаем.", "Пустую строку заменяем на None.", "Проверяем."], "Нос Аня\nМуму None", "a or b возвращает a, если оно не пустое, иначе b."),
    ],
    note=note("Программа из классов", "Предметы задачи становятся классами, действия — методами.",
              ["Каждый класс отвечает за своё.", "Нельзя выполнить действие — raise.", "Данные сохраняйте в файл, None записывайте пустой строкой.", "Двигайтесь шагами и проверяйте каждый."],
              "class Library:\n    def __init__(self):\n        self.books = {}", 'reader = "" or None\nprint(reader)\nprint("Аня" or None)', "None\nАня", ["Свойство, которое считается само, не устареет."]),
    tasks=[
        fill("l4_15_t1", "easy", "Шаг 1. Книга", "Допишите класс книги: у новой книги читателя нет.", 'class Book:\n    def __init__(self, title, author):\n        self.title = title\n        self.author = ___\n        self.reader = ___\n\nb = Book("Нос", "Гоголь")\nprint(b.title, b.author, b.reader)', 'class Book:\n    def __init__(self, title, author):\n        self.title = title\n        self.author = author\n        self.reader = None\n\nb = Book("Нос", "Гоголь")\nprint(b.title, b.author, b.reader)', [("", "Нос Гоголь None")], ["Особое значение «ничего»."]),
        write("l4_15_t2", "easy", "Шаг 2. Книга словами", "Напишите класс `Book(title, author)` со свойством `is_free` и методом `__str__`: `Нос (Гоголь), на полке` или `Нос (Гоголь), у Ани`, если `reader` равен `Ани`.", 'class Book:\n    def __init__(self, title, author):\n        self.title = title\n        self.author = author\n        self.reader = None\n\n    @property\n    def is_free(self):\n        return self.reader is None\n\n    def __str__(self):\n        place = "на полке" if self.is_free else f"у {self.reader}"\n        return f"{self.title} ({self.author}), {place}"', ["b = Book('Нос', 'Гоголь')\nassert b.is_free is True\nassert str(b) == 'Нос (Гоголь), на полке', str(b)\nb.reader = 'Ани'\nassert b.is_free is False\nassert str(b) == 'Нос (Гоголь), у Ани', str(b)"], ["is_free: self.reader is None", "В __str__ выберите текст коротким if."]),
        write("l4_15_t3", "easy", "Шаг 3. Поиск", "Дан класс `Book`. Напишите `Library` с методами `add(book)` и `find(text)`: список книг, в названии которых есть text без учёта регистра.", "class Book:\n    def __init__(self, title, author):\n        self.title = title\n        self.author = author\n        self.reader = None\n\nclass Library:\n    def __init__(self):\n        self.books = []\n    def add(self, book):\n        self.books.append(book)\n    def find(self, text):\n        return [b for b in self.books if text.lower() in b.title.lower()]", ["lib = Library()\nlib.add(Book('Чёрный кот', 'А'))\nlib.add(Book('Нос', 'Г'))\nlib.add(Book('Кот в сапогах', 'П'))\nassert [b.title for b in lib.find('КОТ')] == ['Чёрный кот', 'Кот в сапогах']\nassert lib.find('пёс') == []"], ["Храните книги в списке self.books.", "Обе строки приведите к нижнему регистру."], starter="class Book:\n    def __init__(self, title, author):\n        self.title = title\n        self.author = author\n        self.reader = None"),
        write("l4_15_t4", "medium", "Шаг 4. Выдать и вернуть", "Напишите `Book(title, author)` и `Library` с методами `add(book)`, `lend(title, reader)`, `give_back(title)`. Нет такой книги: `KeyError`. Книга уже выдана: `ValueError`. Возвращают книгу, которая и так дома: тоже `ValueError`.", 'class Book:\n    def __init__(self, title, author):\n        self.title = title\n        self.author = author\n        self.reader = None\n\nclass Library:\n    def __init__(self):\n        self.books = {}\n    def add(self, book):\n        self.books[book.title] = book\n    def lend(self, title, reader):\n        book = self.books[title]\n        if book.reader is not None:\n            raise ValueError("книга выдана")\n        book.reader = reader\n    def give_back(self, title):\n        book = self.books[title]\n        if book.reader is None:\n            raise ValueError("книга на полке")\n        book.reader = None', ["lib = Library()\nb = Book('Нос', 'Г')\nlib.add(b)\nlib.lend('Нос', 'Аня')\nassert b.reader == 'Аня'\nlib.give_back('Нос')\nassert b.reader is None", "lib = Library()\nlib.add(Book('Нос', 'Г'))\nfor f, e in [(lambda: lib.lend('Мяч', 'Ян'), KeyError), (lambda: lib.give_back('Нос'), ValueError)]:\n    try:\n        f()\n        assert False, 'Нужна ошибка ' + e.__name__\n    except e:\n        pass\nlib.lend('Нос', 'Ян')\ntry:\n    lib.lend('Нос', 'Аня')\n    assert False\nexcept ValueError:\n    pass"], ["Словарь «название → книга» сам поднимет KeyError.", "Перед изменением reader проверяйте, свободна ли книга."]),
        practical("l4_15_t5", "Шаг 5. Сохранить и загрузить", "Напишите `Book(title, author, reader=None)`, функцию `save(books, filename)`: она записывает список книг в CSV с заголовком `title,author,reader` (нет читателя: пустая строка), и функцию `load(filename)`, которая возвращает список книг. Если файла нет, `load` возвращает пустой список.",
                  'import csv\n\nclass Book:\n    def __init__(self, title, author, reader=None):\n        self.title = title\n        self.author = author\n        self.reader = reader\n\ndef save(books, filename):\n    with open(filename, "w", newline="", encoding="utf-8") as f:\n        writer = csv.writer(f)\n        writer.writerow(["title", "author", "reader"])\n        for b in books:\n            writer.writerow([b.title, b.author, b.reader or ""])\n\ndef load(filename):\n    try:\n        with open(filename, newline="", encoding="utf-8") as f:\n            return [Book(r["title"], r["author"], r["reader"] or None) for r in csv.DictReader(f)]\n    except FileNotFoundError:\n        return []', ["assert load('no_such.csv') == []", "save([Book('Нос', 'Гоголь'), Book('Чай, сахар', 'Ян', 'Аня')], 'lib.csv')\nx = load('lib.csv')\nassert [(b.title, b.author, b.reader) for b in x] == [('Нос', 'Гоголь', None), ('Чай, сахар', 'Ян', 'Аня')], [(b.title, b.author, b.reader) for b in x]"], ["Модуль csv сам справится с запятой в названии.", "Пустую строку превращайте обратно: r[\"reader\"] or None"]),
    ],
    quiz=[q("Как понять, какие классы нужны?", ["Выписать предметы из задачи", "Создать по классу на каждую функцию", "Всегда нужен один класс"], 0, "Книга и библиотека это предметы."),
          q("Что вернёт \"\" or None?", ["\"\"", "None", "True"], 1, "Пустая строка считается за «нет»."),
          q("Книгу просят выдать второй раз. Что сделает метод?", ["Промолчит", "Поднимет ошибку", "Удалит книгу"], 1, "Так программа узнает, что действие невозможно."),
          q("Почему is_free сделали свойством?", ["Оно всегда считается по reader", "Чтобы его можно было менять", "Без этого нельзя вывести книгу"], 0, "Хранить два зависимых значения рискованно.")],
    sources=[docs("Classes", "tutorial/classes.html")],
))
