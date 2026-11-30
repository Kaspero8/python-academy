from course_lib import *

LEVEL = {
    "id": 4,
    "title": "Продвинутый Python",
    "description": "Исключения, файлы, модули, объектно-ориентированное программирование, декораторы, итераторы, генераторы и контекстные менеджеры.",
    "lessons": [],
}
L = LEVEL["lessons"]

L.append(lesson(
    "l4_01", "Исключения", 20,
    summary="Что такое ошибки времени выполнения и как читать traceback.",
    theory="""
    ## Что такое исключение
    **Исключение** — это сигнал об ошибке, возникшей **во время выполнения** программы. Например, деление на ноль или обращение к несуществующему ключу. Если исключение не обработать, программа остановится и покажет **traceback** — отчёт об ошибке.

    ## Как читать traceback
    ```
    Traceback (most recent call last):
      File "main.py", line 3, in <module>
        print(10 / x)
    ZeroDivisionError: division by zero
    ```
    - Читайте **снизу вверх**: последняя строка — тип и описание ошибки.
    - Выше — номер строки и сам код, где она произошла.

    ## Частые типы исключений
    - `ValueError` — неподходящее значение: `int("abc")`.
    - `TypeError` — неподходящий тип: `"a" + 1`.
    - `ZeroDivisionError` — деление на ноль.
    - `IndexError` — индекс вне списка.
    - `KeyError` — нет ключа в словаре.
    - `NameError` — неизвестное имя.
    - `FileNotFoundError` — нет файла.
    - `AttributeError` — нет метода/атрибута.

    ## Синтаксические ошибки — не исключения времени выполнения
    `SyntaxError` возникает **до** запуска: Python не может прочитать код. Такую ошибку нельзя «поймать» в той же программе — её нужно исправить.

    ## Вызов исключения: raise
    Свою ошибку можно вызвать командой `raise`:
    ```
    if age < 0:
        raise ValueError("Возраст не может быть отрицательным")
    ```

    ## Частые ошибки новичков
    ! Читать traceback сверху и пугаться длины. Главное — последняя строка.
    ! Игнорировать текст ошибки. В нём почти всегда написано, что не так.
    """,
    examples=[
        ex("Исключение останавливает программу",
           """
           print("Начало")
           nums = [1, 2, 3]
           print(nums[5])
           print("Эта строка не выполнится")
           """,
           ["Выполняется.", "Список из трёх элементов.", "Индекса 5 нет — IndexError.", "Не выполняется: программа остановилась."],
           "Начало",
           "После необработанного исключения выполнение прекращается. В редакторе приложения вы увидите traceback и объяснение ошибки.", ),
        ex("raise — своя ошибка",
           """
           def set_age(age):
               if age < 0:
                   raise ValueError("Возраст не может быть отрицательным")
               return age

           print(set_age(20))
           """,
           ["Функция проверяет данные.", "Если значение неверное…", "…вызываем исключение с понятным сообщением.", "Иначе возвращаем значение.", "Корректный вызов работает."],
           "20",
           "raise прерывает функцию и сообщает вызывающему коду об ошибке. При set_age(-1) программа остановилась бы с ValueError."),
    ],
    note=note(
        "Исключения",
        "Исключение — ошибка, возникающая во время выполнения программы.",
        ["Traceback читают снизу вверх.",
         "Последняя строка — тип и описание.",
         "ValueError, TypeError, ZeroDivisionError, IndexError, KeyError, NameError.",
         "SyntaxError — до запуска.",
         "raise ТипОшибки(\"текст\") — вызвать свою."],
        'raise ValueError("сообщение")',
        """
        try:
            int("abc")
        except ValueError as e:
            print("Ошибка:", type(e).__name__)
        """,
        "Ошибка: ValueError",
        ["Необработанное исключение останавливает программу.", "Сообщение об ошибке — подсказка."]),
    tasks=[
        task("l4_01_t1", "easy", "fix", "Найди ошибку по traceback",
             "Программа падает с ZeroDivisionError, когда список пуст. Исправьте функцию `avg(nums)`: для пустого списка она должна возвращать 0.",
             "def avg(nums):\n    if not nums:\n        return 0\n    return sum(nums) / len(nums)",
             [asrt("assert avg([]) == 0"), asrt("assert avg([2, 4]) == 3")], ["Проверьте список перед делением."],
             starter="def avg(nums):\n    return sum(nums) / len(nums)"),
        predict("l4_01_t2", "easy", "Где остановится", "print('a')\nx = int('5')\nprint('b')\ny = int('пять')\nprint('c')",
                "a\nb", ["int('пять') вызывает ValueError."], "После исключения на 4-й строке программа останавливается, поэтому 'c' не выводится. (При проверке сравнивается только вывод до ошибки.)"),
        task("l4_01_t3", "medium", "write", "Проверка с raise",
             "Напишите функцию `withdraw(balance, amount)`, которая возвращает новый баланс. Если amount <= 0 — вызывайте ValueError, если amount > balance — ValueError с сообщением `Недостаточно средств`.",
             'def withdraw(balance, amount):\n    if amount <= 0:\n        raise ValueError("Сумма должна быть положительной")\n    if amount > balance:\n        raise ValueError("Недостаточно средств")\n    return balance - amount',
             [asrt("assert withdraw(100, 30) == 70"),
              asrt("try:\n    withdraw(100, 200)\n    assert False, 'Ожидался ValueError'\nexcept ValueError as e:\n    assert str(e) == 'Недостаточно средств', str(e)"),
              asrt("try:\n    withdraw(100, -5)\n    assert False, 'Ожидался ValueError для отрицательной суммы'\nexcept ValueError:\n    pass", hidden=True)],
             ["raise ValueError(\"Недостаточно средств\")"]),
        task("l4_01_t4", "medium", "write", "Тип ошибки",
             "Напишите функцию `error_name(code)`, которая выполняет строку кода через `exec(code)` и возвращает имя возникшего исключения (например, `'ZeroDivisionError'`) или `'OK'`, если ошибки нет.",
             "def error_name(code):\n    try:\n        exec(code)\n    except Exception as e:\n        return type(e).__name__\n    return 'OK'",
             [asrt("assert error_name('1/0') == 'ZeroDivisionError'"), asrt("assert error_name('[1][5]') == 'IndexError'"), asrt("assert error_name('x = 1') == 'OK'"), asrt("assert error_name(\"{'a': 1}['b']\") == 'KeyError'", hidden=True), asrt("assert error_name(\"'a' + 1\") == 'TypeError'", hidden=True)],
             ["try/except Exception as e.", "type(e).__name__ — имя класса исключения."]),
        task("l4_01_t5", "hard", "practical", "Валидатор анкеты",
             """
             Напишите функцию `validate(user)`, которая проверяет словарь с ключами `name` и `age` и вызывает:
             - `KeyError`, если какого-то ключа нет;
             - `TypeError`, если age не int;
             - `ValueError`, если name пустое или age не от 0 до 150.
             Если всё верно — возвращает True.
             """,
             'def validate(user):\n    for key in ("name", "age"):\n        if key not in user:\n            raise KeyError(key)\n    if not isinstance(user["age"], int):\n        raise TypeError("age должен быть int")\n    if not user["name"] or not 0 <= user["age"] <= 150:\n        raise ValueError("неверные данные")\n    return True',
             [asrt("assert validate({'name': 'Аня', 'age': 20}) is True"),
              asrt("def err(u):\n    try:\n        validate(u)\n    except Exception as e:\n        return type(e).__name__\n    return 'OK'\nassert err({'name': 'a'}) == 'KeyError'\nassert err({'name': 'a', 'age': '5'}) == 'TypeError'\nassert err({'name': '', 'age': 5}) == 'ValueError'\nassert err({'name': 'a', 'age': 200}) == 'ValueError'"),
              asrt("assert validate({'name': 'Ян', 'age': 0}) and validate({'name': 'Ли', 'age': 150})", hidden=True)],
             ["Проверяйте по порядку: ключи, тип, значения.", "isinstance(x, int)."]),
    ],
    quiz=[
        q("Как читать traceback?", ["Сверху вниз", "Снизу вверх: последняя строка — главная", "Только первую строку"], 1, "Последняя строка содержит тип и описание ошибки."),
        q("Какое исключение вызовет int('abc')?", ["TypeError", "ValueError", "NameError"], 1, "Тип правильный (строка), но значение не подходит."),
        q("Какое исключение вызовет {'a': 1}['b']?", ["IndexError", "KeyError", "ValueError"], 1, "Нет такого ключа в словаре."),
        q("Что делает raise?", ["Ловит исключение", "Вызывает исключение", "Игнорирует ошибку"], 1, "raise создаёт и выбрасывает исключение."),
    ],
    sources=[docs("Errors and Exceptions", "tutorial/errors.html"), docs("Built-in Exceptions", "library/exceptions.html")],
))

L[-1]["examples"][0]["allowError"] = True
L[-1]["tasks"][1]["tests"][0]["allowError"] = True

L.append(lesson(
    "l4_02", "try, except, else, finally", 25,
    summary="Обработка исключений, чтобы программа не падала.",
    theory="""
    ## Зачем обрабатывать исключения
    Пользователь может ввести букву вместо числа, файл может отсутствовать, сеть может пропасть. Программа не должна из-за этого «падать» — она должна сообщить о проблеме и продолжить работу.

    ## Конструкция
    ```
    try:
        опасный код
    except ТипОшибки:
        что делать при ошибке
    else:
        выполняется, если ошибки НЕ было
    finally:
        выполняется ВСЕГДА
    ```

    ## Как работает
    1. Выполняется блок `try`.
    2. Если возникло исключение — остаток try пропускается, ищется подходящий `except`.
    3. Если ошибки не было — выполняется `else`.
    4. `finally` выполняется в любом случае — даже после return. Там закрывают файлы и соединения.

    ## Несколько except
    ```
    try:
        x = int(input())
        print(10 / x)
    except ValueError:
        print("Нужно число")
    except ZeroDivisionError:
        print("На ноль делить нельзя")
    ```
    `except (ValueError, TypeError):` — несколько типов в одном блоке. `except ValueError as e:` — доступ к самому исключению.

    ## Повтор ввода до корректного значения
    ```
    while True:
        try:
            n = int(input())
            break
        except ValueError:
            print("Попробуйте ещё раз")
    ```

    ## Частые ошибки новичков
    ! Пустой `except:` или `except Exception: pass` — скрывает все ошибки, включая ваши опечатки. Ловите конкретные типы.
    ! Слишком большой блок try. Помещайте в него только код, который может упасть.
    """,
    examples=[
        ex("Безопасное деление",
           """
           def safe_div(a, b):
               try:
                   result = a / b
               except ZeroDivisionError:
                   return "деление на ноль"
               else:
                   return round(result, 2)
               finally:
                   print("проверка завершена")

           print(safe_div(10, 3))
           print(safe_div(1, 0))
           """,
           ["Функция с обработкой ошибки.", "Пробуем…", "…поделить.", "Если делитель 0…", "…возвращаем сообщение.", "Если ошибки не было…", "…возвращаем результат.", "В любом случае…", "…печатаем сообщение.", "Первый вызов.", "Второй вызов."],
           """
           проверка завершена
           3.33
           проверка завершена
           деление на ноль
           """,
           "finally выполняется перед выходом из функции, поэтому «проверка завершена» печатается до вывода результата."),
        ex("Повтор ввода",
           """
           while True:
               try:
                   age = int(input("Возраст: "))
                   break
               except ValueError:
                   print("Нужно целое число")
           print("Принято:", age)
           """,
           ["Повторяем, пока не получим число.", "Пробуем…", "…преобразовать ввод.", "Успех — выходим из цикла.", "Если не число…", "…сообщаем и повторяем.", "Результат."],
           """
           Возраст: abc
           Нужно целое число
           Возраст: 25
           Принято: 25
           """,
           "Первый ввод «abc» вызвал ValueError, цикл повторился; второй ввод «25» корректен.",
           stdin="abc\n25"),
    ],
    note=note(
        "try / except / else / finally",
        "Конструкция try/except перехватывает исключения и позволяет программе продолжить работу.",
        ["try — опасный код.",
         "except Тип — обработка конкретной ошибки.",
         "except Тип as e — доступ к ошибке.",
         "else — если ошибки не было.",
         "finally — всегда (освобождение ресурсов)."],
        """
        try:
            ...
        except ValueError as e:
            ...
        else:
            ...
        finally:
            ...
        """,
        """
        try:
            n = int("x")
        except ValueError:
            n = 0
        finally:
            print("готово")
        print(n)
        """,
        """
        готово
        0
        """,
        ["Не используйте пустой except: pass.", "В try — только опасный код."]),
    tasks=[
        task("l4_02_t1", "easy", "write", "Безопасное число",
             "Прочитайте строку. Если это целое число, выведите его удвоенным, иначе — `Это не число`.",
             'try:\n    n = int(input())\n    print(n * 2)\nexcept ValueError:\n    print("Это не число")',
             [io("5", "10"), io("abc", "Это не число"), io("-3", "-6"), io("2.5", "Это не число", hidden=True)], ["try: int(input()) except ValueError:"]),
        predict("l4_02_t2", "medium", "Порядок блоков", "try:\n    print('1')\n    x = 1 / 0\n    print('2')\nexcept ZeroDivisionError:\n    print('3')\nelse:\n    print('4')\nfinally:\n    print('5')",
                "1\n3\n5", ["После ошибки остаток try пропускается.", "else выполняется только без ошибки."], "1 → ошибка → except (3) → finally (5)."),
        task("l4_02_t3", "medium", "write", "Калькулятор с проверками",
             "Прочитайте два числа (каждое на строке). Выведите их частное, округлённое до 2 знаков. Если ввод не число — `Ошибка ввода`, если делитель 0 — `Деление на ноль`.",
             'try:\n    a = float(input())\n    b = float(input())\n    print(round(a / b, 2))\nexcept ValueError:\n    print("Ошибка ввода")\nexcept ZeroDivisionError:\n    print("Деление на ноль")',
             [io("10\n4", "2.5"), io("1\n0", "Деление на ноль"), io("x\n1", "Ошибка ввода"), io("7\n3", "2.33", hidden=True)],
             ["Два блока except для разных ошибок."]),
        task("l4_02_t4", "medium", "fix", "Слишком широкий except",
             "Функция `parse(s)` должна возвращать int(s), а для нечисловой строки — None. Сейчас она скрывает опечатку в коде и всегда возвращает None. Исправьте опечатку и ловите только ValueError.",
             "def parse(s):\n    try:\n        return int(s)\n    except ValueError:\n        return None",
             [asrt("assert parse('42') == 42"), asrt("assert parse('abc') is None")], ["Посмотрите на имя функции внутри try.", "except ValueError вместо голого except."],
             starter="def parse(s):\n    try:\n        return itn(s)\n    except:\n        return None"),
        task("l4_02_t5", "hard", "practical", "Сумма корректных чисел",
             "Читайте строки до `конец`. Складывайте строки, которые являются числами (int или float). Остальные пропускайте, считая их. Выведите `Сумма: S` (S округлите до 2 знаков) и `Пропущено: K`.",
             's = 0\nbad = 0\nwhile True:\n    line = input()\n    if line == "конец":\n        break\n    try:\n        s += float(line)\n    except ValueError:\n        bad += 1\nprint("Сумма:", round(s, 2))\nprint("Пропущено:", bad)',
             [io("1\n2.5\nabc\n3\nконец", "Сумма: 6.5\nПропущено: 1"), io("конец", "Сумма: 0\nПропущено: 0"), io("x\ny\n-1\nконец", "Сумма: -1.0\nПропущено: 2", hidden=True)],
             ["float() понимает и целые, и дробные.", "try/except внутри цикла."]),
    ],
    quiz=[
        q("Когда выполняется блок finally?", ["Только при ошибке", "Только без ошибки", "Всегда"], 2, "finally выполняется в любом случае."),
        q("Когда выполняется else в try?", ["Если была ошибка", "Если ошибки не было", "Всегда"], 1, "else — для кода, который должен выполниться только при успехе try."),
        q("Что выведет код?", ["ошибка", "0", "ошибка и 0"], 0, "int('x') вызывает ValueError.", code="try:\n    print(int('x'))\nexcept ValueError:\n    print('ошибка')"),
        q("Почему плохо писать except: pass?", ["Это медленно", "Скрываются все ошибки, включая опечатки", "Это SyntaxError"], 1, "Ловите только ожидаемые исключения."),
    ],
    sources=[docs("Handling Exceptions", "tutorial/errors.html#handling-exceptions")],
))

L.append(lesson(
    "l4_03", "Работа с файлами", 25,
    summary="open(), режимы r/w/a, with, чтение и запись текста.",
    theory="""
    ## Зачем нужны файлы
    Переменные исчезают после завершения программы. Чтобы сохранить данные надолго — заметки, настройки, результаты — их записывают в **файлы**.

    ## Открытие файла
    ```
    with open("notes.txt", "w", encoding="utf-8") as f:
        f.write("Первая строка\\n")
    ```
    - `open(имя, режим, encoding)` открывает файл.
    - `with` автоматически **закрывает** файл, даже если произошла ошибка.
    - `encoding="utf-8"` — чтобы русские буквы читались правильно.

    ## Режимы
    - `"r"` — чтение (по умолчанию). Ошибка, если файла нет.
    - `"w"` — запись. **Стирает** старое содержимое или создаёт файл.
    - `"a"` — дозапись в конец.
    - `"x"` — создать новый, ошибка, если уже есть.
    - `"b"` добавляют для двоичных файлов: `"rb"`, `"wb"`.

    ## Чтение
    - `f.read()` — весь файл одной строкой.
    - `f.readline()` — одна строка.
    - `f.readlines()` — список строк.
    - `for line in f:` — построчно (экономит память для больших файлов).

    ## Запись
    `f.write(строка)` — не добавляет перевод строки сам, пишите `\\n`. `print(..., file=f)` — тоже работает.

    ## Песочница приложения
    В редакторе Python Academy файлы создаются в отдельной рабочей папке приложения — с ними можно свободно экспериментировать.

    ## Частые ошибки новичков
    ! Открыть в режиме `"w"` файл, который нужно было дополнить, — всё содержимое стёрто.
    ! Забыть `\\n` при записи — всё сольётся в одну строку.
    ! Строки, прочитанные из файла, заканчиваются `\\n` — используйте `strip()`.
    """,
    examples=[
        ex("Запись и чтение",
           """
           with open("todo.txt", "w", encoding="utf-8") as f:
               f.write("Купить хлеб\\n")
               f.write("Выучить Python\\n")
           with open("todo.txt", encoding="utf-8") as f:
               print(f.read())
           """,
           ["Открываем файл на запись.", "Пишем первую строку.", "Пишем вторую строку.", "Открываем на чтение.", "Читаем и выводим всё."],
           """
           Купить хлеб
           Выучить Python
           """,
           "Режим w создал файл, а with закрыл его. Затем мы открыли тот же файл на чтение."),
        ex("Дозапись и построчное чтение",
           """
           with open("todo.txt", "a", encoding="utf-8") as f:
               f.write("Позвонить маме\\n")
           with open("todo.txt", encoding="utf-8") as f:
               for i, line in enumerate(f, start=1):
                   print(i, line.strip())
           """,
           ["Режим a — дописываем в конец.", "Новая строка.", "Читаем снова.", "Нумеруем строки…", "…и убираем \\n с конца."],
           """
           1 Купить хлеб
           2 Выучить Python
           3 Позвонить маме
           """,
           "Режим a не стирает файл. strip() убирает перевод строки, иначе print добавил бы лишнюю пустую строку."),
    ],
    note=note(
        "Работа с файлами",
        "Файлы позволяют сохранять данные между запусками программы.",
        ["with open(имя, режим, encoding=\"utf-8\") as f:",
         "r — чтение, w — перезапись, a — дозапись.",
         "f.read(), f.readlines(), for line in f.",
         "f.write(\"текст\\n\") — \\n вручную.",
         "with сам закрывает файл."],
        'with open("file.txt", "w", encoding="utf-8") as f:\n    f.write("текст\\n")',
        """
        with open("a.txt", "w", encoding="utf-8") as f:
            f.write("1\\n2\\n")
        with open("a.txt", encoding="utf-8") as f:
            print(len(f.readlines()))
        """,
        "2",
        ["Режим w стирает файл!", "line.strip() убирает \\n."]),
    tasks=[
        task("l4_03_t1", "easy", "write", "Записать и прочитать",
             "Запишите в файл `hello.txt` строку `Привет, файл!`, затем прочитайте файл и выведите его содержимое.",
             'with open("hello.txt", "w", encoding="utf-8") as f:\n    f.write("Привет, файл!")\nwith open("hello.txt", encoding="utf-8") as f:\n    print(f.read())',
             [io("", "Привет, файл!")], ["Два блока with: на запись и на чтение."]),
        task("l4_03_t2", "medium", "write", "Список в файл",
             "Прочитайте слова через пробел, запишите каждое слово в файл `words.txt` на отдельной строке. Затем прочитайте файл и выведите количество строк в нём.",
             'words = input().split()\nwith open("words.txt", "w", encoding="utf-8") as f:\n    for w in words:\n        f.write(w + "\\n")\nwith open("words.txt", encoding="utf-8") as f:\n    print(len(f.readlines()))',
             [io("a b c", "3"), io("один", "1"), io("x y z w", "4", hidden=True)], ["Добавляйте \\n к каждому слову.", "readlines() возвращает список строк."]),
        predict("l4_03_t3", "medium", "w или a", 'with open("t.txt", "w", encoding="utf-8") as f:\n    f.write("A")\nwith open("t.txt", "w", encoding="utf-8") as f:\n    f.write("B")\nwith open("t.txt", "a", encoding="utf-8") as f:\n    f.write("C")\nprint(open("t.txt", encoding="utf-8").read())',
                "BC", ["Режим w стирает содержимое."], "Второе открытие в w стёрло A, затем a дописало C."),
        task("l4_03_t4", "medium", "fix", "Лишние пустые строки",
             "Программа выводит строки файла с пустыми строками между ними. Исправьте, чтобы вывод был `1\\n2\\n3`.",
             'with open("n.txt", "w", encoding="utf-8") as f:\n    f.write("1\\n2\\n3\\n")\nwith open("n.txt", encoding="utf-8") as f:\n    for line in f:\n        print(line.strip())',
             [io("", "1\n2\n3")], ["Каждая прочитанная строка уже содержит \\n.", "strip()"],
             starter='with open("n.txt", "w", encoding="utf-8") as f:\n    f.write("1\\n2\\n3\\n")\nwith open("n.txt", encoding="utf-8") as f:\n    for line in f:\n        print(line)'),
        task("l4_03_t5", "hard", "practical", "Дневник",
             """
             Напишите функции `add_entry(text)` — дописывает строку в файл `diary.txt`, и `read_entries()` — возвращает список записей (без \\n). Если файла нет, read_entries() возвращает пустой список (обработайте FileNotFoundError).
             """,
             'def add_entry(text):\n    with open("diary.txt", "a", encoding="utf-8") as f:\n        f.write(text + "\\n")\n\ndef read_entries():\n    try:\n        with open("diary.txt", encoding="utf-8") as f:\n            return [line.rstrip("\\n") for line in f]\n    except FileNotFoundError:\n        return []',
             [asrt("import os\nif os.path.exists('diary.txt'):\n    os.remove('diary.txt')\nassert read_entries() == []\nadd_entry('Начал учить файлы')\nadd_entry('Решил задачу')\nassert read_entries() == ['Начал учить файлы', 'Решил задачу'], read_entries()")],
             ["Режим a для дозаписи.", "try/except FileNotFoundError в read_entries."]),
    ],
    quiz=[
        q("Что делает режим 'w'?", ["Дописывает в конец", "Стирает файл и записывает заново", "Только читает"], 1, "w перезаписывает содержимое."),
        q("Зачем использовать with при работе с файлами?", ["Быстрее читать", "Файл закроется автоматически", "Без with нельзя открыть файл"], 1, "with гарантирует закрытие файла."),
        q("Какой режим для дозаписи?", ["r", "a", "x"], 1, "a — append."),
        q("Что вернёт f.readlines()?", ["Строку", "Список строк", "Число строк"], 1, "readlines возвращает список строк с \\n."),
    ],
    sources=[docs("Reading and Writing Files", "tutorial/inputoutput.html#reading-and-writing-files")],
))

L.append(lesson(
    "l4_04", "Чтение и запись данных: CSV", 20,
    summary="Табличные данные в формате CSV и модуль csv.",
    theory="""
    ## Что такое CSV
    **CSV** (Comma-Separated Values) — простой формат таблиц: каждая строка — запись, значения разделены запятыми. Его открывают Excel, Google Таблицы, базы данных.
    ```
    name,age,city
    Аня,20,Москва
    Ян,31,Казань
    ```

    ## Модуль csv
    Можно разбирать строки вручную через `split(",")`, но если в значениях есть запятые или кавычки — это ломается. Модуль `csv` делает это правильно.

    ### Запись
    ```
    import csv
    with open("people.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["name", "age"])
        writer.writerow(["Аня", 20])
    ```

    ### Чтение
    ```
    with open("people.csv", newline="", encoding="utf-8") as f:
        for row in csv.reader(f):
            print(row)        # ['name', 'age'] ...
    ```

    ### Словари: DictReader и DictWriter
    `csv.DictReader` читает каждую строку как словарь с ключами из заголовка — удобно обращаться по имени столбца: `row["age"]`.

    ## Важно
    - Все значения читаются как **строки** — числа преобразуйте через int()/float().
    - `newline=""` при открытии — рекомендация документации модуля csv.

    ## Частые ошибки новичков
    ! Забыть пропустить строку заголовка при подсчётах (или используйте DictReader).
    ! Складывать строки вместо чисел: "20" + "31".
    """,
    examples=[
        ex("Запись и чтение CSV",
           """
           import csv
           rows = [["name", "score"], ["Аня", 90], ["Ян", 75]]
           with open("scores.csv", "w", newline="", encoding="utf-8") as f:
               csv.writer(f).writerows(rows)
           with open("scores.csv", newline="", encoding="utf-8") as f:
               for row in csv.reader(f):
                   print(row)
           """,
           ["Подключаем модуль csv.", "Данные: заголовок и две строки.", "Открываем файл на запись.", "Записываем все строки сразу.", "Открываем на чтение.", "Каждая строка CSV — список…", "…выводим."],
           """
           ['name', 'score']
           ['Аня', '90']
           ['Ян', '75']
           """,
           "Числа записались как текст и прочитались как строки '90' и '75'."),
        ex("DictReader и подсчёт",
           """
           import csv
           with open("scores.csv", newline="", encoding="utf-8") as f:
               data = list(csv.DictReader(f))
           total = sum(int(r["score"]) for r in data)
           print(data[0]["name"], total / len(data))
           """,
           ["Модуль csv.", "Открываем файл из прошлого примера.", "Каждая строка — словарь по заголовку.", "Суммируем баллы, преобразовав в int.", "Имя первого и средний балл."],
           "Аня 82.5",
           "DictReader использует первую строку как ключи, поэтому заголовок не попадает в данные."),
    ],
    note=note(
        "CSV",
        "CSV — текстовый формат таблиц со значениями через запятую.",
        ["import csv.",
         "csv.writer(f).writerow([...]).",
         "csv.reader(f) — строки как списки.",
         "csv.DictReader(f) — строки как словари.",
         "Значения читаются как строки.",
         "open(..., newline=\"\", encoding=\"utf-8\")."],
        """
        import csv
        with open("f.csv", newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                ...
        """,
        """
        import csv, io
        text = "a,b\\n1,2\\n"
        for row in csv.DictReader(io.StringIO(text)):
            print(row["a"], row["b"])
        """,
        "1 2",
        ["Числа → int()/float().", "Значения с запятыми csv берёт в кавычки сам."]),
    tasks=[
        task("l4_04_t1", "easy", "write", "Разбор строки CSV",
             "Прочитайте строку вида `Аня,20,Москва` и выведите каждое значение на отдельной строке.",
             'for part in input().split(","):\n    print(part)',
             [io("Аня,20,Москва", "Аня\n20\nМосква"), io("a,b", "a\nb", hidden=True)], ["split(\",\")"]),
        task("l4_04_t2", "medium", "write", "Записать таблицу",
             "Напишите функцию `save(rows, filename)`, которая записывает список списков в CSV-файл модулем csv. Проверка прочитает файл.",
             'import csv\n\ndef save(rows, filename):\n    with open(filename, "w", newline="", encoding="utf-8") as f:\n        csv.writer(f).writerows(rows)',
             [asrt("save([['a', 'b'], [1, 2]], 't.csv')\nassert open('t.csv', encoding='utf-8').read().splitlines() == ['a,b', '1,2']"),
              asrt("save([['Москва, Россия', 1]], 'q.csv')\nassert open('q.csv', encoding='utf-8').read().strip() == '\"Москва, Россия\",1'", hidden=True)],
             ["csv.writer(f).writerows(rows)", "newline=\"\" при открытии."]),
        task("l4_04_t3", "medium", "write", "Средний возраст из CSV",
             "Функция `avg_age(filename)` читает CSV с заголовком `name,age` и возвращает средний возраст (float). Используйте DictReader.",
             'import csv\n\ndef avg_age(filename):\n    with open(filename, newline="", encoding="utf-8") as f:\n        ages = [int(r["age"]) for r in csv.DictReader(f)]\n    return sum(ages) / len(ages)',
             [asrt("open('p.csv', 'w', encoding='utf-8').write('name,age\\nА,20\\nБ,30\\n')\nassert avg_age('p.csv') == 25.0"),
              asrt("open('p2.csv', 'w', encoding='utf-8').write('name,age\\nА,1\\n')\nassert avg_age('p2.csv') == 1.0", hidden=True)],
             ["int(r[\"age\"]) — значения строки.", "DictReader пропускает заголовок сам."]),
        task("l4_04_t4", "medium", "fix", "Строки вместо чисел",
             "Функция должна вернуть сумму цен из CSV `item,price`, но возвращает склеенную строку. Исправьте.",
             'import csv\n\ndef total(filename):\n    with open(filename, newline="", encoding="utf-8") as f:\n        return sum(float(r["price"]) for r in csv.DictReader(f))',
             [asrt("open('c.csv', 'w', encoding='utf-8').write('item,price\\nхлеб,50\\nсыр,250.5\\n')\nassert total('c.csv') == 300.5, total('c.csv')")],
             ["Значения из CSV — строки."],
             starter='import csv\n\ndef total(filename):\n    with open(filename, newline="", encoding="utf-8") as f:\n        s = ""\n        for r in csv.DictReader(f):\n            s += r["price"]\n        return s'),
        task("l4_04_t5", "hard", "practical", "Отчёт по продажам",
             """
             Функция `report(filename)` читает CSV `date,product,qty,price` и возвращает словарь продукт → выручка (qty * price, float), отсортированный по убыванию выручки (обычный dict, порядок ключей важен).
             """,
             'import csv\n\ndef report(filename):\n    res = {}\n    with open(filename, newline="", encoding="utf-8") as f:\n        for r in csv.DictReader(f):\n            res[r["product"]] = res.get(r["product"], 0) + int(r["qty"]) * float(r["price"])\n    return dict(sorted(res.items(), key=lambda kv: kv[1], reverse=True))',
             [asrt("open('s.csv', 'w', encoding='utf-8').write('date,product,qty,price\\n1,чай,2,100\\n1,кофе,1,300\\n2,чай,3,100\\n')\nr = report('s.csv')\nassert r == {'чай': 500.0, 'кофе': 300.0}, r\nassert list(r) == ['чай', 'кофе']")],
             ["Накопите выручку в словаре через get.", "dict(sorted(items, key=..., reverse=True))."]),
    ],
    quiz=[
        q("Что означает CSV?", ["Comma-Separated Values", "Code Source Version", "Compressed Simple Vector"], 0, "Значения, разделённые запятыми."),
        q("Какой тип у значений, прочитанных csv.reader?", ["int", "str", "зависит от данных"], 1, "csv всегда возвращает строки."),
        q("Чем удобен DictReader?", ["Быстрее", "Обращение к столбцам по имени заголовка", "Не требует файла"], 1, "Каждая строка — словарь."),
        qt("Сколько элементов в списке?", "3", "split(',') делит строку на три части.", code='print(len("a,b,c".split(",")))'),
    ],
    sources=[docs("csv — CSV File Reading and Writing", "library/csv.html")],
))

L.append(lesson(
    "l4_05", "Модули, библиотеки и import", 20,
    summary="Стандартная библиотека, import, from ... import, свои модули.",
    theory="""
    ## Что такое модуль
    **Модуль** — файл с кодом Python (функции, классы, переменные), который можно подключить в другую программу. **Библиотека (пакет)** — набор модулей.

    ## Способы импорта
    ```
    import math                 # весь модуль: math.sqrt(16)
    from math import sqrt, pi   # конкретные имена: sqrt(16)
    import datetime as dt       # псевдоним: dt.date.today()
    ```
    Избегайте `from module import *` — непонятно, откуда взялись имена, и они могут перекрыть ваши.

    ## Стандартная библиотека — «батарейки в комплекте»
    - `math` — математика: sqrt, ceil, floor, pi.
    - `random` — случайные числа: randint, choice, shuffle.
    - `datetime` — даты и время.
    - `os`, `pathlib` — файлы и папки.
    - `json`, `csv` — форматы данных.
    - `collections` — Counter, defaultdict, deque.
    - `statistics` — mean, median.

    ## Свой модуль
    Файл `utils.py` с функцией `greet()` подключается так: `import utils` → `utils.greet()`.

    ## Блок if __name__ == "__main__"
    ```
    if __name__ == "__main__":
        main()
    ```
    Код внутри выполняется, только если файл запущен напрямую, а не импортирован.

    ## Внешние библиотеки
    Устанавливаются через `pip` (тема уровня 5): requests, pandas, flask.

    ## Частые ошибки новичков
    ! Назвать свой файл как модуль стандартной библиотеки: `random.py`, `math.py` — Python импортирует ваш файл вместо настоящего модуля.
    ! Забыть префикс: после `import math` нужно писать `math.sqrt`, а не `sqrt`.
    """,
    examples=[
        ex("math и random",
           """
           import math
           import random
           print(math.sqrt(81), math.ceil(2.1), math.floor(2.9))
           random.seed(1)
           print(random.randint(1, 100))
           """,
           ["Модуль математики.", "Модуль случайных чисел.", "Корень, округление вверх и вниз.", "Фиксируем «зерно», чтобы результат был повторяемым.", "Случайное число от 1 до 100."],
           """
           9.0 3 2
           18
           """,
           "random.seed(1) делает последовательность случайных чисел одинаковой при каждом запуске — удобно для проверки."),
        ex("Counter и datetime",
           """
           from collections import Counter
           from datetime import date
           c = Counter("абракадабра")
           print(c.most_common(2))
           d = date(2026, 12, 31) - date(2026, 11, 30)
           print(d.days)
           """,
           ["Импортируем Counter.", "Импортируем date.", "Считаем буквы.", "Две самые частые.", "Разница дат.", "Количество дней."],
           """
           [('а', 5), ('б', 2)]
           31
           """,
           "Counter — словарь-счётчик из стандартной библиотеки; вычитание дат даёт timedelta."),
    ],
    note=note(
        "Модули и import",
        "Модуль — файл с кодом Python, подключаемый через import.",
        ["import модуль → модуль.имя.",
         "from модуль import имя → имя.",
         "import модуль as псевдоним.",
         "Стандартная библиотека: math, random, datetime, json, os, collections.",
         "if __name__ == \"__main__\": — код только при прямом запуске."],
        "import math\nfrom random import randint",
        """
        import math
        from statistics import mean
        print(math.pi > 3, mean([1, 2, 3]))
        """,
        "True 2",
        ["Не называйте файлы random.py, math.py.", "from x import * — плохая практика."]),
    tasks=[
        task("l4_05_t1", "easy", "write", "Гипотенуза",
             "Прочитайте катеты a и b (целые) и выведите гипотенузу, используя `math.sqrt` (или `math.hypot`), округлив до 2 знаков.",
             "import math\na = int(input())\nb = int(input())\nprint(round(math.sqrt(a * a + b * b), 2))",
             [io("3\n4", "5.0"), io("1\n1", "1.41"), io("5\n12", "13.0", hidden=True)], ["import math", "math.sqrt(a*a + b*b)"]),
        task("l4_05_t2", "easy", "write", "Самое частое слово",
             "Прочитайте слова через пробел и с помощью `collections.Counter` выведите самое частое слово и сколько раз оно встретилось (через пробел). При равенстве — то, что встретилось раньше.",
             "from collections import Counter\nword, n = Counter(input().split()).most_common(1)[0]\nprint(word, n)",
             [io("a b a c a b", "a 3"), io("кот пёс пёс", "пёс 2"), io("x y", "x 1", hidden=True)], ["most_common(1) возвращает список из одной пары."]),
        task("l4_05_t3", "medium", "write", "Дней до даты",
             "Напишите функцию `days_between(d1, d2)`, принимающую строки дат `ГГГГ-ММ-ДД` и возвращающую количество дней от d1 до d2. Используйте `datetime.date.fromisoformat`.",
             "from datetime import date\n\ndef days_between(d1, d2):\n    return (date.fromisoformat(d2) - date.fromisoformat(d1)).days",
             [asrt("assert days_between('2026-01-01', '2026-12-31') == 364"), asrt("assert days_between('2024-02-28', '2024-03-01') == 2"), asrt("assert days_between('2026-05-05', '2026-05-01') == -4", hidden=True)],
             ["date.fromisoformat('2026-01-01')", "Разность дат имеет атрибут .days."]),
        task("l4_05_t4", "medium", "fix", "Забытый префикс",
             "Программа падает с NameError. Исправьте импорт или вызов, чтобы она вывела `4.0`.",
             "import math\nprint(math.sqrt(16))", [io("", "4.0")], ["После import math нужно писать math.sqrt."],
             starter="import math\nprint(sqrt(16))"),
        task("l4_05_t5", "hard", "practical", "Генератор случайного пароля",
             """
             Напишите функцию `make_password(length, seed)`, которая создаёт пароль заданной длины из букв (a–z, A–Z) и цифр, используя `random.Random(seed)` и `string.ascii_letters + string.digits`.
             Пароль должен быть одинаковым при одинаковом seed. Требования: правильная длина, только допустимые символы.
             """,
             "import random\nimport string\n\ndef make_password(length, seed):\n    rnd = random.Random(seed)\n    chars = string.ascii_letters + string.digits\n    return ''.join(rnd.choice(chars) for _ in range(length))",
             [asrt("import string\np = make_password(12, 1)\nassert len(p) == 12\nassert all(c in string.ascii_letters + string.digits for c in p)"),
              asrt("assert make_password(8, 42) == make_password(8, 42), 'Одинаковый seed — одинаковый пароль'"),
              asrt("assert make_password(8, 1) != make_password(8, 2)", hidden=True), asrt("assert make_password(0, 5) == ''", hidden=True)],
             ["random.Random(seed) — собственный генератор.", "rnd.choice(chars) — случайный символ."]),
    ],
    quiz=[
        q("Как вызвать sqrt после import math?", ["sqrt(4)", "math.sqrt(4)", "math->sqrt(4)"], 1, "Имена модуля доступны через точку."),
        q("Зачем нужен if __name__ == '__main__'?", ["Ускоряет код", "Код выполняется только при прямом запуске файла", "Это обязательная строка"], 1, "При импорте модуля этот блок не выполняется."),
        q("Почему нельзя назвать свой файл random.py?", ["Это запрещено", "Он перекроет модуль стандартной библиотеки", "Python не запускает такие файлы"], 1, "import random подключит ваш файл."),
        qt("Что выведет код?", "3", "ceil округляет вверх.", code="import math\nprint(math.ceil(2.01))"),
    ],
    sources=[docs("Modules", "tutorial/modules.html"), docs("Brief Tour of the Standard Library", "tutorial/stdlib.html")],
))

L.append(lesson(
    "l4_06", "ООП: классы и объекты", 25,
    summary="Класс как чертёж, объект как экземпляр, атрибуты и методы.",
    theory="""
    ## Что такое ООП
    **Объектно-ориентированное программирование** — способ описывать программу как набор объектов, у которых есть **данные** (атрибуты) и **поведение** (методы).

    ## Класс и объект
    - **Класс** — чертёж, шаблон: «Собака: есть имя, умеет лаять».
    - **Объект (экземпляр)** — конкретная вещь по чертежу: «собака Рекс».

    ```
    class Dog:
        def bark(self):
            print("Гав!")

    rex = Dog()      # создаём объект
    rex.bark()       # вызываем метод
    ```

    ## self
    `self` — ссылка на сам объект. Через неё метод получает доступ к данным именно этого объекта. Python передаёт self автоматически: `rex.bark()` — это `Dog.bark(rex)`.

    ## Атрибуты
    ```
    rex.name = "Рекс"
    print(rex.name)
    ```
    Обычно атрибуты задают в конструкторе (следующий урок).

    ## Атрибуты класса
    Переменная, объявленная в теле класса, общая для всех объектов: `species = "собака"`.

    ## Вы уже пользовались объектами
    Строки, списки, словари — объекты! `"abc".upper()` — вызов метода объекта-строки. `type([])` → `<class 'list'>`.

    ## Частые ошибки новичков
    ! Забыть `self` первым параметром метода — TypeError: takes 0 positional arguments but 1 was given.
    ! Вызывать метод у класса, а не у объекта: `Dog.bark()` без объекта.
    ! Забыть скобки при создании объекта: `rex = Dog` — это сам класс, а не объект.
    """,
    examples=[
        ex("Класс с методами",
           """
           class Counter:
               def start(self):
                   self.value = 0
               def tick(self):
                   self.value += 1

           c = Counter()
           c.start()
           c.tick()
           c.tick()
           print(c.value)
           """,
           ["Объявляем класс.", "Метод start…", "…создаёт атрибут value у объекта.", "Метод tick…", "…увеличивает value этого объекта.", "Создаём объект.", "Вызываем start.", "Увеличиваем.", "Ещё раз.", "Читаем атрибут."],
           "2",
           "self.value — атрибут конкретного объекта c. Каждый вызов tick() меняет именно его."),
        ex("Два независимых объекта",
           """
           class Box:
               kind = "коробка"
               def put(self, item):
                   self.item = item

           a = Box()
           b = Box()
           a.put("книга")
           b.put("мяч")
           print(a.item, b.item, a.kind)
           """,
           ["Класс Box.", "Атрибут класса — общий для всех.", "Метод с параметром.", "Сохраняем в атрибут объекта.", "Первый объект.", "Второй объект.", "Кладём в a.", "Кладём в b.", "У каждого своё содержимое, kind — общий."],
           "книга мяч коробка",
           "Атрибуты объекта (item) у каждого свои, атрибут класса (kind) общий."),
    ],
    note=note(
        "Классы и объекты",
        "Класс — шаблон для создания объектов; объект — экземпляр класса со своими данными.",
        ["class ИмяКласса: — имя с заглавной (CamelCase).",
         "Метод — функция внутри класса, первый параметр self.",
         "obj = ИмяКласса() — создать объект.",
         "obj.метод(), obj.атрибут.",
         "self — ссылка на текущий объект."],
        """
        class Имя:
            def метод(self):
                ...
        obj = Имя()
        """,
        """
        class Cat:
            def say(self):
                return "Мяу"

        c = Cat()
        print(c.say())
        """,
        "Мяу",
        ["Без self в методе — TypeError.", "obj = Класс — без скобок объект не создаётся."]),
    tasks=[
        task("l4_06_t1", "easy", "write", "Первый класс",
             "Создайте класс `Robot` с методом `hello(self)`, который возвращает строку `Я робот`.",
             'class Robot:\n    def hello(self):\n        return "Я робот"',
             [asrt("r = Robot()\nassert r.hello() == 'Я робот'")], ["class Robot:", "def hello(self): return ..."]),
        task("l4_06_t2", "medium", "fix", "Забытый self",
             "Метод `area` класса `Square` должен возвращать площадь квадрата со стороной self.side, но падает с TypeError. Исправьте.",
             "class Square:\n    def set_side(self, side):\n        self.side = side\n    def area(self):\n        return self.side ** 2",
             [asrt("s = Square()\ns.set_side(3)\nassert s.area() == 9")], ["Первым параметром метода всегда идёт self."],
             starter="class Square:\n    def set_side(self, side):\n        self.side = side\n    def area():\n        return self.side ** 2"),
        predict("l4_06_t3", "medium", "Общий и личный атрибут", "class A:\n    x = 1\n\na = A()\nb = A()\na.x = 5\nprint(a.x, b.x, A.x)", "5 1 1",
                ["a.x = 5 создаёт атрибут у объекта a."], "У a появился свой x = 5, b и класс по-прежнему видят атрибут класса x = 1."),
        task("l4_06_t4", "medium", "write", "Копилка",
             "Создайте класс `PiggyBank` с методами `setup(self)` (задаёт self.total = 0), `add(self, amount)` (прибавляет) и `get_total(self)` (возвращает сумму).",
             "class PiggyBank:\n    def setup(self):\n        self.total = 0\n    def add(self, amount):\n        self.total += amount\n    def get_total(self):\n        return self.total",
             [asrt("p = PiggyBank()\np.setup()\np.add(10)\np.add(5)\nassert p.get_total() == 15"), asrt("a = PiggyBank(); a.setup(); b = PiggyBank(); b.setup(); a.add(1)\nassert b.get_total() == 0", hidden=True)],
             ["Каждый метод принимает self.", "self.total += amount"]),
        task("l4_06_t5", "hard", "practical", "Список задач",
             """
             Создайте класс `TodoList` с методами:
             - `setup(self)` — создаёт пустой список `self.tasks`;
             - `add(self, title)` — добавляет задачу (словарь `{"title": title, "done": False}`);
             - `complete(self, title)` — отмечает задачу выполненной, возвращает True, если нашлась, иначе False;
             - `pending(self)` — возвращает список названий невыполненных задач.
             """,
             'class TodoList:\n    def setup(self):\n        self.tasks = []\n    def add(self, title):\n        self.tasks.append({"title": title, "done": False})\n    def complete(self, title):\n        for t in self.tasks:\n            if t["title"] == title:\n                t["done"] = True\n                return True\n        return False\n    def pending(self):\n        return [t["title"] for t in self.tasks if not t["done"]]',
             [asrt("t = TodoList(); t.setup()\nt.add('Урок'); t.add('Конспект'); t.add('Тест')\nassert t.complete('Конспект') is True\nassert t.complete('Нет такой') is False\nassert t.pending() == ['Урок', 'Тест']")],
             ["Храните задачи как список словарей.", "В complete ищите задачу циклом."]),
    ],
    quiz=[
        q("Что такое объект?", ["Шаблон", "Экземпляр класса", "Модуль"], 1, "Класс — шаблон, объект — конкретный экземпляр."),
        q("Что такое self?", ["Имя класса", "Ссылка на текущий объект", "Ключевое слово для импорта"], 1, "Через self метод работает с данными своего объекта."),
        q("Как создать объект класса Car?", ["Car", "Car()", "new Car"], 1, "Вызов класса со скобками создаёт объект."),
        q("Как принято называть классы?", ["snake_case", "CamelCase", "UPPERCASE"], 1, "Классы — с заглавной: MyClass."),
    ],
    sources=[docs("Classes", "tutorial/classes.html")],
))

L.append(lesson(
    "l4_07", "Конструкторы и магические методы", 20,
    summary="__init__, __str__, __repr__, __eq__.",
    theory="""
    ## Конструктор __init__
    `__init__` вызывается **автоматически** при создании объекта и задаёт начальные значения атрибутов:
    ```
    class User:
        def __init__(self, name, age):
            self.name = name
            self.age = age

    u = User("Аня", 20)
    print(u.name)
    ```
    Аргументы при создании объекта `User("Аня", 20)` передаются в __init__ (self — автоматически).

    ## Значения по умолчанию
    `def __init__(self, name, age=18):` — как у обычных функций.

    ## Магические (dunder) методы
    Методы с двумя подчёркиваниями задают поведение объекта во встроенных операциях:
    - `__str__(self)` — строка для `print(obj)` и `str(obj)`: понятная человеку.
    - `__repr__(self)` — «техническое» представление (в списках, в отладке).
    - `__eq__(self, other)` — сравнение `==`.
    - `__len__(self)` — `len(obj)`.
    - `__add__(self, other)` — оператор `+`.

    ## Частые ошибки новичков
    ! Писать `_init_` с одним подчёркиванием или `__int__` — конструктор не вызовется.
    ! Забыть `self.` перед атрибутом: `name = name` создаёт локальную переменную, а не атрибут.
    ! `__str__` должен **возвращать** строку, а не печатать её.
    """,
    examples=[
        ex("Конструктор и __str__",
           """
           class Book:
               def __init__(self, title, pages=100):
                   self.title = title
                   self.pages = pages
               def __str__(self):
                   return f"«{self.title}», {self.pages} стр."

           b = Book("Python для всех", 320)
           print(b)
           print(Book("Заметки"))
           """,
           ["Класс книги.", "Конструктор с параметром по умолчанию.", "Сохраняем название.", "Сохраняем страницы.", "Строковое представление…", "…возвращаем строку.", "Создаём объект — вызывается __init__.", "print вызывает __str__.", "pages по умолчанию."],
           """
           «Python для всех», 320 стр.
           «Заметки», 100 стр.
           """,
           "__init__ заполнил атрибуты, __str__ определил, как объект выглядит при выводе."),
        ex("Сравнение и сложение",
           """
           class Money:
               def __init__(self, rub):
                   self.rub = rub
               def __add__(self, other):
                   return Money(self.rub + other.rub)
               def __eq__(self, other):
                   return self.rub == other.rub
               def __repr__(self):
                   return f"Money({self.rub})"

           print(Money(100) + Money(50), Money(5) == Money(5))
           """,
           ["Класс денег.", "Конструктор.", "Сохраняем сумму.", "Оператор +…", "…возвращает новый объект.", "Оператор ==…", "…сравнивает суммы.", "Представление для вывода…", "…строка.", "Используем + и ==."],
           "Money(150) True",
           "Python превращает a + b в a.__add__(b), а a == b — в a.__eq__(b). Без __eq__ объекты сравнивались бы по «адресу» и были бы не равны."),
    ],
    note=note(
        "Конструктор __init__",
        "__init__ — метод, автоматически вызываемый при создании объекта для задания его атрибутов.",
        ["def __init__(self, параметры): self.x = x.",
         "Объект: Класс(аргументы).",
         "__str__ — вывод для человека (return строки).",
         "__repr__ — техническое представление.",
         "__eq__, __add__, __len__ — операторы."],
        """
        class Имя:
            def __init__(self, a):
                self.a = a
            def __str__(self):
                return f"Имя({self.a})"
        """,
        """
        class P:
            def __init__(self, x, y):
                self.x, self.y = x, y
            def __str__(self):
                return f"({self.x}, {self.y})"

        print(P(1, 2))
        """,
        "(1, 2)",
        ["Два подчёркивания с каждой стороны.", "self.name = name, а не name = name."]),
    tasks=[
        task("l4_07_t1", "easy", "write", "Класс Point",
             "Создайте класс `Point` с конструктором `(self, x, y)` и методом `__str__`, возвращающим `(x, y)`.",
             'class Point:\n    def __init__(self, x, y):\n        self.x = x\n        self.y = y\n    def __str__(self):\n        return f"({self.x}, {self.y})"',
             [asrt("p = Point(3, 4)\nassert p.x == 3 and p.y == 4\nassert str(p) == '(3, 4)'"), asrt("assert str(Point(-1, 0)) == '(-1, 0)'", hidden=True)],
             ["self.x = x в __init__.", "__str__ возвращает f-строку."]),
        task("l4_07_t2", "medium", "fix", "Атрибут не сохранился",
             "Объект `Student('Аня')` должен иметь атрибут name, но возникает AttributeError. Исправьте конструктор.",
             "class Student:\n    def __init__(self, name):\n        self.name = name",
             [asrt("assert Student('Аня').name == 'Аня'")], ["Нужно сохранить значение в self."],
             starter="class Student:\n    def __init__(self, name):\n        name = name"),
        task("l4_07_t3", "medium", "write", "Прямоугольник",
             "Создайте класс `Rect(width, height)` с методами `area()`, `perimeter()` и `__eq__`, считающим прямоугольники равными, если равны площади.",
             "class Rect:\n    def __init__(self, width, height):\n        self.width = width\n        self.height = height\n    def area(self):\n        return self.width * self.height\n    def perimeter(self):\n        return 2 * (self.width + self.height)\n    def __eq__(self, other):\n        return self.area() == other.area()",
             [asrt("r = Rect(3, 4)\nassert r.area() == 12 and r.perimeter() == 14"), asrt("assert Rect(2, 6) == Rect(3, 4)\nassert not (Rect(1, 1) == Rect(1, 2))")],
             ["__eq__(self, other) возвращает True/False."]),
        predict("l4_07_t4", "medium", "__str__ и __repr__", "class T:\n    def __str__(self):\n        return 'str'\n    def __repr__(self):\n        return 'repr'\n\nt = T()\nprint(t)\nprint([t])", "str\n[repr]",
                ["Внутри списка используется __repr__."], "print(t) вызывает __str__, а при выводе списка элементы показываются через __repr__."),
        task("l4_07_t5", "hard", "practical", "Вектор",
             "Создайте класс `Vector(x, y)` с операторами `+` (сумма векторов), `*` с числом (`__mul__`, умножение на скаляр), `__eq__`, `__abs__` (длина вектора) и `__repr__` в формате `Vector(x, y)`.",
             "class Vector:\n    def __init__(self, x, y):\n        self.x = x\n        self.y = y\n    def __add__(self, other):\n        return Vector(self.x + other.x, self.y + other.y)\n    def __mul__(self, k):\n        return Vector(self.x * k, self.y * k)\n    def __eq__(self, other):\n        return self.x == other.x and self.y == other.y\n    def __abs__(self):\n        return (self.x ** 2 + self.y ** 2) ** 0.5\n    def __repr__(self):\n        return f\"Vector({self.x}, {self.y})\"",
             [asrt("assert Vector(1, 2) + Vector(3, 4) == Vector(4, 6)"), asrt("assert Vector(1, 2) * 3 == Vector(3, 6)"), asrt("assert abs(Vector(3, 4)) == 5"), asrt("assert repr(Vector(1, -1)) == 'Vector(1, -1)'")],
             ["Каждый оператор возвращает НОВЫЙ Vector.", "__abs__ — длина: (x² + y²) ** 0.5."]),
    ],
    quiz=[
        q("Когда вызывается __init__?", ["При удалении объекта", "При создании объекта", "При вызове print"], 1, "Конструктор вызывается автоматически при создании."),
        q("Какой метод определяет вывод print(obj)?", ["__repr__", "__str__", "__print__"], 1, "print использует __str__ (если его нет — __repr__)."),
        q("Что должен делать __str__?", ["Печатать строку", "Возвращать строку", "Ничего не возвращать"], 1, "__str__ возвращает строку."),
        q("Какой метод отвечает за оператор +?", ["__plus__", "__add__", "__sum__"], 1, "a + b → a.__add__(b)."),
    ],
    sources=[docs("Class Objects and __init__", "tutorial/classes.html#class-objects"), docs("Data model: special method names", "reference/datamodel.html#special-method-names")],
))

L.append(lesson(
    "l4_08", "Наследование", 25,
    summary="Создание классов на основе других, super(), переопределение методов.",
    theory="""
    ## Что такое наследование
    **Наследование** позволяет создать новый класс на основе существующего. Дочерний класс получает все атрибуты и методы родителя и может добавлять свои или менять поведение.
    ```
    class Animal:
        def __init__(self, name):
            self.name = name
        def speak(self):
            return "..."

    class Dog(Animal):          # Dog наследует Animal
        def speak(self):        # переопределяем метод
            return "Гав"
    ```

    ## Зачем нужно
    - Не дублировать общий код: у всех животных есть имя.
    - Строить иерархии: Пользователь → Администратор, Транспорт → Автомобиль.

    ## super()
    `super()` вызывает метод родителя — чаще всего в конструкторе:
    ```
    class Student(Person):
        def __init__(self, name, school):
            super().__init__(name)   # родительский конструктор
            self.school = school
    ```

    ## Проверки
    - `isinstance(obj, Animal)` — True и для объектов Dog.
    - `issubclass(Dog, Animal)` — True.

    ## Отношение «является»
    Наследуйте, когда дочерний класс **является** разновидностью родителя: собака является животным. Если «имеет» (машина имеет двигатель) — используйте атрибут-объект (композицию).

    ## Частые ошибки новичков
    ! Забыть вызвать `super().__init__()` — атрибуты родителя не создаются, будет AttributeError.
    ! Слишком глубокие иерархии — код трудно понимать.
    """,
    examples=[
        ex("Переопределение и super()",
           """
           class Employee:
               def __init__(self, name, salary):
                   self.name = name
                   self.salary = salary
               def info(self):
                   return f"{self.name}: {self.salary}"

           class Manager(Employee):
               def __init__(self, name, salary, team):
                   super().__init__(name, salary)
                   self.team = team
               def info(self):
                   return super().info() + f", команда {len(self.team)} чел."

           m = Manager("Олег", 200000, ["Аня", "Ян"])
           print(m.info())
           print(isinstance(m, Employee))
           """,
           ["Родительский класс.", "Конструктор родителя.", "Имя.", "Зарплата.", "Метод info…", "…возвращает строку.", "Дочерний класс.", "Свой конструктор…", "…вызывает конструктор родителя…", "…и добавляет атрибут.", "Переопределяем info…", "…дополняя результат родителя.", "Создаём менеджера.", "Вызываем info.", "Менеджер — тоже сотрудник."],
           """
           Олег: 200000, команда 2 чел.
           True
           """,
           "super().__init__ заполнил name и salary, а super().info() вернул базовую строку, которую дочерний класс дополнил."),
        ex("Наследование без изменений",
           """
           class Base:
               def hello(self):
                   return "Привет из Base"

           class Child(Base):
               pass

           print(Child().hello())
           """,
           ["Родитель.", "Его метод.", "Возвращает строку.", "Дочерний класс.", "Ничего не добавляем.", "Метод унаследован."],
           "Привет из Base",
           "pass — пустое тело. Child получил метод hello от Base."),
    ],
    note=note(
        "Наследование",
        "Наследование — создание класса на основе другого с получением его атрибутов и методов.",
        ["class Child(Parent): — наследование.",
         "Переопределение — метод с тем же именем.",
         "super().__init__(...) — конструктор родителя.",
         "super().метод() — метод родителя.",
         "isinstance(obj, Parent) — True для потомков."],
        """
        class Child(Parent):
            def __init__(self, a, b):
                super().__init__(a)
                self.b = b
        """,
        """
        class A:
            def who(self):
                return "A"
        class B(A):
            def who(self):
                return "B" + super().who()
        print(B().who())
        """,
        "BA",
        ["Не забывайте super().__init__().", "Наследуйте, если «является»."]),
    tasks=[
        task("l4_08_t1", "easy", "write", "Животные",
             "Создайте класс `Animal` с методом `speak()`, возвращающим `...`, и наследников `Cat` и `Dog`, переопределяющих speak: `Мяу` и `Гав`.",
             'class Animal:\n    def speak(self):\n        return "..."\n\nclass Cat(Animal):\n    def speak(self):\n        return "Мяу"\n\nclass Dog(Animal):\n    def speak(self):\n        return "Гав"',
             [asrt("assert Animal().speak() == '...' and Cat().speak() == 'Мяу' and Dog().speak() == 'Гав'"), asrt("assert isinstance(Cat(), Animal) and issubclass(Dog, Animal), 'Cat и Dog должны наследовать Animal'")],
             ["class Cat(Animal):"]),
        task("l4_08_t2", "medium", "fix", "Нет super()",
             "Объект `Student` не имеет атрибута name. Исправьте конструктор, вызвав конструктор родителя.",
             "class Person:\n    def __init__(self, name):\n        self.name = name\n\nclass Student(Person):\n    def __init__(self, name, grade):\n        super().__init__(name)\n        self.grade = grade",
             [asrt("s = Student('Аня', 9)\nassert s.name == 'Аня' and s.grade == 9")], ["super().__init__(name)"],
             starter="class Person:\n    def __init__(self, name):\n        self.name = name\n\nclass Student(Person):\n    def __init__(self, name, grade):\n        self.grade = grade"),
        predict("l4_08_t3", "medium", "Какой метод вызовется", "class A:\n    def f(self):\n        return 'A.f ' + self.g()\n    def g(self):\n        return 'A.g'\n\nclass B(A):\n    def g(self):\n        return 'B.g'\n\nprint(B().f())",
                "A.f B.g", ["self — это объект класса B."], "f унаследован от A, но self.g() ищется сначала в B — поэтому вызывается B.g."),
        task("l4_08_t4", "medium", "write", "Фигуры",
             "Создайте базовый класс `Shape` с методом `area()` (возвращает 0) и `describe()` → `Площадь: X` (X — area()). Наследники: `Circle(r)` (площадь 3.14 * r * r) и `Square(a)`.",
             'class Shape:\n    def area(self):\n        return 0\n    def describe(self):\n        return f"Площадь: {self.area()}"\n\nclass Circle(Shape):\n    def __init__(self, r):\n        self.r = r\n    def area(self):\n        return 3.14 * self.r * self.r\n\nclass Square(Shape):\n    def __init__(self, a):\n        self.a = a\n    def area(self):\n        return self.a * self.a',
             [asrt("assert Square(3).describe() == 'Площадь: 9'"), asrt("assert Circle(1).describe() == 'Площадь: 3.14'"), asrt("assert Shape().describe() == 'Площадь: 0'")],
             ["describe определите только в Shape — он вызовет area() наследника."]),
        task("l4_08_t5", "hard", "practical", "Банковские счета",
             """
             Класс `Account(owner, balance=0)` с методами `deposit(x)` и `withdraw(x)` (ValueError при нехватке средств).
             Наследник `CreditAccount(owner, balance=0, limit=1000)` позволяет уходить в минус до -limit. withdraw переопределите, остальное унаследуйте.
             """,
             'class Account:\n    def __init__(self, owner, balance=0):\n        self.owner = owner\n        self.balance = balance\n    def deposit(self, x):\n        self.balance += x\n    def withdraw(self, x):\n        if x > self.balance:\n            raise ValueError("Недостаточно средств")\n        self.balance -= x\n\nclass CreditAccount(Account):\n    def __init__(self, owner, balance=0, limit=1000):\n        super().__init__(owner, balance)\n        self.limit = limit\n    def withdraw(self, x):\n        if self.balance - x < -self.limit:\n            raise ValueError("Превышен кредитный лимит")\n        self.balance -= x',
             [asrt("a = Account('Аня', 100)\na.deposit(50)\na.withdraw(120)\nassert a.balance == 30\ntry:\n    a.withdraw(100)\n    assert False\nexcept ValueError:\n    pass"),
              asrt("c = CreditAccount('Ян')\nc.withdraw(800)\nassert c.balance == -800\ntry:\n    c.withdraw(300)\n    assert False, 'Лимит 1000 превышен'\nexcept ValueError:\n    pass\nc.deposit(800)\nassert c.balance == 0 and c.owner == 'Ян'")],
             ["В CreditAccount вызовите super().__init__(owner, balance).", "Проверка: balance - x < -limit."]),
    ],
    quiz=[
        q("Как объявить класс B, наследующий A?", ["class B extends A:", "class B(A):", "class B: A"], 1, "Родитель указывается в скобках."),
        q("Зачем super().__init__()?", ["Удалить родителя", "Вызвать конструктор родителя", "Создать новый класс"], 1, "Чтобы родитель инициализировал свои атрибуты."),
        q("Что вернёт isinstance(Dog(), Animal), если Dog наследует Animal?", ["True", "False"], 0, "Объект потомка является и объектом родителя."),
        q("Когда лучше использовать композицию, а не наследование?", ["Когда объект «является» другим", "Когда объект «имеет» другой", "Всегда"], 1, "«Имеет» — атрибут-объект; «является» — наследование."),
    ],
    sources=[docs("Inheritance", "tutorial/classes.html#inheritance")],
))

L.append(lesson(
    "l4_09", "Инкапсуляция", 20,
    summary="Защита данных объекта: _атрибуты, __атрибуты и @property.",
    theory="""
    ## Что такое инкапсуляция
    **Инкапсуляция** — сокрытие внутреннего устройства объекта. Снаружи им пользуются через понятные методы, а данные защищены от неправильных изменений.

    Пример: у банковского счёта нельзя просто написать `balance = -1000000`. Менять баланс можно только через `deposit` и `withdraw`, которые проверяют данные.

    ## Соглашения об именах
    - `name` — публичный атрибут.
    - `_name` — «внутренний»: по соглашению его не трогают снаружи (Python не запрещает, но это сигнал программистам).
    - `__name` — Python переименовывает его в `_Класс__name` (name mangling), чтобы случайно не перекрыть в наследниках.

    ## @property — «умные» атрибуты
    ```
    class Temperature:
        def __init__(self, c):
            self._c = c

        @property
        def celsius(self):
            return self._c

        @celsius.setter
        def celsius(self, value):
            if value < -273.15:
                raise ValueError("Ниже абсолютного нуля")
            self._c = value
    ```
    Снаружи выглядит как обычный атрибут: `t.celsius = 25`, но при присваивании выполняется проверка.

    ## Вычисляемые свойства
    `@property` без setter — свойство только для чтения: `t.fahrenheit` вычисляется из `_c`.

    ## Частые ошибки новичков
    ! Называть свойство и внутренний атрибут одинаково (`self.celsius` внутри setter celsius) — бесконечная рекурсия.
    ! Делать все атрибуты приватными «на всякий случай». Скрывайте то, что действительно нужно защитить.
    """,
    examples=[
        ex("Свойство с проверкой",
           """
           class Product:
               def __init__(self, price):
                   self.price = price
               @property
               def price(self):
                   return self._price
               @price.setter
               def price(self, value):
                   if value < 0:
                       raise ValueError("Цена не может быть отрицательной")
                   self._price = value

           p = Product(100)
           p.price = 150
           print(p.price)
           """,
           ["Класс товара.", "Конструктор…", "…использует setter свойства.", "Декоратор @property объявляет свойство.", "Getter — метод чтения…", "…возвращает внутренний атрибут.", "Объявляем setter…", "…который принимает значение.", "Проверка.", "Ошибка при отрицательной цене.", "Сохраняем во внутренний атрибут.", "Создаём товар.", "Присваивание проходит через setter.", "Чтение — через getter."],
           "150",
           "p.price = 150 выглядит как обычное присваивание, но вызывает метод с проверкой. p.price = -5 вызвал бы ValueError."),
        ex("Свойство только для чтения",
           """
           class Circle:
               def __init__(self, r):
                   self._r = r
               @property
               def area(self):
                   return round(3.14159 * self._r ** 2, 2)

           c = Circle(2)
           print(c.area)
           """,
           ["Класс круга.", "Конструктор.", "Внутренний атрибут радиуса.", "Свойство…", "…вычисляет площадь.", "Возвращаем округлённую площадь.", "Создаём круг.", "Обращаемся без скобок."],
           "12.57",
           "area — вычисляемое свойство без setter; присвоить c.area = 5 нельзя (AttributeError)."),
    ],
    note=note(
        "Инкапсуляция",
        "Инкапсуляция — сокрытие внутренних данных объекта и доступ к ним через контролируемый интерфейс.",
        ["_attr — внутренний (по соглашению).",
         "__attr — name mangling: _Класс__attr.",
         "@property — getter (чтение как атрибута).",
         "@имя.setter — проверка при присваивании.",
         "Свойство без setter — только чтение."],
        """
        @property
        def x(self):
            return self._x
        @x.setter
        def x(self, v):
            self._x = v
        """,
        """
        class A:
            def __init__(self):
                self.__secret = 42
        a = A()
        print(a._A__secret)
        """,
        "42",
        ["Внутри setter пишите self._x, не self.x.", "Python не запрещает доступ, а договаривается о нём."]),
    tasks=[
        task("l4_09_t1", "easy", "write", "Возраст с проверкой",
             "Создайте класс `Person(age)` со свойством `age`: setter вызывает ValueError, если возраст меньше 0 или больше 150.",
             'class Person:\n    def __init__(self, age):\n        self.age = age\n    @property\n    def age(self):\n        return self._age\n    @age.setter\n    def age(self, value):\n        if not 0 <= value <= 150:\n            raise ValueError("Неверный возраст")\n        self._age = value',
             [asrt("p = Person(20)\np.age = 21\nassert p.age == 21"), asrt("try:\n    Person(-1)\n    assert False, 'Ожидался ValueError'\nexcept ValueError:\n    pass"), asrt("p = Person(5)\ntry:\n    p.age = 200\n    assert False\nexcept ValueError:\n    assert p.age == 5", hidden=True)],
             ["@property + @age.setter.", "Храните значение в self._age."]),
        task("l4_09_t2", "medium", "fix", "Бесконечная рекурсия",
             "Setter свойства `name` вызывает RecursionError. Исправьте класс.",
             "class User:\n    def __init__(self, name):\n        self.name = name\n    @property\n    def name(self):\n        return self._name\n    @name.setter\n    def name(self, value):\n        self._name = value.strip()",
             [asrt("u = User('  Аня ')\nassert u.name == 'Аня'")], ["Внутри setter нельзя присваивать self.name — это снова вызовет setter."],
             starter="class User:\n    def __init__(self, name):\n        self.name = name\n    @property\n    def name(self):\n        return self.name\n    @name.setter\n    def name(self, value):\n        self.name = value.strip()"),
        predict("l4_09_t3", "medium", "Name mangling", "class A:\n    def __init__(self):\n        self.__x = 1\n        self._y = 2\n\na = A()\nprint(a._y, hasattr(a, '__x'), a._A__x)", "2 False 1",
                ["__x переименовывается в _A__x."], "_y доступен как есть, __x хранится под именем _A__x."),
        task("l4_09_t4", "hard", "practical", "Защищённый счёт",
             """
             Класс `Wallet` хранит баланс во внутреннем атрибуте `_balance` (начально 0).
             - свойство `balance` только для чтения;
             - `deposit(x)` — ValueError, если x <= 0;
             - `spend(x)` — ValueError, если x <= 0 или x > баланса;
             - свойство `history` — копия списка операций вида `+100`, `-30` (изменение возвращённого списка не должно влиять на объект).
             """,
             'class Wallet:\n    def __init__(self):\n        self._balance = 0\n        self._history = []\n    @property\n    def balance(self):\n        return self._balance\n    @property\n    def history(self):\n        return list(self._history)\n    def deposit(self, x):\n        if x <= 0:\n            raise ValueError("Сумма должна быть положительной")\n        self._balance += x\n        self._history.append(f"+{x}")\n    def spend(self, x):\n        if x <= 0 or x > self._balance:\n            raise ValueError("Нельзя потратить")\n        self._balance -= x\n        self._history.append(f"-{x}")',
             [asrt("w = Wallet()\nw.deposit(100)\nw.spend(30)\nassert w.balance == 70\nassert w.history == ['+100', '-30']"),
              asrt("w = Wallet()\ntry:\n    w.balance = 1000\n    assert False, 'balance должен быть только для чтения'\nexcept AttributeError:\n    pass"),
              asrt("w = Wallet(); w.deposit(5)\nh = w.history\nh.append('+999')\nassert w.history == ['+5'], 'history должна возвращать копию'"),
              asrt("w = Wallet()\nfor bad in (lambda: w.deposit(0), lambda: w.spend(1)):\n    try:\n        bad(); assert False\n    except ValueError:\n        pass", hidden=True)],
             ["Свойство без setter нельзя присвоить — AttributeError.", "list(self._history) — копия."]),
        task("l4_09_t5", "medium", "write", "Температура",
             "Класс `Temperature(celsius)` со свойством `celsius` (setter: не ниже -273.15, иначе ValueError) и свойством только для чтения `fahrenheit` = celsius * 9 / 5 + 32.",
             'class Temperature:\n    def __init__(self, celsius):\n        self.celsius = celsius\n    @property\n    def celsius(self):\n        return self._c\n    @celsius.setter\n    def celsius(self, v):\n        if v < -273.15:\n            raise ValueError("Ниже абсолютного нуля")\n        self._c = v\n    @property\n    def fahrenheit(self):\n        return self._c * 9 / 5 + 32',
             [asrt("t = Temperature(100)\nassert t.fahrenheit == 212"), asrt("t = Temperature(0)\nt.celsius = -40\nassert t.fahrenheit == -40"), asrt("try:\n    Temperature(-300)\n    assert False\nexcept ValueError:\n    pass")],
             ["Два свойства: celsius (с setter) и fahrenheit (без)."]),
    ],
    quiz=[
        q("Что означает одно подчёркивание в _name?", ["Атрибут удалён", "Внутренний атрибут по соглашению", "Ошибка синтаксиса"], 1, "Это сигнал «не трогать снаружи», но не запрет."),
        q("Что делает @property?", ["Создаёт класс", "Позволяет обращаться к методу как к атрибуту", "Удаляет атрибут"], 1, "Getter вызывается при чтении obj.x."),
        q("Что произойдёт при присваивании свойству без setter?", ["Значение сохранится", "AttributeError", "Ничего"], 1, "Свойство без setter — только для чтения."),
        q("Как Python хранит атрибут __x класса A?", ["__x", "_A__x", "A.x"], 1, "Name mangling добавляет имя класса."),
    ],
    sources=[docs("Private Variables", "tutorial/classes.html#private-variables"), docs("Built-in Functions: property", "library/functions.html#property")],
))

L.append(lesson(
    "l4_10", "Полиморфизм", 20,
    summary="Один интерфейс — разное поведение. Duck typing.",
    theory="""
    ## Что такое полиморфизм
    **Полиморфизм** («много форм») — возможность работать с разными объектами **одинаково**, через общий интерфейс, при этом каждый объект ведёт себя по-своему.
    ```
    for shape in [Circle(1), Square(2)]:
        print(shape.area())    # у каждой фигуры своя формула
    ```
    Код цикла не знает, какая именно фигура перед ним, — он просто вызывает `area()`.

    ## Вы уже встречали полиморфизм
    - `len("abc")`, `len([1, 2])`, `len({"a": 1})` — одна функция для разных типов.
    - `+` складывает числа и склеивает строки.

    ## Duck typing — «утиная типизация»
    «Если что-то ходит как утка и крякает как утка — это утка». В Python неважно, от какого класса объект: важно, есть ли у него нужный метод.
    ```
    class File:   def read(self): ...
    class Socket: def read(self): ...
    ```
    Функция, вызывающая `obj.read()`, работает с обоими — общий родитель не обязателен.

    ## Абстрактные классы
    Модуль `abc` позволяет объявить «обязательный» метод: класс-наследник без него нельзя создать.
    ```
    from abc import ABC, abstractmethod
    class Shape(ABC):
        @abstractmethod
        def area(self): ...
    ```

    ## Зачем это нужно
    Новые типы можно добавлять, не меняя существующий код: добавили `Triangle` с методом `area()` — цикл по фигурам работает и с ним.

    ## Частые ошибки новичков
    ! Писать длинные цепочки `if type(x) == Circle: ... elif type(x) == Square:` вместо общего метода.
    """,
    examples=[
        ex("Общий интерфейс",
           """
           class Email:
               def send(self, text):
                   return f"Email: {text}"

           class Sms:
               def send(self, text):
                   return f"SMS: {text[:10]}"

           for channel in [Email(), Sms()]:
               print(channel.send("Пора заниматься Python!"))
           """,
           ["Класс отправки email.", "Метод send…", "…возвращает строку.", "Класс SMS.", "Такой же метод send…", "…но обрезает текст.", "Перебираем разные объекты…", "…и вызываем одинаковый метод."],
           """
           Email: Пора заниматься Python!
           SMS: Пора заним
           """,
           "У классов нет общего родителя, но у обоих есть send — этого достаточно (duck typing)."),
        ex("Абстрактный класс",
           """
           from abc import ABC, abstractmethod

           class Shape(ABC):
               @abstractmethod
               def area(self):
                   pass

           class Sq(Shape):
               def __init__(self, a):
                   self.a = a
               def area(self):
                   return self.a ** 2

           print(Sq(3).area())
           try:
               Shape()
           except TypeError:
               print("Shape создать нельзя")
           """,
           ["Импортируем инструменты abc.", "Абстрактный класс.", "Помечаем обязательный метод.", "Объявление метода.", "Без реализации.", "Наследник.", "Конструктор.", "Сторона.", "Реализуем area.", "Площадь.", "Работает.", "Пробуем создать абстрактный класс…", "…напрямую.", "Получаем TypeError…", "…сообщаем."],
           """
           9
           Shape создать нельзя
           """,
           "Абстрактный класс задаёт интерфейс; объект можно создать только у наследника, реализовавшего все абстрактные методы."),
    ],
    note=note(
        "Полиморфизм",
        "Полиморфизм — использование объектов разных классов через общий интерфейс.",
        ["Один метод — разные реализации.",
         "Duck typing: важен метод, а не класс.",
         "len, + — встроенный полиморфизм.",
         "ABC + @abstractmethod — обязательные методы."],
        """
        for obj in объекты:
            obj.общий_метод()
        """,
        """
        class A:
            def name(self):
                return "A"
        class B:
            def name(self):
                return "B"
        print([o.name() for o in (A(), B())])
        """,
        "['A', 'B']",
        ["Вместо цепочки if type(x) == ... — общий метод.", "Новый класс не требует менять старый код."]),
    tasks=[
        task("l4_10_t1", "easy", "write", "Голоса животных",
             "Создайте классы `Duck` и `Robot`, у каждого метод `sound()`: `Кря` и `Бип`. Напишите функцию `all_sounds(items)`, возвращающую список звуков всех объектов.",
             'class Duck:\n    def sound(self):\n        return "Кря"\n\nclass Robot:\n    def sound(self):\n        return "Бип"\n\ndef all_sounds(items):\n    return [x.sound() for x in items]',
             [asrt("assert all_sounds([Duck(), Robot(), Duck()]) == ['Кря', 'Бип', 'Кря']"), asrt("assert all_sounds([]) == []")],
             ["Функция вызывает sound() у каждого объекта, не проверяя тип."]),
        predict("l4_10_t2", "easy", "Встроенный полиморфизм", "print(len('abc'), len([1, 2]), len({'a': 1}))\nprint(2 + 3, 'a' + 'b', [1] + [2])", "3 2 1\n5 ab [1, 2]",
                ["len и + работают с разными типами по-разному."], "Одна операция — разное поведение для разных типов."),
        task("l4_10_t3", "medium", "write", "Сумма площадей",
             "Создайте классы `Rect(w, h)` и `Circle(r)` с методом `area()` (для круга используйте 3.14). Напишите функцию `total_area(shapes)`, возвращающую сумму площадей, округлённую до 2 знаков.",
             "class Rect:\n    def __init__(self, w, h):\n        self.w, self.h = w, h\n    def area(self):\n        return self.w * self.h\n\nclass Circle:\n    def __init__(self, r):\n        self.r = r\n    def area(self):\n        return 3.14 * self.r ** 2\n\ndef total_area(shapes):\n    return round(sum(s.area() for s in shapes), 2)",
             [asrt("assert total_area([Rect(2, 3), Circle(1)]) == 9.14"), asrt("assert total_area([]) == 0"), asrt("assert total_area([Circle(2), Circle(2)]) == 25.12", hidden=True)],
             ["sum(s.area() for s in shapes)"]),
        task("l4_10_t4", "medium", "fix", "Цепочка проверок типов",
             "Функция `describe` использует проверки типа и не работает для класса `Bird`. Перепишите: каждый класс должен иметь метод `describe()`, а функция `describe(x)` — просто вызывать его.",
             'class Fish:\n    def describe(self):\n        return "плавает"\n\nclass Bird:\n    def describe(self):\n        return "летает"\n\ndef describe(x):\n    return x.describe()',
             [asrt("assert describe(Fish()) == 'плавает' and describe(Bird()) == 'летает'")], ["Добавьте метод describe в каждый класс."],
             starter='class Fish:\n    pass\n\nclass Bird:\n    pass\n\ndef describe(x):\n    if type(x) == Fish:\n        return "плавает"\n    return "неизвестно"'),
        task("l4_10_t5", "hard", "practical", "Система уведомлений",
             """
             Создайте абстрактный класс `Notifier(ABC)` с абстрактным методом `send(self, user, text)` и обычным методом `notify_all(self, users, text)`, возвращающим список результатов send для каждого пользователя.
             Наследники: `EmailNotifier` (send → `email:USER:TEXT`) и `PushNotifier` (send → `push:USER:TEXT` с текстом в верхнем регистре). Создать `Notifier()` напрямую должно быть нельзя.
             """,
             'from abc import ABC, abstractmethod\n\nclass Notifier(ABC):\n    @abstractmethod\n    def send(self, user, text):\n        pass\n    def notify_all(self, users, text):\n        return [self.send(u, text) for u in users]\n\nclass EmailNotifier(Notifier):\n    def send(self, user, text):\n        return f"email:{user}:{text}"\n\nclass PushNotifier(Notifier):\n    def send(self, user, text):\n        return f"push:{user}:{text.upper()}"',
             [asrt("assert EmailNotifier().notify_all(['аня', 'ян'], 'привет') == ['email:аня:привет', 'email:ян:привет']"),
              asrt("assert PushNotifier().send('ли', 'go') == 'push:ли:GO'"),
              asrt("try:\n    Notifier()\n    assert False, 'Notifier должен быть абстрактным'\nexcept TypeError:\n    pass")],
             ["from abc import ABC, abstractmethod", "notify_all реализуется один раз в базовом классе."]),
    ],
    quiz=[
        q("Что такое duck typing?", ["Проверка типа через type()", "Важно наличие нужного метода, а не класс объекта", "Наследование от класса Duck"], 1, "«Если крякает как утка…»"),
        q("Что произойдёт при создании объекта абстрактного класса?", ["Объект создастся", "TypeError", "SyntaxError"], 1, "Абстрактный класс нельзя инстанцировать."),
        q("Какой пример — встроенный полиморфизм?", ["len() работает со строками, списками и словарями", "print выводит текст", "int преобразует строку"], 0, "Одна функция — разные типы."),
        q("Чем полиморфизм лучше цепочки if type(x) == ...?", ["Он быстрее компилируется", "Новые классы не требуют менять существующий код", "Ничем"], 1, "Добавили класс с нужным методом — всё работает."),
    ],
    sources=[docs("abc — Abstract Base Classes", "library/abc.html")],
))

L.append(lesson(
    "l4_11", "Итераторы", 20,
    summary="Как работает for: iter(), next(), StopIteration, свои итераторы.",
    theory="""
    ## Что такое итератор
    **Итерируемый объект** (iterable) — то, что можно перебрать в for: список, строка, словарь, файл, range.
    **Итератор** — объект, который выдаёт элементы **по одному** и помнит, где остановился.

    ## Как на самом деле работает for
    ```
    it = iter([1, 2, 3])   # получить итератор
    print(next(it))        # 1
    print(next(it))        # 2
    print(next(it))        # 3
    next(it)               # StopIteration — элементы кончились
    ```
    Цикл for делает то же самое: вызывает `iter()`, затем `next()` до StopIteration.

    ## Свой итератор
    Класс-итератор реализует два метода:
    - `__iter__(self)` — возвращает сам итератор (`return self`);
    - `__next__(self)` — возвращает следующий элемент или вызывает `StopIteration`.

    ## Ленивость
    Итераторы не хранят все элементы в памяти — вычисляют следующий по запросу. `range(10**9)` не создаёт миллиард чисел. Так же работают `map`, `filter`, `zip`, `enumerate`.

    ## Одноразовость
    Итератор можно пройти **только один раз**. Повторный for по тому же итератору ничего не выведет.

    ## Частые ошибки новичков
    ! Дважды перебирать результат `map()`/`zip()` и удивляться пустоте второго прохода.
    ! Забыть `raise StopIteration` в `__next__` — бесконечный цикл.
    """,
    examples=[
        ex("iter и next",
           """
           it = iter("абв")
           print(next(it), next(it))
           for ch in it:
               print("в цикле:", ch)
           print(list(it))
           """,
           ["Итератор по строке.", "Берём два символа.", "Цикл продолжает с места остановки…", "…выводит оставшийся символ.", "Итератор исчерпан — пустой список."],
           """
           а б
           в цикле: в
           []
           """,
           "Итератор помнит позицию: for получил только «в», а после этого элементов не осталось."),
        ex("Собственный итератор",
           """
           class Countdown:
               def __init__(self, start):
                   self.current = start
               def __iter__(self):
                   return self
               def __next__(self):
                   if self.current <= 0:
                       raise StopIteration
                   self.current -= 1
                   return self.current + 1

           print(list(Countdown(3)))
           """,
           ["Класс обратного отсчёта.", "Конструктор.", "Текущее значение.", "__iter__…", "…возвращает сам объект.", "__next__…", "…если дошли до нуля…", "…сигнал окончания.", "Уменьшаем.", "Возвращаем текущее число.", "list() перебирает итератор до конца."],
           "[3, 2, 1]",
           "list() вызывает next() до StopIteration, собирая элементы."),
    ],
    note=note(
        "Итераторы",
        "Итератор — объект, выдающий элементы по одному через next() и сообщающий об окончании через StopIteration.",
        ["iter(obj) — получить итератор.",
         "next(it) — следующий элемент.",
         "StopIteration — элементы закончились.",
         "Свой итератор: __iter__ (return self) и __next__.",
         "Итератор одноразовый и ленивый."],
        """
        class It:
            def __iter__(self):
                return self
            def __next__(self):
                ...  # raise StopIteration
        """,
        """
        it = iter([10, 20])
        print(next(it))
        print(next(it, "конец"))
        print(next(it, "конец"))
        """,
        """
        10
        20
        конец
        """,
        ["next(it, значение) — без исключения в конце.", "map/zip/filter — тоже одноразовые итераторы."]),
    tasks=[
        predict("l4_11_t1", "easy", "Одноразовый итератор", "m = map(str.upper, ['a', 'b'])\nprint(list(m))\nprint(list(m))", "['A', 'B']\n[]",
                ["map возвращает итератор."], "Первый list() исчерпал итератор, второй получил пустоту."),
        task("l4_11_t2", "medium", "write", "Первые N элементов",
             "Напишите функцию `take(iterable, n)`, возвращающую список первых n элементов любого итерируемого объекта, используя iter() и next(). Если элементов меньше — вернуть сколько есть.",
             "def take(iterable, n):\n    it = iter(iterable)\n    res = []\n    for _ in range(n):\n        try:\n            res.append(next(it))\n        except StopIteration:\n            break\n    return res",
             [asrt("assert take([1, 2, 3, 4], 2) == [1, 2]"), asrt("assert take('ab', 5) == ['a', 'b']"), asrt("assert take(range(10**9), 3) == [0, 1, 2]"), asrt("assert take([], 3) == []", hidden=True)],
             ["it = iter(iterable)", "Обработайте StopIteration."]),
        task("l4_11_t3", "medium", "write", "Итератор чётных чисел",
             "Создайте класс-итератор `Evens(limit)`, выдающий чётные числа от 0 до limit включительно.",
             "class Evens:\n    def __init__(self, limit):\n        self.limit = limit\n        self.n = 0\n    def __iter__(self):\n        return self\n    def __next__(self):\n        if self.n > self.limit:\n            raise StopIteration\n        value = self.n\n        self.n += 2\n        return value",
             [asrt("assert list(Evens(6)) == [0, 2, 4, 6]"), asrt("assert list(Evens(5)) == [0, 2, 4]"), asrt("assert list(Evens(0)) == [0]", hidden=True)],
             ["Храните текущее число в атрибуте.", "raise StopIteration, когда превысили limit."]),
        task("l4_11_t4", "medium", "fix", "Бесконечный итератор",
             "Итератор `Letters(word)` должен выдать буквы слова и остановиться, но зависает. Исправьте.",
             "class Letters:\n    def __init__(self, word):\n        self.word = word\n        self.i = 0\n    def __iter__(self):\n        return self\n    def __next__(self):\n        if self.i >= len(self.word):\n            raise StopIteration\n        ch = self.word[self.i]\n        self.i += 1\n        return ch",
             [asrt("assert list(Letters('кот')) == ['к', 'о', 'т']")], ["Где сигнал окончания?", "Индекс тоже должен увеличиваться."],
             starter="class Letters:\n    def __init__(self, word):\n        self.word = word\n        self.i = 0\n    def __iter__(self):\n        return self\n    def __next__(self):\n        return self.word[self.i % len(self.word)]"),
        task("l4_11_t5", "hard", "practical", "Постраничный вывод",
             """
             Создайте класс `Pages(items, size)` — итерируемый объект, выдающий «страницы» — списки по size элементов (последняя может быть короче).
             Важно: объект можно перебирать **несколько раз** — для этого `__iter__` должен каждый раз возвращать новый итератор (например, генератор или iter() по списку страниц).
             """,
             "class Pages:\n    def __init__(self, items, size):\n        self.items = list(items)\n        self.size = size\n    def __iter__(self):\n        return iter([self.items[i:i + self.size] for i in range(0, len(self.items), self.size)])",
             [asrt("p = Pages(range(7), 3)\nassert list(p) == [[0, 1, 2], [3, 4, 5], [6]]\nassert list(p) == [[0, 1, 2], [3, 4, 5], [6]], 'Повторный перебор должен работать'"),
              asrt("assert list(Pages([], 2)) == []"), asrt("assert len(list(Pages('abcd', 2))) == 2", hidden=True)],
             ["__iter__ может вернуть iter(список_страниц).", "Срез items[i:i + size] для каждой страницы."]),
    ],
    quiz=[
        q("Что делает next(it)?", ["Возвращает следующий элемент итератора", "Пропускает элемент", "Создаёт итератор"], 0, "next выдаёт следующий элемент."),
        q("Что сигнализирует об окончании итератора?", ["None", "StopIteration", "break"], 1, "__next__ вызывает StopIteration."),
        q("Какие методы нужны классу-итератору?", ["__init__ и __str__", "__iter__ и __next__", "__len__ и __getitem__"], 1, "Протокол итератора: __iter__ и __next__."),
        qt("Что выведет код?", "2", "Первый next вернул 1, второй — 2.", code="it = iter([1, 2, 3])\nnext(it)\nprint(next(it))"),
    ],
    sources=[docs("Iterators", "tutorial/classes.html#iterators")],
))

L.append(lesson(
    "l4_12", "Генераторы", 20,
    summary="yield, генераторные выражения, ленивые вычисления.",
    theory="""
    ## Что такое генератор
    **Генератор** — простой способ создать итератор с помощью функции и слова `yield`:
    ```
    def countdown(n):
        while n > 0:
            yield n
            n -= 1

    for x in countdown(3):
        print(x)     # 3 2 1
    ```

    ## Как работает yield
    - Вызов функции-генератора **не выполняет** её код — возвращается объект-генератор.
    - Каждый `next()` выполняет код до следующего `yield`, отдаёт значение и **замораживает** функцию.
    - Следующий `next()` продолжает с места остановки.
    - Когда функция заканчивается — автоматически StopIteration.

    ## Генераторные выражения
    Как списковые включения, но в круглых скобках — элементы не хранятся в памяти:
    ```
    total = sum(x * x for x in range(1_000_000))
    ```

    ## Зачем нужны
    - **Экономия памяти**: обработка огромных файлов построчно, бесконечные последовательности.
    - **Конвейеры**: чтение → фильтрация → преобразование, каждый шаг — генератор.
    - Простой код: не нужен класс с `__iter__`/`__next__`.

    ## yield from
    `yield from другой_генератор` — отдать все элементы другого итерируемого объекта.

    ## Частые ошибки новичков
    ! Ожидать, что вызов `gen()` что-то напечатает — он только создаёт генератор.
    ! Перебирать генератор второй раз — он, как любой итератор, одноразовый.
    ! Писать `return значение` вместо `yield` — функция станет обычной.
    """,
    examples=[
        ex("Пошаговое выполнение",
           """
           def steps():
               print("шаг 1")
               yield "A"
               print("шаг 2")
               yield "B"

           g = steps()
           print(next(g))
           print(next(g))
           """,
           ["Функция-генератор.", "Выполнится при первом next.", "Отдаём A и замираем.", "Выполнится при втором next.", "Отдаём B.", "Создаём генератор — код ещё не выполнялся.", "Первый next: до первого yield.", "Второй next: продолжаем с места остановки."],
           """
           шаг 1
           A
           шаг 2
           B
           """,
           "Генератор выполняется частями: от yield до yield."),
        ex("Бесконечный генератор и конвейер",
           """
           def naturals():
               n = 1
               while True:
                   yield n
                   n += 1

           squares = (x * x for x in naturals())
           evens = (x for x in squares if x % 2 == 0)
           print([next(evens) for _ in range(4)])
           """,
           ["Бесконечная последовательность.", "Начинаем с 1.", "Бесконечный цикл…", "…отдаём число…", "…переходим к следующему.", "Генераторное выражение: квадраты.", "Фильтр: только чётные квадраты.", "Берём первые 4."],
           "[4, 16, 36, 64]",
           "Бесконечный цикл не зависает: каждое значение вычисляется только по запросу next()."),
    ],
    note=note(
        "Генераторы",
        "Генератор — функция с yield, которая выдаёт значения по одному и сохраняет своё состояние между вызовами.",
        ["yield значение — отдать и приостановиться.",
         "Вызов функции создаёт генератор, код не выполняется.",
         "(x for x in ...) — генераторное выражение.",
         "Экономят память, могут быть бесконечными.",
         "yield from — делегирование."],
        """
        def gen():
            yield 1
            yield 2
        """,
        """
        def evens(n):
            for i in range(0, n, 2):
                yield i
        print(list(evens(7)))
        print(sum(x for x in range(5)))
        """,
        """
        [0, 2, 4, 6]
        10
        """,
        ["Генератор одноразовый.", "return вместо yield — обычная функция."]),
    tasks=[
        task("l4_12_t1", "easy", "write", "Генератор квадратов",
             "Напишите генератор `squares(n)`, выдающий квадраты чисел от 1 до n.",
             "def squares(n):\n    for i in range(1, n + 1):\n        yield i * i",
             [asrt("assert list(squares(4)) == [1, 4, 9, 16]"), asrt("assert list(squares(0)) == []"), asrt("import types\nassert isinstance(squares(3), types.GeneratorType), 'Используйте yield'")],
             ["yield i * i внутри цикла."]),
        predict("l4_12_t2", "medium", "Когда выполняется код", "def g():\n    print('старт')\n    yield 1\n    print('конец')\n\nx = g()\nprint('создан')\nprint(next(x))",
                "создан\nстарт\n1", ["Вызов g() не выполняет код функции."], "Код начинает выполняться только при первом next()."),
        task("l4_12_t3", "medium", "write", "Фибоначчи-генератор",
             "Напишите бесконечный генератор `fib()`, выдающий числа Фибоначчи: 0, 1, 1, 2, 3, 5, …",
             "def fib():\n    a, b = 0, 1\n    while True:\n        yield a\n        a, b = b, a + b",
             [asrt("g = fib()\nassert [next(g) for _ in range(8)] == [0, 1, 1, 2, 3, 5, 8, 13]"), asrt("import itertools\nassert list(itertools.islice(fib(), 30, 31)) == [832040]", hidden=True)],
             ["a, b = 0, 1 и бесконечный цикл.", "a, b = b, a + b"]),
        task("l4_12_t4", "medium", "fix", "return вместо yield",
             "Функция `chunks(lst, n)` должна генерировать куски списка по n элементов, но возвращает только первый кусок. Исправьте.",
             "def chunks(lst, n):\n    for i in range(0, len(lst), n):\n        yield lst[i:i + n]",
             [asrt("assert list(chunks([1, 2, 3, 4, 5], 2)) == [[1, 2], [3, 4], [5]]")], ["return завершает функцию сразу."],
             starter="def chunks(lst, n):\n    for i in range(0, len(lst), n):\n        return lst[i:i + n]"),
        task("l4_12_t5", "hard", "practical", "Конвейер обработки логов",
             """
             Напишите три генератора:
             - `read_lines(text)` — выдаёт строки текста без пустых (и без пробелов по краям);
             - `only_errors(lines)` — пропускает только строки, начинающиеся с `ERROR`;
             - `messages(lines)` — выдаёт текст после `ERROR: `.
             Функция `errors(text)` соединяет их и возвращает список сообщений.
             """,
             'def read_lines(text):\n    for line in text.split("\\n"):\n        line = line.strip()\n        if line:\n            yield line\n\ndef only_errors(lines):\n    for line in lines:\n        if line.startswith("ERROR"):\n            yield line\n\ndef messages(lines):\n    for line in lines:\n        yield line.split(": ", 1)[1]\n\ndef errors(text):\n    return list(messages(only_errors(read_lines(text))))',
             [asrt("log = 'INFO: start\\nERROR: нет файла\\n\\n  ERROR: тайм-аут  \\nINFO: end'\nassert errors(log) == ['нет файла', 'тайм-аут'], errors(log)"),
              asrt("import types\nassert isinstance(read_lines('a'), types.GeneratorType)"), asrt("assert errors('') == []", hidden=True)],
             ["Каждый генератор принимает итерируемый объект и yield-ит результат.", "split(\": \", 1)[1] — текст после первого двоеточия."]),
    ],
    quiz=[
        q("Что возвращает вызов функции с yield?", ["Первое значение", "Объект-генератор", "Список значений"], 1, "Код не выполняется, создаётся генератор."),
        q("Чем (x for x in data) отличается от [x for x in data]?", ["Ничем", "Не хранит все элементы в памяти", "Работает только с числами"], 1, "Генераторное выражение ленивое."),
        q("Что происходит после yield?", ["Функция завершается", "Функция приостанавливается до следующего next()", "Генератор перезапускается"], 1, "Состояние сохраняется."),
        qt("Что выведет код?", "[1, 2, 3]", "yield from отдаёт все элементы списка.", code="def g():\n    yield from [1, 2, 3]\nprint(list(g()))"),
    ],
    sources=[docs("Generators", "tutorial/classes.html#generators"), docs("Generator Expressions", "tutorial/classes.html#generator-expressions")],
))

L.append(lesson(
    "l4_13", "Декораторы", 25,
    summary="Функции, которые оборачивают другие функции.",
    theory="""
    ## Функции — тоже объекты
    В Python функцию можно сохранить в переменную, передать в другую функцию и вернуть из функции:
    ```
    def shout(text):
        return text.upper()
    f = shout
    print(f("привет"))
    ```

    ## Что такое декоратор
    **Декоратор** — функция, которая принимает функцию и возвращает новую функцию с **дополнительным поведением**, не меняя код исходной.
    ```
    def log(func):
        def wrapper(*args, **kwargs):
            print("Вызов", func.__name__)
            return func(*args, **kwargs)
        return wrapper

    @log
    def add(a, b):
        return a + b
    ```
    `@log` над функцией — то же самое, что `add = log(add)`.

    ## Где применяется
    - Логирование вызовов, замер времени.
    - Проверка прав доступа (в веб-фреймворках: `@login_required`).
    - Кэширование: встроенный `@functools.lru_cache`.
    - Регистрация маршрутов: `@app.get("/users")` в FastAPI/Flask.
    - Повтор при ошибке.

    ## functools.wraps
    Без него у обёрнутой функции имя становится `wrapper`. `@functools.wraps(func)` над wrapper сохраняет имя и документацию.

    ## Декоратор с параметрами
    Нужен ещё один уровень вложенности: `@repeat(3)` → функция, возвращающая декоратор.

    ## Частые ошибки новичков
    ! Забыть `return func(...)` в wrapper — декорированная функция вернёт None.
    ! Забыть `return wrapper` — вместо функции получится None.
    ! Вызывать функцию при передаче: `log(add())` вместо `log(add)`.
    """,
    examples=[
        ex("Простой декоратор",
           """
           import functools

           def bold(func):
               @functools.wraps(func)
               def wrapper(*args, **kwargs):
                   return "**" + func(*args, **kwargs) + "**"
               return wrapper

           @bold
           def greet(name):
               return f"Привет, {name}"

           print(greet("Аня"), greet.__name__)
           """,
           ["Модуль functools.", "Декоратор принимает функцию.", "Сохраняем имя и docstring.", "Обёртка принимает любые аргументы…", "…вызывает исходную функцию и дополняет результат.", "Возвращаем обёртку.", "Применяем декоратор.", "Исходная функция.", "Возвращает приветствие.", "Вызываем обёрнутую функцию."],
           "**Привет, Аня** greet",
           "greet теперь — это wrapper, который вызывает исходную greet и добавляет звёздочки. wraps сохранил имя."),
        ex("Кэширование lru_cache",
           """
           from functools import lru_cache

           @lru_cache(maxsize=None)
           def fib(n):
               return n if n < 2 else fib(n - 1) + fib(n - 2)

           print(fib(80))
           """,
           ["Импортируем декоратор кэша.", "Запоминаем результаты вызовов.", "Рекурсивный Фибоначчи.", "Без кэша fib(80) считался бы годами.", "С кэшем — мгновенно."],
           "23416728348467685",
           "lru_cache запоминает уже вычисленные значения, и каждое fib(k) считается только один раз."),
    ],
    note=note(
        "Декораторы",
        "Декоратор — функция, которая принимает функцию и возвращает обёртку с дополнительным поведением.",
        ["@decorator над def — то же, что f = decorator(f).",
         "wrapper(*args, **kwargs) принимает любые аргументы.",
         "return func(*args, **kwargs) — не забыть!",
         "return wrapper — не забыть!",
         "@functools.wraps(func) — сохраняет имя."],
        """
        def deco(func):
            def wrapper(*args, **kwargs):
                # до
                result = func(*args, **kwargs)
                # после
                return result
            return wrapper
        """,
        """
        def twice(func):
            def wrapper(x):
                return func(func(x))
            return wrapper

        @twice
        def inc(x):
            return x + 1

        print(inc(5))
        """,
        "7",
        ["Без return в wrapper результат — None.", "@lru_cache — встроенный кэш."]),
    tasks=[
        task("l4_13_t1", "easy", "write", "Декоратор-удвоитель",
             "Напишите декоратор `double_result`, который удваивает результат функции.",
             "def double_result(func):\n    def wrapper(*args, **kwargs):\n        return func(*args, **kwargs) * 2\n    return wrapper",
             [asrt("@double_result\ndef five():\n    return 5\nassert five() == 10"), asrt("@double_result\ndef add(a, b):\n    return a + b\nassert add(2, 3) == 10")],
             ["wrapper вызывает func и умножает результат на 2.", "Не забудьте return wrapper."]),
        task("l4_13_t2", "medium", "fix", "Потерянный результат",
             "Декоратор `log` должен выводить `вызов NAME` и возвращать результат функции, но декорированная функция возвращает None. Исправьте.",
             'def log(func):\n    def wrapper(*args, **kwargs):\n        print("вызов", func.__name__)\n        return func(*args, **kwargs)\n    return wrapper\n\n@log\ndef square(x):\n    return x * x\n\nprint(square(4))',
             [io("", "вызов square\n16")], ["wrapper должен вернуть результат func."],
             starter='def log(func):\n    def wrapper(*args, **kwargs):\n        print("вызов", func.__name__)\n        func(*args, **kwargs)\n    return wrapper\n\n@log\ndef square(x):\n    return x * x\n\nprint(square(4))'),
        task("l4_13_t3", "medium", "write", "Счётчик вызовов",
             "Напишите декоратор `count_calls`, который считает вызовы функции и хранит количество в атрибуте `wrapper.calls`.",
             "def count_calls(func):\n    def wrapper(*args, **kwargs):\n        wrapper.calls += 1\n        return func(*args, **kwargs)\n    wrapper.calls = 0\n    return wrapper",
             [asrt("@count_calls\ndef hi():\n    return 'hi'\nhi(); hi(); hi()\nassert hi.calls == 3"), asrt("@count_calls\ndef f(x):\n    return x\nassert f(7) == 7 and f.calls == 1")],
             ["У функции можно создать атрибут: wrapper.calls = 0.", "Увеличивайте его внутри wrapper."]),
        predict("l4_13_t4", "medium", "Порядок декораторов", "def a(f):\n    return lambda: 'a(' + f() + ')'\n\ndef b(f):\n    return lambda: 'b(' + f() + ')'\n\n@a\n@b\ndef x():\n    return 'x'\n\nprint(x())",
                "a(b(x))", ["Декораторы применяются снизу вверх: x = a(b(x))."], "Сначала b оборачивает x, затем a оборачивает результат."),
        task("l4_13_t5", "hard", "practical", "Повтор при ошибке",
             """
             Напишите декоратор с параметром `retry(times)`: если функция выбрасывает исключение, вызывать её снова, всего не больше times раз. Если все попытки неудачны — пробросить последнее исключение.
             """,
             "import functools\n\ndef retry(times):\n    def decorator(func):\n        @functools.wraps(func)\n        def wrapper(*args, **kwargs):\n            last = None\n            for _ in range(times):\n                try:\n                    return func(*args, **kwargs)\n                except Exception as e:\n                    last = e\n            raise last\n        return wrapper\n    return decorator",
             [asrt("state = {'n': 0}\n@retry(3)\ndef flaky():\n    state['n'] += 1\n    if state['n'] < 3:\n        raise ConnectionError('нет сети')\n    return 'ok'\nassert flaky() == 'ok' and state['n'] == 3"),
              asrt("calls = []\n@retry(2)\ndef always_bad():\n    calls.append(1)\n    raise ValueError('плохо')\ntry:\n    always_bad()\n    assert False\nexcept ValueError:\n    assert len(calls) == 2"),
              asrt("@retry(5)\ndef named():\n    return 1\nassert named.__name__ == 'named'", hidden=True)],
             ["Три уровня: retry(times) → decorator(func) → wrapper(*args).", "Сохраните последнее исключение и raise после цикла."]),
    ],
    quiz=[
        q("Что эквивалентно записи @deco над def f?", ["f = deco", "f = deco(f)", "deco = f(deco)"], 1, "Декоратор применяется к функции и заменяет её результатом."),
        q("Зачем functools.wraps?", ["Ускоряет функцию", "Сохраняет имя и документацию исходной функции", "Кэширует результат"], 1, "Без него __name__ станет wrapper."),
        q("Что вернёт декорированная функция, если wrapper не делает return?", ["Результат функции", "None", "Ошибку"], 1, "Функция без return возвращает None."),
        q("Какой встроенный декоратор кэширует результаты?", ["@cache_it", "@functools.lru_cache", "@property"], 1, "lru_cache из functools."),
    ],
    sources=[docs("functools — lru_cache, wraps", "library/functools.html"), docs("Glossary: decorator", "glossary.html#term-decorator")],
))

L.append(lesson(
    "l4_14", "Контекстные менеджеры", 20,
    summary="Оператор with, __enter__/__exit__, contextlib.",
    theory="""
    ## Что такое контекстный менеджер
    **Контекстный менеджер** — объект, который гарантирует выполнение действий **перед** блоком кода и **после** него — даже если внутри произошла ошибка. Используется с оператором `with`.

    Вы уже знаете пример: `with open(...) as f:` — файл закроется автоматически.

    ## Где применяется
    - Файлы — закрытие.
    - Базы данных — фиксация или откат транзакции.
    - Блокировки в многопоточности.
    - Временная смена настроек, замер времени.

    ## Как устроен
    Класс реализует два метода:
    - `__enter__(self)` — выполняется при входе в with; его результат попадает в переменную после `as`.
    - `__exit__(self, exc_type, exc, tb)` — выполняется при выходе. Получает сведения об исключении (или None). Если вернёт True — исключение будет «погашено».

    ```
    class Timer:
        def __enter__(self):
            print("старт")
            return self
        def __exit__(self, exc_type, exc, tb):
            print("стоп")
    ```

    ## contextlib.contextmanager
    Проще написать менеджер генератором:
    ```
    from contextlib import contextmanager

    @contextmanager
    def tag(name):
        print(f"<{name}>")
        yield
        print(f"</{name}>")
    ```
    Код до `yield` — вход, после — выход. Для гарантии выхода при ошибке оборачивают yield в try/finally.

    ## Частые ошибки новичков
    ! Возвращать True из `__exit__` без причины — все ошибки внутри with будут скрыты.
    ! В contextmanager забыть try/finally — при исключении код «после yield» не выполнится.
    """,
    examples=[
        ex("Свой менеджер",
           """
           class Section:
               def __init__(self, title):
                   self.title = title
               def __enter__(self):
                   print(f"== {self.title} ==")
                   return self
               def __exit__(self, exc_type, exc, tb):
                   print("== конец ==")
                   return False

           with Section("Отчёт"):
               print("строка 1")
           """,
           ["Класс-менеджер.", "Конструктор.", "Заголовок.", "Вход в with…", "…печатаем заголовок.", "Возвращаем объект для as.", "Выход из with…", "…печатаем конец.", "Не гасим исключения.", "Используем менеджер.", "Тело блока."],
           """
           == Отчёт ==
           строка 1
           == конец ==
           """,
           "__enter__ выполнился до тела блока, __exit__ — после."),
        ex("contextmanager и ошибка",
           """
           from contextlib import contextmanager

           @contextmanager
           def guard(name):
               print("вход", name)
               try:
                   yield
               finally:
                   print("выход", name)

           try:
               with guard("A"):
                   raise ValueError("сбой")
           except ValueError as e:
               print("поймали:", e)
           """,
           ["Импорт декоратора.", "Превращаем генератор в менеджер.", "Функция-менеджер.", "Код входа.", "try…", "…здесь выполняется тело with.", "finally гарантирует…", "…код выхода.", "Внешний try.", "Входим в менеджер…", "…и бросаем исключение.", "Ловим снаружи…", "…выводим."],
           """
           вход A
           выход A
           поймали: сбой
           """,
           "Даже при исключении внутри with выполнился код выхода, а затем исключение дошло до внешнего except."),
    ],
    note=note(
        "Контекстные менеджеры",
        "Контекстный менеджер управляет действиями при входе в блок with и выходе из него.",
        ["with менеджер as x: — использование.",
         "__enter__ — вход, результат → as.",
         "__exit__(exc_type, exc, tb) — выход, всегда.",
         "Возврат True из __exit__ гасит исключение.",
         "@contextmanager: до yield — вход, после — выход."],
        """
        class M:
            def __enter__(self):
                return self
            def __exit__(self, exc_type, exc, tb):
                return False
        """,
        """
        from contextlib import contextmanager

        @contextmanager
        def box():
            print("[")
            yield
            print("]")

        with box():
            print("содержимое")
        """,
        """
        [
        содержимое
        ]
        """,
        ["try/finally вокруг yield — для надёжности.", "Не возвращайте True без необходимости."]),
    tasks=[
        task("l4_14_t1", "easy", "write", "Скобки",
             "С помощью `@contextmanager` напишите менеджер `brackets()`, печатающий `(` при входе и `)` при выходе.",
             'from contextlib import contextmanager\n\n@contextmanager\ndef brackets():\n    print("(")\n    yield\n    print(")")',
             [asrt("with brackets():\n    print('x')", expected="(\nx\n)")], ["Код до yield — вход, после — выход."]),
        predict("l4_14_t2", "medium", "Порядок вызовов", "class M:\n    def __enter__(self):\n        print('enter')\n        return 5\n    def __exit__(self, *a):\n        print('exit')\n\nwith M() as x:\n    print(x)\nprint('после')",
                "enter\n5\nexit\nпосле", ["Результат __enter__ попадает в x."], "enter → тело (печать 5) → exit → дальше."),
        task("l4_14_t3", "medium", "write", "Подавление ошибки",
             "Напишите класс-менеджер `Ignore(exc_type)`, который подавляет исключения указанного типа внутри with (и только их).",
             "class Ignore:\n    def __init__(self, exc_type):\n        self.exc_type = exc_type\n    def __enter__(self):\n        return self\n    def __exit__(self, exc_type, exc, tb):\n        return exc_type is not None and issubclass(exc_type, self.exc_type)",
             [asrt("with Ignore(ZeroDivisionError):\n    1 / 0\nok = True\nassert ok"),
              asrt("try:\n    with Ignore(KeyError):\n        int('x')\n    assert False, 'ValueError не должен подавляться'\nexcept ValueError:\n    pass")],
             ["__exit__ возвращает True, чтобы погасить исключение.", "issubclass(exc_type, self.exc_type)"]),
        task("l4_14_t4", "medium", "fix", "Выход не выполняется",
             "Менеджер `status` должен печатать `готово` даже при ошибке внутри with, но при исключении не печатает. Исправьте.",
             'from contextlib import contextmanager\n\n@contextmanager\ndef status():\n    print("старт")\n    try:\n        yield\n    finally:\n        print("готово")\n\ntry:\n    with status():\n        raise RuntimeError\nexcept RuntimeError:\n    pass',
             [io("", "старт\nготово")], ["Оберните yield в try/finally."],
             starter='from contextlib import contextmanager\n\n@contextmanager\ndef status():\n    print("старт")\n    yield\n    print("готово")\n\ntry:\n    with status():\n        raise RuntimeError\nexcept RuntimeError:\n    pass'),
        task("l4_14_t5", "hard", "practical", "Транзакция",
             """
             Напишите класс-менеджер `Transaction(data)` для словаря data: при входе он сохраняет копию словаря, при выходе без ошибки оставляет изменения, а при исключении **восстанавливает** исходное содержимое словаря (тот же объект!) и пропускает исключение дальше.
             """,
             "class Transaction:\n    def __init__(self, data):\n        self.data = data\n    def __enter__(self):\n        self.backup = dict(self.data)\n        return self.data\n    def __exit__(self, exc_type, exc, tb):\n        if exc_type is not None:\n            self.data.clear()\n            self.data.update(self.backup)\n        return False",
             [asrt("acc = {'a': 100, 'b': 0}\nwith Transaction(acc) as d:\n    d['a'] -= 30\n    d['b'] += 30\nassert acc == {'a': 70, 'b': 30}"),
              asrt("acc = {'a': 100, 'b': 0}\nref = acc\ntry:\n    with Transaction(acc) as d:\n        d['a'] -= 30\n        raise RuntimeError('сбой')\nexcept RuntimeError:\n    pass\nassert acc == {'a': 100, 'b': 0} and acc is ref")],
             ["Копия: dict(self.data).", "Восстановление того же объекта: clear() + update(backup).", "return False — исключение пойдёт дальше."]),
    ],
    quiz=[
        q("Что гарантирует with?", ["Ускорение кода", "Выполнение кода выхода даже при ошибке", "Отсутствие ошибок"], 1, "__exit__ вызывается всегда."),
        q("Что попадает в переменную после as?", ["Сам класс", "Результат __enter__", "None"], 1, "with M() as x — x = результат __enter__."),
        q("Что будет, если __exit__ вернёт True?", ["Исключение будет подавлено", "Программа завершится", "Ничего"], 0, "True гасит исключение."),
        q("Что в @contextmanager разделяет вход и выход?", ["return", "yield", "pass"], 1, "До yield — вход, после — выход."),
    ],
    sources=[docs("contextlib — Utilities for with-statement contexts", "library/contextlib.html"), docs("The with statement", "reference/compound_stmts.html#the-with-statement")],
))
