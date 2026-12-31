"""Уровень 4: классы и объекты."""
from course_lib import *
from level4_bank import QUIZ as Q, SOURCES as S, TASKS as T

LESSONS = []
L = LESSONS.append

L(lesson(
    "l4_06", "Класс и объект", 20,
    summary="Свой тип данных. Чертёж и вещи, которые по нему сделали.",
    theory=r"""
    ## Чертёж и дома
    По одному чертежу строят много домов. У каждого свой цвет и свой номер, но устроены они одинаково. В программе чертёж называется **класс**, а построенный по нему дом называется **объект**.

    Вы давно работаете с объектами. `"кот"` это объект класса `str`, `[1, 2]` объект класса `list`. Теперь сделаем свой класс.

    ## Самый маленький класс
    ```
    class Dog:
        pass

    rex = Dog()
    bim = Dog()
    ```
    - `class Dog:` описывает чертёж. Имя класса пишут с большой буквы.
    - `pass` значит «пока пусто».
    - `Dog()` со скобками создаёт новый объект. Здесь их два.

    ## Данные объекта
    У объекта могут быть свои переменные. Их называют **атрибутами** и пишут через точку:
    ```
    class Dog:
        pass

    rex = Dog()
    rex.name = "Рекс"
    rex.age = 3
    bim = Dog()
    bim.name = "Бим"
    print(rex.name, bim.name)
    ```
    Читайте точку как «у»: имя у rex, имя у bim. Два объекта хранят разные имена и не мешают друг другу.

    ## Чем это лучше словаря
    Можно было написать `{"name": "Рекс", "age": 3}`. Пока разницы почти нет. Но в следующем уроке мы научим объекты действовать, а словарь так не умеет.

    ## Общее для всех
    Переменная, созданная внутри класса, общая для всех его объектов:
    ```
    class Dog:
        legs = 4

    rex = Dog()
    bim = Dog()
    print(rex.legs, bim.legs)
    ```
    Если написать `rex.legs = 3`, у Рекса появится **своё** значение, а у Бима и у самого класса останется 4.

    ## Частая ошибка
    ! Забыть скобки: `rex = Dog`. Так вы не создали собаку, а дали классу второе имя.

    ## Запомните
    - Класс это чертёж, объект это вещь по чертежу.
    - `Имя()` создаёт объект.
    - `объект.атрибут` читает и меняет данные.
    """,
    examples=[
        ex("Два товара", 'class Product:\n    currency = "руб."\n\ntea = Product()\ntea.title = "Чай"\ntea.price = 50\ncheese = Product()\ncheese.title = "Сыр"\ncheese.price = 300\nfor p in [tea, cheese]:\n    print(p.title, p.price, p.currency)', ["Чертёж товара.", "Валюта общая для всех.", "Первый товар.", "Его название.", "Его цена.", "Второй товар.", "Другое название.", "Другая цена.", "Объекты можно складывать в список.", "Свои данные и общая валюта."], "Чай 50 руб.\nСыр 300 руб.", "Записывать атрибуты по одному долго. Через урок научимся делать это в одну строку."),
        ex("Объект в функции", 'class Player:\n    score = 0\n\ndef add_points(player, n):\n    player.score += n\n\nann = Player()\nyan = Player()\nadd_points(ann, 10)\nadd_points(ann, 5)\nprint(ann.score, yan.score)', ["Чертёж игрока.", "Начальный счёт.", "Функция получает объект.", "И меняет его атрибут.", "Первый игрок.", "Второй.", "Плюс 10.", "Ещё 5.", "У Яна счёт не изменился."], "15 0", "Функция изменила сам объект, а не копию. Так же ведут себя списки."),
    ],
    note=note("Класс и объект", "Класс описывает, как устроен объект. Объект хранит данные.",
              ["class Dog: — описать класс.", "rex = Dog() — создать объект.", "rex.name = \"Рекс\" — записать атрибут.", "Переменная внутри класса общая для всех объектов."],
              "class Dog:\n    legs = 4\n\nrex = Dog()\nrex.name = \"Рекс\"", 'class Cat:\n    legs = 4\n\nc = Cat()\nc.name = "Мурка"\nprint(c.name, c.legs)', "Мурка 4", ["Имя класса пишут с большой буквы."]),
    tasks=[
        fill("l4_06_t7", "easy", "Создать объект", "Создайте объект класса Car и задайте ему цвет `красный`.", 'class Car:\n    pass\n\nmy_car = ___\nmy_car.___ = "красный"\nprint(my_car.color)', 'class Car:\n    pass\n\nmy_car = Car()\nmy_car.color = "красный"\nprint(my_car.color)', [("", "красный")], ["Объект создают скобки после имени класса.", "Имя атрибута видно в последней строке."]),
        predict("l4_06_t8", "easy", "Разные объекты", 'class Box:\n    pass\n\na = Box()\nb = Box()\na.size = 1\nb.size = 2\na.size += 5\nprint(a.size, b.size)', "6 2", ["У каждого объекта свой size."], "Изменили только a, у b осталось 2."),
        write("l4_06_t9", "easy", "Книга", "Создайте пустой класс `Book` и объект `b` с атрибутами `title` (`Муму`) и `pages` (`30`). Выведите `Муму, 30 стр.`", 'class Book:\n    pass\n\nb = Book()\nb.title = "Муму"\nb.pages = 30\nprint(f"{b.title}, {b.pages} стр.")', [("", "Муму, 30 стр."), "assert b.title == 'Муму' and b.pages == 30"], ["Пустой класс: внутри pass.", "Атрибуты пишутся через точку."]),
        T["l4_06_t3"],
        write("l4_06_t10", "medium", "Кто старше", "Напишите функцию `older(a, b)`. Она получает два объекта с атрибутами `name` и `age` и возвращает имя старшего (при равенстве имя первого).", "def older(a, b):\n    return b.name if b.age > a.age else a.name", ["class P:\n    pass\nx = P(); x.name = 'Аня'; x.age = 20\ny = P(); y.name = 'Ян'; y.age = 30\nassert older(x, y) == 'Ян'\nassert older(y, x) == 'Ян'\ny.age = 20\nassert older(x, y) == 'Аня'"], ["Внутри функции доступны a.age и b.age."]),
        practical("l4_06_t11", "Зоопарк", "Создайте класс `Animal` с общим атрибутом `zoo = \"Центральный\"`. Прочитайте N, затем N строк вида `Жираф 5` (имя и возраст). Создайте для каждой строки объект и сложите в список. Выведите для каждого `Жираф (5), зоопарк Центральный`, а в конце средний возраст, округлённый до 1 знака.",
                  'class Animal:\n    zoo = "Центральный"\n\nanimals = []\nfor i in range(int(input())):\n    name, age = input().split()\n    a = Animal()\n    a.name = name\n    a.age = int(age)\n    animals.append(a)\ntotal = 0\nfor a in animals:\n    print(f"{a.name} ({a.age}), зоопарк {a.zoo}")\n    total += a.age\nprint(round(total / len(animals), 1))',
                  [("2\nЖираф 5\nЛев 2", "Жираф (5), зоопарк Центральный\nЛев (2), зоопарк Центральный\n3.5"), ("1\nКит 7", "Кит (7), зоопарк Центральный\n7.0", True)], ["Новый объект создавайте внутри цикла, иначе в списке окажется один и тот же.", "Атрибут zoo доступен у каждого объекта."]),
    ],
    quiz=[Q["l4_06"][0], Q["l4_06"][2], Q["l4_06"][3],
          q("Что значит запись rex.name?", ["Функция name", "Атрибут name у объекта rex", "Файл rex"], 1, "Точка читается как «у».")],
    sources=S["l4_06"],
))

L(lesson(
    "l4_06b", "Методы и self", 25,
    summary="Учим объекты действовать. Кто такой self.",
    theory=r"""
    ## Функция внутри класса
    Строка умеет `upper()`, список умеет `append()`. Такие функции, которые принадлежат объекту, называются **методы**. Напишем свой:
    ```
    class Dog:
        def bark(self):
            print("Гав!")

    rex = Dog()
    rex.bark()
    ```
    Это обычный `def`, только с отступом внутри класса.

    ## Кто такой self
    Собак много, а метод один. Как он узнает, чьё имя вывести? Python передаёт в метод сам объект, у которого его вызвали. Этот объект попадает в первый параметр, и его принято называть `self`, «сам».
    ```
    class Dog:
        def say_name(self):
            print("Я", self.name)

    rex = Dog()
    rex.name = "Рекс"
    bim = Dog()
    bim.name = "Бим"
    rex.say_name()
    bim.say_name()
    ```
    При вызове `rex.say_name()` внутри метода `self` это rex. При вызове `bim.say_name()` это bim. Поэтому выведется `Я Рекс` и `Я Бим`.

    Когда человек говорит «моя сумка», слово «моя» у каждого означает своё. `self` работает так же.

    ## Метод с параметрами
    ```
    class Dog:
        def eat(self, food):
            print(self.name, "ест", food)

    rex = Dog()
    rex.name = "Рекс"
    rex.eat("кашу")
    ```
    В `def` два параметра, а при вызове один аргумент. `self` Python подставил сам.

    ## Метод меняет объект
    ```
    class Counter:
        def reset(self):
            self.n = 0
        def add(self):
            self.n += 1

    c = Counter()
    c.reset()
    c.add()
    c.add()
    print(c.n)
    ```
    Ответ `2`. Всё, что записано через `self.`, остаётся в объекте между вызовами.

    ## Частые ошибки
    ! Забыть `self` в скобках: `def bark():`. При вызове будет `TypeError: takes 0 positional arguments but 1 was given`. Этот один аргумент и есть объект.
    ! Написать внутри метода `name` вместо `self.name`. Без `self.` Python ищет обычную переменную.

    ## Запомните
    - Первый параметр метода всегда `self`.
    - Данные объекта внутри метода: `self.имя`.
    """,
    examples=[
        ex("Лампа", 'class Lamp:\n    on = False\n    def switch(self):\n        self.on = not self.on\n    def show(self):\n        print("горит" if self.on else "не горит")\n\nlamp = Lamp()\nlamp.show()\nlamp.switch()\nlamp.show()', ["Чертёж лампы.", "Сначала выключена.", "Метод-переключатель.", "Меняем на противоположное.", "Метод «показать».", "Смотрим на состояние.", "Создали лампу.", "Пока не горит.", "Нажали.", "Горит."], "не горит\nгорит", "Объект помнит своё состояние между вызовами методов."),
        ex("Метод вызывает метод", 'class Rect:\n    def set(self, w, h):\n        self.w = w\n        self.h = h\n    def area(self):\n        return self.w * self.h\n    def is_big(self):\n        return self.area() > 100\n\nr = Rect()\nr.set(20, 6)\nprint(r.area(), r.is_big())', ["Прямоугольник.", "Задаём размеры.", "Ширина остаётся в объекте.", "Высота тоже.", "Площадь.", "Считаем и возвращаем.", "Большой ли он?", "Свой же метод вызываем через self.", "Создали.", "Задали размеры.", "Проверили."], "120 True", "Вызвать соседний метод можно только через self: self.area()."),
    ],
    note=note("Методы", "Метод — функция внутри класса, которая работает с объектом.",
              ["def метод(self, ...): — self всегда первый.", "self — объект, у которого вызвали метод.", "self.name — данные объекта.", "При вызове self не передают."],
              "class Dog:\n    def bark(self):\n        print(self.name, \"гав\")", 'class A:\n    def set(self, x):\n        self.x = x\n    def twice(self):\n        return self.x * 2\n\na = A()\na.set(4)\nprint(a.twice())', "8", ["Забыли self — будет TypeError."]),
    tasks=[
        T["l4_06_t6"], T["l4_06_t1"], changed(T["l4_06_t2"], difficulty="easy"),
        predict("l4_06b_t1", "easy", "Чей self", 'class Cat:\n    def hi(self):\n        print("Я", self.name)\n\na = Cat()\na.name = "Мурка"\nb = Cat()\nb.name = "Том"\nb.hi()\na.hi()', "Я Том\nЯ Мурка", ["Сначала метод вызвали у b."], "self это тот объект, что стоит перед точкой."),
        T["l4_06_t4"], T["l4_06_t5"],
    ],
    quiz=[Q["l4_06"][1],
          q("Сколько аргументов передать методу def eat(self, food)?", ["Два", "Один", "Ни одного"], 1, "self подставит Python."),
          q("Как внутри метода прочитать имя объекта?", ["name", "self.name", "Dog.name()"], 1, "Без self. это обычная переменная."),
          qt("Что выведет код?", "3", "Метод вызвали трижды.", code="class C:\n    n = 0\n    def add(self):\n        self.n += 1\n\nc = C()\nc.add()\nc.add()\nc.add()\nprint(c.n)")],
    sources=S["l4_06"],
))

L(lesson(
    "l4_07", "__init__: объект сразу с данными", 20,
    summary="Конструктор: задаём имя и возраст в момент создания.",
    theory=r"""
    ## Неудобно и опасно
    Создали собаку, потом отдельной строкой имя, потом возраст. Забыли имя, и метод упадёт с `AttributeError`. Лучше потребовать данные сразу при создании.

    ## Конструктор
    Для этого есть метод с особым именем `__init__`: два подчёркивания, `init`, ещё два. Python вызывает его сам, как только вы создаёте объект.
    ```
    class Dog:
        def __init__(self, name, age):
            self.name = name
            self.age = age

    rex = Dog("Рекс", 3)
    print(rex.name, rex.age)
    ```
    То, что стоит в скобках `Dog("Рекс", 3)`, попадает в параметры `name` и `age`.

    ## Что происходит по шагам
    - Python создаёт пустой объект.
    - Вызывает `__init__`: `self` это новый объект, `name` это `"Рекс"`, `age` это 3.
    - Строка `self.name = name` перекладывает значение из параметра в объект.
    - Готовый объект попадает в `rex`.

    Похоже на заселение в гостиницу. На входе вы заполняете карточку, и без неё ключ не дадут.

    ## Зачем писать self.name = name
    Слева и справа разные вещи. Справа параметр, он исчезнет, когда `__init__` закончится. Слева атрибут, он останется в объекте. Если написать просто `name = name`, ничего не сохранится.

    ## Начальные значения
    Не всё нужно спрашивать. Счёт у нового игрока всегда ноль, и список покупок сначала пустой:
    ```
    class Player:
        def __init__(self, name, level=1):
            self.name = name
            self.level = level
            self.items = []

    p = Player("Аня")
    p.items.append("меч")
    print(p.name, p.level, p.items)
    ```
    Значения по умолчанию работают так же, как в функциях.
    ! Списки создавайте в `__init__`. Если написать `items = []` прямо в классе, список окажется один на всех игроков.

    ## Запомните
    - `__init__` вызывается сам при создании объекта.
    - `self.имя = имя` сохраняет данные.
    - `return` в `__init__` не нужен.
    """,
    examples=[
        ex("Список учеников", 'class Student:\n    def __init__(self, name, marks):\n        self.name = name\n        self.marks = marks\n    def average(self):\n        return round(sum(self.marks) / len(self.marks), 1)\n\nfor s in [Student("Аня", [5, 4]), Student("Ян", [3, 4, 4])]:\n    print(s.name, s.average())', ["Ученик.", "Имя и оценки обязательны.", "Сохранили имя.", "Сохранили оценки.", "Средний балл.", "Считаем по своим оценкам.", "Два объекта прямо в списке.", "У каждого своё среднее."], "Аня 4.5\nЯн 3.7", "Объект создаётся одной строкой и сразу готов к работе."),
        ex("Проверка при создании", 'class Ticket:\n    def __init__(self, price):\n        if price < 0:\n            raise ValueError("Цена меньше нуля")\n        self.price = price\n\nt = Ticket(300)\nprint(t.price)\ntry:\n    Ticket(-5)\nexcept ValueError as e:\n    print(e)', ["Билет.", "Получаем цену.", "Неправильная?", "Такой билет создать нельзя.", "Сохраняем.", "Обычный билет.", "Его цена.", "Пробуем плохой.", "Ошибка возникнет при создании.", "Ловим.", "Показываем."], "300\nЦена меньше нуля", "Неправильный объект просто не появится, и проверять цену в других местах не нужно."),
    ],
    note=note("__init__", "Метод __init__ вызывается сам при создании объекта и записывает его данные.",
              ["def __init__(self, name):", "self.name = name — сохранить в объекте.", "Dog(\"Рекс\") передаёт значение в __init__.", "Списки создавайте внутри __init__."],
              "class Dog:\n    def __init__(self, name, age=1):\n        self.name = name\n        self.age = age", 'class P:\n    def __init__(self, x, y=0):\n        self.x = x\n        self.y = y\n\np = P(5)\nprint(p.x, p.y)', "5 0", ["Подчёркиваний по два с каждой стороны."]),
    tasks=[
        fill("l4_07_t7", "easy", "Город", "Допишите конструктор, чтобы он сохранял название и население.", 'class City:\n    def ___(self, name, people):\n        self.name = name\n        self.people = ___\n\nc = City("Омск", 1100000)\nprint(c.name, c.people)', 'class City:\n    def __init__(self, name, people):\n        self.name = name\n        self.people = people\n\nc = City("Омск", 1100000)\nprint(c.name, c.people)', [("", "Омск 1100000")], ["Особое имя с двойными подчёркиваниями.", "Параметр с тем же именем."]),
        changed(T["l4_07_t2"], difficulty="easy"),
        write("l4_07_t8", "easy", "Собака", "Создайте класс `Dog` с конструктором `(self, name)` и методом `bark()`, который возвращает строку `Рекс: Гав!` (с именем собаки).", 'class Dog:\n    def __init__(self, name):\n        self.name = name\n    def bark(self):\n        return f"{self.name}: Гав!"', ["assert Dog('Рекс').bark() == 'Рекс: Гав!'", "assert Dog('Бим').bark() == 'Бим: Гав!'"], ["Сначала __init__ с self.name = name.", "В bark используйте self.name."]),
        write("l4_07_t9", "medium", "Телефон с зарядом", "Создайте класс `Phone` с конструктором `(self, model, charge=100)` и методом `use(minutes)`: каждая минута отнимает 1 процент, но заряд не опускается ниже 0. Метод возвращает оставшийся заряд.", "class Phone:\n    def __init__(self, model, charge=100):\n        self.model = model\n        self.charge = charge\n    def use(self, minutes):\n        self.charge = max(0, self.charge - minutes)\n        return self.charge", ["p = Phone('X')\nassert p.charge == 100 and p.model == 'X'\nassert p.use(30) == 70\nassert p.use(90) == 0", "assert Phone('Y', 10).use(4) == 6"], ["max(0, число) не даст уйти в минус."]),
        fix("l4_07_t10", "medium", "Общий рюкзак", "Вещи Ани появляются и у Яна. Сделайте так, чтобы у каждого был свой рюкзак.", 'class Hero:\n    bag = []\n    def __init__(self, name):\n        self.name = name\n    def take(self, thing):\n        self.bag.append(thing)', 'class Hero:\n    def __init__(self, name):\n        self.name = name\n        self.bag = []\n    def take(self, thing):\n        self.bag.append(thing)', ["a = Hero('Аня')\nb = Hero('Ян')\na.take('меч')\nassert a.bag == ['меч']\nassert b.bag == [], b.bag"], ["Список создан внутри класса, поэтому он один на всех.", "Создайте self.bag в конструкторе."]),
        practical("l4_07_t11", "Викторина", "Создайте класс `Question(text, answer)` с методом `check(reply)`: он сравнивает ответ без учёта регистра и пробелов по краям. Создайте класс `Quiz` с конструктором без параметров, методом `add(question)` и методом `run(replies)`, который получает список ответов и возвращает строку вида `2 из 3`.",
                  'class Question:\n    def __init__(self, text, answer):\n        self.text = text\n        self.answer = answer\n    def check(self, reply):\n        return reply.strip().lower() == self.answer.lower()\n\nclass Quiz:\n    def __init__(self):\n        self.questions = []\n    def add(self, question):\n        self.questions.append(question)\n    def run(self, replies):\n        right = 0\n        for question, reply in zip(self.questions, replies):\n            if question.check(reply):\n                right += 1\n        return f"{right} из {len(self.questions)}"', ["q = Question('Столица Франции?', 'Париж')\nassert q.check(' париж ') is True\nassert q.check('Рим') is False", "z = Quiz()\nz.add(Question('2+2', '4'))\nz.add(Question('Цвет неба', 'синий'))\nassert z.run(['4', 'зелёный']) == '1 из 2'\nassert z.run(['4', 'СИНИЙ']) == '2 из 2'"], ["Quiz хранит список объектов Question в self.questions.", "В run пройдите zip(self.questions, replies) и вызовите у вопроса check."]),
    ],
    quiz=[Q["l4_07"][0],
          q("Что делает строка self.name = name?", ["Ничего, слева и справа одно и то же", "Сохраняет параметр в объекте", "Создаёт новый класс"], 1, "Параметр исчезнет, а атрибут останется."),
          q("Где создавать список, чтобы он был свой у каждого объекта?", ["Прямо в теле класса", "В __init__ через self"], 1, "Иначе он один на всех."),
          qt("Что выведет код?", "7", "n = 7 сохранили в объекте.", code="class A:\n    def __init__(self, n):\n        self.n = n\n\nprint(A(7).n)")],
    sources=S["l4_07"],
))

L(lesson(
    "l4_07b", "__str__: что покажет print", 15,
    summary="Понятный вывод вместо <Dog object at 0x7f...>.",
    theory=r"""
    ## Загадочная строка
    Выведем свой объект: `print(rex)`. Получим что-то вроде `<__main__.Dog object at 0x7f3a...>`. Python не знает, что для нас важно в собаке, и показывает класс и адрес в памяти.

    ## Объясняем
    Метод `__str__` возвращает строку, которую увидит человек:
    ```
    class Dog:
        def __init__(self, name, age):
            self.name = name
            self.age = age
        def __str__(self):
            return f"{self.name}, {self.age} года"

    rex = Dog("Рекс", 3)
    print(rex)
    ```
    Теперь `Рекс, 3 года`. Сами вы `__str__` не вызываете. Это делает `print`, а ещё `str(rex)` и f-строка: `f"Собака: {rex}"`.

    ## Магические методы
    Методы с двойными подчёркиваниями называют магическими. Волшебства в них нет: Python сам вызывает их в нужный момент. `__init__` при создании, `__str__` при выводе. Скоро встретятся и другие.

    ## Объекты внутри списка
    Выведите список собак, и снова увидите адреса. Для элементов списка Python использует другой метод, `__repr__`. Он нужен программисту, поэтому в нём пишут, как создать такой объект:
    ```
    class Dog:
        def __init__(self, name):
            self.name = name
        def __repr__(self):
            return f"Dog({self.name!r})"

    print([Dog("Рекс"), Dog("Бим")])
    ```
    На экране `[Dog('Рекс'), Dog('Бим')]`. Добавка `!r` в f-строке выводит значение вместе с кавычками.
    > Если `__str__` не написан, `print` возьмёт `__repr__`.

    ## Частая ошибка
    ! Поставить `print` внутрь `__str__` вместо `return`. Метод должен **вернуть** строку, иначе будет `TypeError`.

    ## Запомните
    - `__str__` для людей, `__repr__` для программиста и списков.
    - Оба возвращают строку.
    """,
    examples=[
        ex("Чек", 'class Item:\n    def __init__(self, title, price):\n        self.title = title\n        self.price = price\n    def __str__(self):\n        return f"{self.title:<6}{self.price:>5}"\n\nfor i in [Item("Чай", 50), Item("Сыр", 300)]:\n    print(i)', ["Товар.", "Название и цена.", "Сохраняем.", "Сохраняем.", "Как выводить.", "Название занимает 6 мест, цена прижата вправо на 5.", "Два товара.", "print сам вызывает __str__."], "Чай      50\nСыр     300", "В f-строке :<6 дополняет пробелами справа, а :>5 слева. Получаются ровные столбцы."),
        ex("Два вида", 'class Money:\n    def __init__(self, n):\n        self.n = n\n    def __str__(self):\n        return f"{self.n} руб."\n    def __repr__(self):\n        return f"Money({self.n})"\n\nm = Money(5)\nprint(m)\nprint([m])\nprint(f"Долг: {m}")', ["Деньги.", "Сколько.", "Сохраняем.", "Для людей.", "С валютой.", "Для программиста.", "Как создать такой же.", "Объект.", "print берёт __str__.", "Внутри списка берётся __repr__.", "f-строка берёт __str__."], "5 руб.\n[Money(5)]\nДолг: 5 руб.", "Одни и те же данные показаны по-разному для разных целей."),
    ],
    note=note("__str__ и __repr__", "Эти методы возвращают строку, которой Python показывает объект.",
              ["__str__ — для print и f-строк.", "__repr__ — внутри списков и при отладке.", "Нужен return, а не print."],
              'def __str__(self):\n    return f"{self.name}, {self.age}"', 'class A:\n    def __str__(self):\n        return "это A"\n\nprint(A())', "это A", ["Есть только __repr__ — print возьмёт его."]),
    tasks=[
        changed(T["l4_07_t6"], difficulty="easy"), T["l4_07_t1"], changed(T["l4_07_t4"], difficulty="easy"),
        fix("l4_07b_t1", "medium", "print вместо return", "При выводе объекта Python пишет `TypeError: __str__ returned non-string`. Исправьте метод.", 'class Song:\n    def __init__(self, name):\n        self.name = name\n    def __str__(self):\n        print("Песня:", self.name)\n\nprint(Song("Катюша"))', 'class Song:\n    def __init__(self, name):\n        self.name = name\n    def __str__(self):\n        return f"Песня: {self.name}"\n\nprint(Song("Катюша"))', [("", "Песня: Катюша")], ["Метод должен вернуть строку."]),
        practical("l4_07b_t2", "Таймер", "Создайте класс `Timer(seconds)`. `str(Timer(75))` даёт `01:15`: минуты и секунды всегда из двух цифр. Метод `tick()` уменьшает время на секунду, но не ниже нуля. `repr` возвращает `Timer(75)`.",
                  'class Timer:\n    def __init__(self, seconds):\n        self.seconds = seconds\n    def tick(self):\n        if self.seconds > 0:\n            self.seconds -= 1\n    def __str__(self):\n        m, s = divmod(self.seconds, 60)\n        return f"{m:02}:{s:02}"\n    def __repr__(self):\n        return f"Timer({self.seconds})"', ["t = Timer(75)\nassert str(t) == '01:15', str(t)\nassert repr(t) == 'Timer(75)'", "t = Timer(1)\nt.tick()\nt.tick()\nassert str(t) == '00:00'"], ["divmod(self.seconds, 60) даст минуты и секунды.", "Запись {m:02} дополняет число нулём до двух цифр."]),
    ],
    quiz=[Q["l4_07"][1], Q["l4_07"][2],
          q("Какой метод покажет объект внутри списка?", ["__str__", "__repr__", "__list__"], 1, "Поэтому полезно написать оба."),
          qt("Что выведет код?", "<5>", "f-строка вызывает __str__.", code='class A:\n    def __str__(self):\n        return "5"\n\nprint(f"<{A()}>")')],
    sources=S["l4_07"],
))

L(lesson(
    "l4_07c", "Сравнение и сложение своих объектов", 25,
    summary="Научим объекты понимать ==, + и len().",
    theory=r"""
    ## Одинаковые, но не равные
    ```
    class Point:
        def __init__(self, x, y):
            self.x = x
            self.y = y

    print(Point(1, 2) == Point(1, 2))
    ```
    Ответ `False`. Python не знает, что считать равенством, поэтому сравнивает по-простому: это один и тот же объект или два разных? Два разных.

    ## Метод для ==
    ```
    class Point:
        def __init__(self, x, y):
            self.x = x
            self.y = y
        def __eq__(self, other):
            return self.x == other.x and self.y == other.y

    print(Point(1, 2) == Point(1, 2))
    ```
    Теперь `True`. Когда Python видит `a == b`, он вызывает `a.__eq__(b)`. Левый объект попадает в `self`, правый в `other`, «другой».

    ## Метод для +
    ```
    class Money:
        def __init__(self, amount):
            self.amount = amount
        def __add__(self, other):
            return Money(self.amount + other.amount)

    total = Money(50) + Money(20)
    print(total.amount)
    ```
    `__add__` возвращает **новый** объект, а старые не меняет. Так ведут себя и числа: `2 + 3` не портит двойку.

    ## Какой знак, какой метод
    - `==` это `__eq__`
    - `<` это `__lt__`. Он же нужен, чтобы работал `sorted`.
    - `+` это `__add__`, `*` это `__mul__`
    - `len(x)` это `__len__`
    - `abs(x)` это `__abs__`
    Учить весь список не нужно. Главное знать, что так можно, а название посмотреть в документации.

    ## Когда это уместно
    Сложить два вектора или две суммы денег понятно всем. А что значит «собака плюс собака»? Если приходится объяснять, лучше обычный метод с понятным именем.

    ## Запомните
    - `a == b` вызывает `a.__eq__(b)`.
    - Арифметика возвращает новый объект.
    """,
    examples=[
        ex("Плейлист с len", 'class Playlist:\n    def __init__(self, *songs):\n        self.songs = list(songs)\n    def __len__(self):\n        return len(self.songs)\n    def __add__(self, other):\n        return Playlist(*self.songs, *other.songs)\n\na = Playlist("А", "Б")\nb = Playlist("В")\nprint(len(a), len(a + b), len(b))', ["Плейлист.", "Сколько угодно песен.", "Храним списком.", "Что ответит len().", "Количество песен.", "Что значит плюс.", "Новый плейлист со всеми песнями.", "Две песни.", "Одна.", "Исходные плейлисты не изменились."], "2 3 1", "Сложение создало третий объект, поэтому у a и b всё осталось как было."),
        ex("Сортировка объектов", 'class Runner:\n    def __init__(self, name, time):\n        self.name = name\n        self.time = time\n    def __lt__(self, other):\n        return self.time < other.time\n\nteam = [Runner("Ян", 12.5), Runner("Аня", 11.9)]\nprint([r.name for r in sorted(team)])\nprint(min(team).name)', ["Бегун.", "Имя и время.", "Сохраняем.", "Сохраняем.", "Кто «меньше»?", "Тот, у кого время меньше.", "Двое.", "sorted пользуется нашим правилом.", "И min тоже."], "['Аня', 'Ян']\nАня", "Можно обойтись и без __lt__: sorted(team, key=lambda r: r.time)."),
    ],
    note=note("Операторы", "Магические методы говорят Python, что делать со знаками ==, +, < и функцией len.",
              ["a == b → a.__eq__(b)", "a + b → a.__add__(b), вернуть новый объект.", "a < b → a.__lt__(b), нужен для sorted.", "len(a) → a.__len__()"],
              "def __eq__(self, other):\n    return self.x == other.x", 'class N:\n    def __init__(self, v):\n        self.v = v\n    def __add__(self, other):\n        return N(self.v + other.v)\n\nprint((N(2) + N(3)).v)', "5", ["Нужны только те операторы, смысл которых очевиден."]),
    tasks=[
        fill("l4_07c_t1", "easy", "Одинаковые книги", "Книги равны, если совпадают названия.", 'class Book:\n    def __init__(self, title):\n        self.title = title\n    def ___(self, other):\n        return self.title == ___\n\nprint(Book("Муму") == Book("Муму"))\nprint(Book("Муму") == Book("Нос"))', 'class Book:\n    def __init__(self, title):\n        self.title = title\n    def __eq__(self, other):\n        return self.title == other.title\n\nprint(Book("Муму") == Book("Муму"))\nprint(Book("Муму") == Book("Нос"))', [("", "True\nFalse")], ["Имя метода от слова equal.", "Название второй книги."]),
        predict("l4_07c_t2", "easy", "Сколько в коробке", 'class Box:\n    def __init__(self):\n        self.a = [1, 2, 3]\n    def __len__(self):\n        return len(self.a) + 1\n\nprint(len(Box()))', "4", ["len вызывает метод __len__."], "Наш метод вернул длину списка плюс один."),
        write("l4_07c_t3", "easy", "Сложить деньги", "Создайте класс `Money(rub)`. Сложение двух объектов даёт новый `Money` с общей суммой.", "class Money:\n    def __init__(self, rub):\n        self.rub = rub\n    def __add__(self, other):\n        return Money(self.rub + other.rub)", ["a = Money(50)\nb = Money(20)\nc = a + b\nassert c.rub == 70\nassert a.rub == 50 and b.rub == 20"], ["Метод __add__(self, other).", "Верните Money(...), а не число."]),
        T["l4_07_t3"], T["l4_07_t5"],
    ],
    quiz=[Q["l4_07"][3],
          q("Что вернёт A() == A(), если __eq__ не написан?", ["True", "False", "Ошибку"], 1, "Это два разных объекта."),
          q("Что должен вернуть __add__?", ["Новый объект", "Изменённый self", "Ничего"], 0, "Исходные объекты лучше не трогать."),
          qt("Что выведет код?", "9", "len берёт число из __len__.", code="class A:\n    def __len__(self):\n        return 9\n\nprint(len(A()))")],
    sources=S["l4_07"],
))

L(lesson(
    "l4_08", "Наследование: класс на основе другого", 20,
    summary="Взять готовый класс и добавить своё.",
    theory=r"""
    ## Повторяем одно и то же
    У кошки есть имя, у собаки есть имя. Обе едят и спят, только голос разный. Писать два почти одинаковых класса скучно, а исправлять потом придётся оба.

    ## Общее в одном месте
    ```
    class Animal:
        def __init__(self, name):
            self.name = name
        def sleep(self):
            print(self.name, "спит")

    class Cat(Animal):
        def speak(self):
            print(self.name, "говорит мяу")

    murka = Cat("Мурка")
    murka.sleep()
    murka.speak()
    ```
    В скобках после имени класса пишут **родителя**. `Cat` получил от `Animal` всё: и конструктор, и `sleep`. Мы дописали только голос.

    Ребёнок получает от родителей цвет глаз, но характер у него свой.

    ## Заменить метод
    Если написать в наследнике метод с тем же именем, сработает он:
    ```
    class Animal:
        def sound(self):
            return "..."

    class Dog(Animal):
        def sound(self):
            return "Гав"

    print(Animal().sound(), Dog().sound())
    ```
    Python ищет метод сначала в классе самого объекта, потом у родителя. Это называют **переопределением**.

    ## Кто есть кто
    `isinstance(murka, Animal)` вернёт `True`: кошка это тоже животное. А животное вообще не обязательно кошка.

    ## Когда наследовать
    Проверьте фразой «это тоже». Кошка это тоже животное: подходит. Машина и двигатель: машина **имеет** двигатель, но она не двигатель. Тогда двигатель просто хранят в атрибуте: `self.engine = Engine()`.

    ## Запомните
    - `class Cat(Animal):` кошка получает всё от животного.
    - Метод с тем же именем заменяет родительский.
    """,
    examples=[
        ex("Транспорт", 'class Transport:\n    wheels = 4\n    def info(self):\n        return f"колёс: {self.wheels}"\n\nclass Car(Transport):\n    pass\n\nclass Bike(Transport):\n    wheels = 2\n\nprint(Car().info())\nprint(Bike().info())', ["Родитель.", "Обычно колёс четыре.", "Общий метод.", "Берёт значение у самого объекта.", "Машина ничего не меняет.", "Поэтому pass.", "Велосипед.", "Меняет одно значение.", "Метод достался от родителя.", "Тот же метод, но колёс два."], "колёс: 4\nколёс: 2", "Метод info написан один раз и правильно работает для обоих."),
        ex("Проверяем родство", 'class Animal:\n    pass\n\nclass Cat(Animal):\n    pass\n\ntom = Cat()\nprint(isinstance(tom, Cat), isinstance(tom, Animal))\nprint(isinstance(Animal(), Cat))', ["Родитель.", "Пусто.", "Наследник.", "Пусто.", "Кошка.", "Она и кошка, и животное.", "Но не каждое животное кошка."], "True True\nFalse", "В обратную сторону наследование не работает."),
    ],
    note=note("Наследование", "Наследник получает всё, что есть у родителя, и может добавить своё.",
              ["class Cat(Animal): — Animal родитель.", "Метод с тем же именем заменяет родительский.", "isinstance(tom, Animal) → True"],
              "class Cat(Animal):\n    def sound(self):\n        return \"Мяу\"", 'class A:\n    def f(self):\n        return 1\n\nclass B(A):\n    pass\n\nprint(B().f())', "1", ["«Имеет», а не «является» — храните в атрибуте."]),
    tasks=[
        changed(T["l4_08_t6"], difficulty="easy"), T["l4_08_t1"],
        predict("l4_08_t7", "easy", "Своё и родительское", 'class A:\n    x = 1\n    y = 2\n\nclass B(A):\n    y = 20\n\nb = B()\nprint(b.x, b.y)', "1 20", ["Чего нет у B, берётся у A."], "y у наследника своё, а x досталось от родителя."),
        T["l4_08_t3"], T["l4_08_t4"],
        practical("l4_08_t8", "Скидки", "Создайте класс `Discount` с конструктором `(self, value)` и методом `apply(price)`, который возвращает цену без изменений. Наследники: `Percent` уменьшает цену на value процентов, `Fixed` на value рублей, но не ниже 0. Затем напишите функцию `best_price(price, discounts)`: наименьшая цена среди всех скидок (если список пуст, исходная).",
                  "class Discount:\n    def __init__(self, value):\n        self.value = value\n    def apply(self, price):\n        return price\n\nclass Percent(Discount):\n    def apply(self, price):\n        return price - price * self.value / 100\n\nclass Fixed(Discount):\n    def apply(self, price):\n        return max(0, price - self.value)\n\ndef best_price(price, discounts):\n    best = price\n    for d in discounts:\n        best = min(best, d.apply(price))\n    return best", ["assert Percent(10).apply(200) == 180\nassert Fixed(50).apply(30) == 0\nassert Discount(5).apply(100) == 100", "assert best_price(1000, [Percent(10), Fixed(150)]) == 850\nassert best_price(500, []) == 500"], ["Конструктор наследникам писать не нужно, он достался от Discount.", "В best_price сравнивайте d.apply(price) с лучшей ценой."]),
    ],
    quiz=[Q["l4_08"][0], Q["l4_08"][2], Q["l4_08"][3],
          q("Где Python ищет метод сначала?", ["У родителя", "В классе самого объекта", "В обоих сразу"], 1, "Поэтому метод наследника заменяет родительский.")],
    sources=S["l4_08"],
))

L(lesson(
    "l4_08b", "super(): дополнить метод родителя", 20,
    summary="Не переписать, а добавить к тому, что уже делает родитель.",
    theory=r"""
    ## Пропавшее имя
    ```
    class Person:
        def __init__(self, name):
            self.name = name

    class Student(Person):
        def __init__(self, name, grade):
            self.grade = grade
    ```
    Создадим `Student("Аня", 9)` и спросим `name`: будет `AttributeError`. У наследника свой `__init__`, он **заменил** родительский, и строка `self.name = name` не выполнилась.

    ## Зовём родителя
    ```
    class Person:
        def __init__(self, name):
            self.name = name

    class Student(Person):
        def __init__(self, name, grade):
            super().__init__(name)
            self.grade = grade

    s = Student("Аня", 9)
    print(s.name, s.grade)
    ```
    `super()` значит «мой родитель». Строка `super().__init__(name)` просит его выполнить свою часть, а потом мы добавляем класс, в котором учится Аня.

    Бабушкин рецепт супа: «сделай как в старом, только добавь лимон». Переписывать весь рецепт не нужно.

    ## Не только __init__
    ```
    class Person:
        def about(self):
            return "человек"

    class Doctor(Person):
        def about(self):
            return super().about() + ", врач"

    print(Doctor().about())
    ```
    Получится `человек, врач`. Взяли ответ родителя и дополнили.

    ## Когда не нужен
    Если наследнику не нужны новые данные, `__init__` вообще не пишите. Родительский сработает сам.

    ## Частые ошибки
    ! Написать `super().__init__(self, name)`. `self` передавать не нужно, он уже внутри `super()`.
    ! Забыть скобки: `super.__init__`.

    ## Запомните
    - `super().__init__(...)` первой строкой в конструкторе наследника.
    - Своё добавляйте после.
    """,
    examples=[
        ex("Курьер на машине", 'class Courier:\n    def __init__(self, name):\n        self.name = name\n        self.done = 0\n    def deliver(self):\n        self.done += 1\n        print(self.name, "доставил заказ")\n\nclass Driver(Courier):\n    def __init__(self, name, car):\n        super().__init__(name)\n        self.car = car\n    def deliver(self):\n        print("Едет", self.car)\n        super().deliver()\n\nd = Driver("Ян", "Лада")\nd.deliver()\nprint(d.done)', ["Курьер.", "Имя.", "Сохраняем.", "Сколько доставил.", "Доставка.", "Считаем.", "Сообщаем.", "Водитель тоже курьер.", "Ему нужна машина.", "Родитель запишет имя и done.", "Своё добавляем сами.", "Меняем доставку.", "Сначала новое действие.", "Потом всё, что делал родитель.", "Создаём.", "Доставляем.", "Счётчик работает."], "Едет Лада\nЯн доставил заказ\n1", "Без super() пришлось бы копировать строки про счётчик."),
        ex("Дополняем __str__", 'class Product:\n    def __init__(self, title, price):\n        self.title = title\n        self.price = price\n    def __str__(self):\n        return f"{self.title}: {self.price} руб."\n\nclass Sale(Product):\n    def __str__(self):\n        return super().__str__() + " (скидка!)"\n\nprint(Product("Чай", 50))\nprint(Sale("Сыр", 200))', ["Товар.", "Название и цена.", "Сохраняем.", "Сохраняем.", "Как выводить.", "Обычный вид.", "Товар со скидкой.", "Свой вывод.", "Берём родительский и дописываем.", "Обычный.", "Со скидкой."], "Чай: 50 руб.\nСыр: 200 руб. (скидка!)", "Конструктор в Sale не нужен: новых данных нет."),
    ],
    note=note("super()", "super() обращается к родительскому классу.",
              ["super().__init__(name) — выполнить конструктор родителя.", "super().метод() — вызвать родительскую версию.", "self не передают."],
              "class Student(Person):\n    def __init__(self, name, grade):\n        super().__init__(name)\n        self.grade = grade", 'class A:\n    def f(self):\n        return 10\n\nclass B(A):\n    def f(self):\n        return super().f() + 1\n\nprint(B().f())', "11", ["Нет новых данных — __init__ не пишите."]),
    tasks=[
        changed(T["l4_08_t2"], difficulty="easy"),
        fill("l4_08b_t1", "easy", "Электромобиль", "Допишите вызов конструктора родителя.", 'class Car:\n    def __init__(self, model):\n        self.model = model\n\nclass ElectricCar(Car):\n    def __init__(self, model, battery):\n        ___.__init__(___)\n        self.battery = battery\n\nc = ElectricCar("Е-1", 80)\nprint(c.model, c.battery)', 'class Car:\n    def __init__(self, model):\n        self.model = model\n\nclass ElectricCar(Car):\n    def __init__(self, model, battery):\n        super().__init__(model)\n        self.battery = battery\n\nc = ElectricCar("Е-1", 80)\nprint(c.model, c.battery)', [("", "Е-1 80")], ["«Мой родитель» пишется со скобками.", "Родителю нужна модель."]),
        predict("l4_08b_t2", "easy", "Кто говорит", 'class A:\n    def hi(self):\n        print("A")\n\nclass B(A):\n    def hi(self):\n        super().hi()\n        print("B")\n\nB().hi()', "A\nB", ["Сначала вызывается родительский метод."], "super().hi() напечатал A, затем метод продолжился."),
        write("l4_08b_t3", "medium", "Громкий журнал", "Дан класс `Log`. Напишите наследника `LoudLog`, у которого `add(text)` записывает текст заглавными буквами, используя `super().add`.", 'class Log:\n    def __init__(self):\n        self.lines = []\n    def add(self, text):\n        self.lines.append(text)\n\nclass LoudLog(Log):\n    def add(self, text):\n        super().add(text.upper())', ["a = LoudLog()\na.add('привет')\nassert a.lines == ['ПРИВЕТ']\nb = Log()\nb.add('тихо')\nassert b.lines == ['тихо']"], ["super().add(text.upper())"], starter='class Log:\n    def __init__(self):\n        self.lines = []\n    def add(self, text):\n        self.lines.append(text)'),
        T["l4_08_t5"],
    ],
    quiz=[Q["l4_08"][1],
          q("Что будет, если в наследнике написать свой __init__ без super()?", ["Выполнятся оба", "Родительский не выполнится", "Ошибка синтаксиса"], 1, "Новый метод заменил старый."),
          q("Нужно ли передавать self в super().__init__(...)?", ["Да", "Нет"], 1, "Он уже учтён."),
          qt("Что выведет код?", "6", "Родитель вернул 5, прибавили 1.", code="class A:\n    def n(self):\n        return 5\n\nclass B(A):\n    def n(self):\n        return super().n() + 1\n\nprint(B().n())")],
    sources=S["l4_08"],
))

L(lesson(
    "l4_09", "Внутренние данные объекта", 15,
    summary="Что значит подчёркивание в _balance и зачем прятать данные.",
    theory=r"""
    ## Кто угодно может всё испортить
    ```
    class Account:
        def __init__(self):
            self.balance = 100

    a = Account()
    a.balance = -5000
    print(a.balance)
    ```
    Любая строка программы может записать в счёт что угодно, минуя проверки. В большой программе потом не найти, кто это сделал.

    ## Договорённость: одно подчёркивание
    Если имя начинается с `_`, это знак: «внутреннее, снаружи не трогайте».
    ```
    class Account:
        def __init__(self):
            self._balance = 0
        def deposit(self, x):
            if x <= 0:
                raise ValueError("Сумма должна быть больше нуля")
            self._balance += x
        def get_balance(self):
            return self._balance

    a = Account()
    a.deposit(50)
    print(a.get_balance())
    ```
    Менять баланс теперь можно только через `deposit`, а там проверка. Python не запрещает обратиться к `a._balance`, это вежливая табличка «служебный вход», а не замок. Программисты её уважают.

    Идею прятать внутренности и давать наружу понятные методы называют **инкапсуляцией**. Вы нажимаете кнопку лифта и не лезете к проводам.

    ## Два подчёркивания
    Имя `__pin` Python слегка меняет: внутри объекта оно хранится как `_Account__pin`. Поэтому `a.__pin` снаружи не найдётся. Это защита от случайного совпадения имён в наследниках, но не от взлома. Обычно хватает одного подчёркивания.

    ## Есть ли атрибут
    `hasattr(объект, "имя")` отвечает, есть ли у объекта такой атрибут:
    ```
    class A:
        def __init__(self):
            self.x = 1

    print(hasattr(A(), "x"), hasattr(A(), "y"))
    ```
    Ответ `True False`.

    ## Запомните
    - `_имя` внутреннее, снаружи не трогаем.
    - Данные меняем через методы с проверками.
    """,
    examples=[
        ex("Термостат", 'class Thermostat:\n    def __init__(self):\n        self._temp = 20\n    def warmer(self):\n        if self._temp < 25:\n            self._temp += 1\n    def show(self):\n        return self._temp\n\nt = Thermostat()\nfor i in range(10):\n    t.warmer()\nprint(t.show())', ["Регулятор тепла.", "Начальные настройки.", "Внутреннее значение.", "Кнопка «теплее».", "Не больше 25.", "Прибавляем.", "Посмотреть температуру.", "Возвращаем.", "Создали.", "Нажали десять раз.", "Каждый раз метод проверяет предел.", "Выше 25 не поднялось."], "25", "Кто бы ни нажимал кнопку, правило «не больше 25» соблюдается."),
        ex("Копия вместо оригинала", 'class Team:\n    def __init__(self):\n        self._names = ["Аня"]\n    def names(self):\n        return self._names.copy()\n\nt = Team()\nx = t.names()\nx.append("чужой")\nprint(t.names())', ["Команда.", "Создание.", "Внутренний список.", "Показать состав.", "Отдаём копию.", "Команда.", "Взяли список.", "Поменяли свою копию.", "Настоящий состав не пострадал."], "['Аня']", "Если вернуть сам список, его можно было бы изменить снаружи в обход методов."),
    ],
    note=note("Внутренние атрибуты", "Подчёркивание в начале имени говорит: это внутреннее, снаружи не трогать.",
              ["self._balance — внутренний атрибут.", "Менять его — через методы с проверками.", "Списки наружу отдавайте копией.", "hasattr(a, \"x\") — есть ли атрибут."],
              "class Account:\n    def __init__(self):\n        self._balance = 0", 'class A:\n    def __init__(self):\n        self._n = 3\n    def n(self):\n        return self._n\n\nprint(A().n())', "3", ["Python не запрещает доступ, это договорённость."]),
    tasks=[
        fill("l4_09_t7", "easy", "Внутренний счётчик", "Допишите внутренний атрибут `_count`.", 'class Clicker:\n    def __init__(self):\n        self.___ = 0\n    def click(self):\n        self._count += 1\n    def total(self):\n        return ___\n\nc = Clicker()\nc.click()\nc.click()\nprint(c.total())', 'class Clicker:\n    def __init__(self):\n        self._count = 0\n    def click(self):\n        self._count += 1\n    def total(self):\n        return self._count\n\nc = Clicker()\nc.click()\nc.click()\nprint(c.total())', [("", "2")], ["Имя видно в методе click.", "К атрибуту обращаются через self."]),
        predict("l4_09_t8", "easy", "Есть ли атрибут", 'class Cat:\n    def __init__(self):\n        self.name = "Том"\n\nc = Cat()\nprint(hasattr(c, "name"))\nprint(hasattr(c, "age"))\nc.age = 3\nprint(hasattr(c, "age"))', "True\nFalse\nTrue", ["Атрибут можно добавить позже."], "После c.age = 3 атрибут появился."),
        write("l4_09_t9", "easy", "Громкость", "Создайте класс `Speaker`: громкость хранится в `_volume`, сначала 5. Методы `up()` и `down()` меняют её на 1, но она всегда от 0 до 10. Метод `volume()` возвращает громкость.", "class Speaker:\n    def __init__(self):\n        self._volume = 5\n    def up(self):\n        if self._volume < 10:\n            self._volume += 1\n    def down(self):\n        if self._volume > 0:\n            self._volume -= 1\n    def volume(self):\n        return self._volume", ["s = Speaker()\nassert s.volume() == 5\ns.up()\nassert s.volume() == 6\nfor i in range(20):\n    s.up()\nassert s.volume() == 10\nfor i in range(20):\n    s.down()\nassert s.volume() == 0"], ["Проверяйте предел перед изменением."]),
        T["l4_09_t3"],
        practical("l4_09_t10", "Замок с кодом", "Создайте класс `Lock(code)`. Код хранится во внутреннем атрибуте. Метод `open(code)` возвращает True, если код верный. После трёх неверных попыток подряд замок блокируется, и `open` всегда возвращает False, даже с верным кодом. Верный код сбрасывает счётчик ошибок. Метод `is_blocked()` говорит, заблокирован ли замок.",
                  "class Lock:\n    def __init__(self, code):\n        self._code = code\n        self._errors = 0\n    def is_blocked(self):\n        return self._errors >= 3\n    def open(self, code):\n        if self.is_blocked():\n            return False\n        if code == self._code:\n            self._errors = 0\n            return True\n        self._errors += 1\n        return False", ["a = Lock('1234')\nassert a.open('0') is False\nassert a.open('1234') is True\nassert a.is_blocked() is False", "a = Lock('1')\na.open('x'); a.open('x'); a.open('x')\nassert a.is_blocked() is True\nassert a.open('1') is False", "a = Lock('1')\na.open('x'); a.open('x'); a.open('1'); a.open('x'); a.open('x')\nassert a.is_blocked() is False"], ["Храните код и количество ошибок подряд.", "Блокировку проверьте первой.", "При верном коде обнулите счётчик."]),
    ],
    quiz=[Q["l4_09"][0], Q["l4_09"][3],
          q("Запретит ли Python обратиться к a._balance?", ["Да, будет ошибка", "Нет, это договорённость"], 1, "Подчёркивание предупреждает, но не закрывает."),
          q("Зачем менять баланс через метод deposit?", ["Там есть проверка суммы", "Так быстрее", "Иначе баланс не изменится"], 0, "Правило записано в одном месте.")],
    sources=S["l4_09"],
))

L(lesson(
    "l4_09b", "@property: метод, похожий на атрибут", 15,
    summary="Писать a.balance без скобок и при этом считать на ходу.",
    theory=r"""
    ## Скобки, без которых можно обойтись
    `a.get_balance()` читается тяжелее, чем `a.balance`. Но если просто сделать атрибут `balance`, его можно испортить. Хочется читать как атрибут, а менять не давать.

    ## Строчка сверху
    ```
    class Account:
        def __init__(self):
            self._balance = 0
        def deposit(self, x):
            self._balance += x
        @property
        def balance(self):
            return self._balance

    a = Account()
    a.deposit(50)
    print(a.balance)
    ```
    `@property` над методом говорит Python: «когда попросят `balance`, вызови этот метод сам». Скобки не нужны. Такой атрибут называют **свойством**.

    Знак `@` пока просто запомните. Как он устроен, разберём в уроке про декораторы.

    ## Только чтение
    Попробуем записать: `a.balance = 1000`. Будет `AttributeError`. Прочитать можно, изменить нельзя. Именно это нам и нужно.

    ## Значение, которое считается
    Площадь не нужно хранить: её можно вычислить, и тогда она никогда не устареет.
    ```
    class Rect:
        def __init__(self, w, h):
            self.w = w
            self.h = h
        @property
        def area(self):
            return self.w * self.h

    r = Rect(2, 3)
    print(r.area)
    r.w = 10
    print(r.area)
    ```
    Сначала `6`, потом `30`. Если бы площадь записали в `__init__`, она осталась бы шестёркой.

    ## Когда не стоит
    Если действие долгое или что-то меняет, оставьте обычный метод со скобками. Свойство обещает: «я просто расскажу».

    ## Частая ошибка
    ! Вызвать со скобками: `r.area()`. Python ответит `'int' object is not callable`: он уже получил число и пробует его вызвать.

    ## Запомните
    - `@property` над методом, читаем без скобок.
    - Записать в такое свойство нельзя.
    """,
    examples=[
        ex("Полное имя", 'class User:\n    def __init__(self, first, last):\n        self.first = first\n        self.last = last\n    @property\n    def full_name(self):\n        return f"{self.first} {self.last}"\n\nu = User("Анна", "Котова")\nprint(u.full_name)\nu.last = "Белова"\nprint(u.full_name)', ["Пользователь.", "Имя и фамилия.", "Сохраняем.", "Сохраняем.", "Свойство.", "Имя свойства.", "Собираем из частей.", "Создали.", "Читаем без скобок.", "Сменили фамилию.", "Полное имя обновилось само."], "Анна Котова\nАнна Белова", "Полное имя нигде не хранится, поэтому не может разойтись с фамилией."),
        ex("Записать нельзя", 'class Game:\n    @property\n    def version(self):\n        return "1.0"\n\ng = Game()\nprint(g.version)\ntry:\n    g.version = "2.0"\nexcept AttributeError:\n    print("менять нельзя")', ["Игра.", "Свойство.", "Версия.", "Всегда одна.", "Создали.", "Прочитали.", "Пробуем изменить.", "Записи для этого свойства нет.", "Ловим ошибку.", "Сообщаем."], "1.0\nменять нельзя", "AttributeError здесь работает на нас: случайная запись сразу заметна."),
    ],
    note=note("@property", "Свойство читается как атрибут, а внутри выполняется метод.",
              ["@property ставят над методом.", "Читают без скобок: r.area.", "Записать значение нельзя."],
              "@property\ndef area(self):\n    return self.w * self.h", 'class C:\n    def __init__(self, r):\n        self.r = r\n    @property\n    def d(self):\n        return self.r * 2\n\nprint(C(5).d)', "10", ["Подходит для того, что быстро считается."]),
    tasks=[
        fill("l4_09b_t1", "easy", "Возраст по году", "Сделайте метод `age` свойством и прочитайте его.", 'class Person:\n    def __init__(self, year):\n        self.year = year\n    ___\n    def age(self):\n        return 2026 - self.year\n\np = Person(2010)\nprint(p.___)', 'class Person:\n    def __init__(self, year):\n        self.year = year\n    @property\n    def age(self):\n        return 2026 - self.year\n\np = Person(2010)\nprint(p.age)', [("", "16")], ["Строчка со знаком @.", "Свойство читают без скобок."]),
        predict("l4_09b_t2", "easy", "Пересчёт", 'class Cart:\n    def __init__(self):\n        self.items = [10, 20]\n    @property\n    def total(self):\n        return sum(self.items)\n\nc = Cart()\nprint(c.total)\nc.items.append(5)\nprint(c.total)', "30\n35", ["Свойство считается при каждом чтении."], "После добавления сумма пересчиталась."),
        write("l4_09b_t3", "easy", "Средний балл", "Создайте класс `Student(marks)`, где marks это список. Свойство `average` возвращает среднее, а для пустого списка 0.", "class Student:\n    def __init__(self, marks):\n        self.marks = marks\n    @property\n    def average(self):\n        if not self.marks:\n            return 0\n        return sum(self.marks) / len(self.marks)", ["assert Student([5, 4]).average == 4.5", "assert Student([]).average == 0"], ["@property над def average(self):"]),
        changed(T["l4_09_t6"], difficulty="medium"),
        T["l4_09_t4"],
    ],
    quiz=[Q["l4_09"][1], Q["l4_09"][2],
          q("Как прочитать свойство area?", ["r.area()", "r.area", "area(r)"], 1, "Скобки не нужны."),
          q("Почему площадь лучше сделать свойством, а не записать в __init__?", ["Она пересчитается при смене сторон", "Она займёт меньше строк", "Иначе её не прочитать"], 0, "Сохранённое значение могло бы устареть.")],
    sources=S["l4_09"],
))

L(lesson(
    "l4_09c", "setter: проверка при записи", 20,
    summary="Обычное p.age = 20, но с проверкой внутри.",
    theory=r"""
    ## Разрешим менять, но с умом
    Возраст человека меняется, запретить запись нельзя. Но `p.age = -5` принимать не хочется. Свойству можно добавить вторую часть, **setter**: она срабатывает при записи.
    ```
    class Person:
        def __init__(self, age):
            self.age = age
        @property
        def age(self):
            return self._age
        @age.setter
        def age(self, value):
            if value < 0:
                raise ValueError("Возраст не бывает отрицательным")
            self._age = value

    p = Person(20)
    p.age = 21
    print(p.age)
    ```

    ## Два метода с одним именем
    - Под `@property` чтение: выполнится при `print(p.age)`.
    - Под `@age.setter` запись: выполнится при `p.age = 21`. Число 21 попадёт в `value`.
    Имя перед `.setter` должно совпадать с именем свойства.

    Снаружи всё выглядит как обычный атрибут. Представьте вахтёра: дверь та же, но входящих проверяют.

    ## Где лежит число на самом деле
    В `_age`, с подчёркиванием. Свойство `age` только показывает и проверяет его.
    ! Написать внутри setter `self.age = value` нельзя. Это снова вызовет setter, тот ещё раз, и так до `RecursionError`. Записывайте в `self._age`.

    ## Проверка при создании
    Заметили в `__init__` строку `self.age = age`, без подчёркивания? Так и задумано: запись пройдёт через setter, и создать человека с возрастом -5 тоже не получится.

    ## Нужен ли он всегда
    Нет. Если проверять нечего, хватит обычного атрибута. Добавить свойство можно потом, и код, который пишет `p.age = 21`, менять не придётся.

    ## Запомните
    - `@имя.setter` проверяет при записи.
    - Настоящее значение храните в `_имя`.
    """,
    examples=[
        ex("Имя без лишних пробелов", 'class User:\n    def __init__(self, name):\n        self.name = name\n    @property\n    def name(self):\n        return self._name\n    @name.setter\n    def name(self, value):\n        self._name = value.strip().title()\n\nu = User("  анна ")\nprint(u.name)\nu.name = "ЯН"\nprint(u.name)', ["Пользователь.", "Имя при создании.", "Идёт через setter.", "Чтение.", "Имя свойства.", "Отдаём внутреннее.", "Запись.", "Новое имя в value.", "Чистим и сохраняем.", "Плохо записанное имя.", "Уже чистое.", "Меняем.", "Снова чистое."], "Анна\nЯн", "Setter может не только проверять, но и приводить значение в порядок."),
        ex("Ошибка при записи", 'class Volume:\n    def __init__(self):\n        self.level = 5\n    @property\n    def level(self):\n        return self._level\n    @level.setter\n    def level(self, value):\n        if value < 0 or value > 10:\n            raise ValueError("от 0 до 10")\n        self._level = value\n\nv = Volume()\ntry:\n    v.level = 99\nexcept ValueError as e:\n    print("Нельзя:", e)\nprint(v.level)', ["Громкость.", "Создание.", "Начальное значение.", "Чтение.", "Имя.", "Внутреннее значение.", "Запись.", "Новое значение.", "Вне границ?", "Отказываем.", "Сохраняем.", "Создали.", "Пробуем плохое значение.", "Сработает setter.", "Ловим.", "Причина.", "Значение осталось прежним."], "Нельзя: от 0 до 10\n5", "raise сработал раньше записи, поэтому старое значение цело."),
    ],
    note=note("setter", "Setter выполняется, когда свойству присваивают значение.",
              ["@age.setter над вторым методом age.", "Новое значение приходит в параметр.", "Сохраняйте в self._age, а не в self.age."],
              "@age.setter\ndef age(self, value):\n    if value < 0:\n        raise ValueError(\"меньше нуля\")\n    self._age = value", 'class A:\n    @property\n    def x(self):\n        return self._x\n    @x.setter\n    def x(self, v):\n        self._x = v * 2\n\na = A()\na.x = 4\nprint(a.x)', "8", ["RecursionError — забыли подчёркивание."]),
    tasks=[
        fill("l4_09c_t1", "easy", "Цена не меньше нуля", "Допишите название setter и внутренний атрибут.", 'class Product:\n    @property\n    def price(self):\n        return self._price\n    @___.setter\n    def price(self, value):\n        self.___ = max(0, value)\n\np = Product()\np.price = -10\nprint(p.price)\np.price = 70\nprint(p.price)', 'class Product:\n    @property\n    def price(self):\n        return self._price\n    @price.setter\n    def price(self, value):\n        self._price = max(0, value)\n\np = Product()\np.price = -10\nprint(p.price)\np.price = 70\nprint(p.price)', [("", "0\n70")], ["Перед .setter стоит имя свойства.", "Значение хранится с подчёркиванием."]),
        T["l4_09_t1"],
        predict("l4_09c_t2", "easy", "Что запишется", 'class Score:\n    @property\n    def value(self):\n        return self._value\n    @value.setter\n    def value(self, x):\n        self._value = x if x <= 100 else 100\n\ns = Score()\ns.value = 250\nprint(s.value)\ns.value = 40\nprint(s.value)', "100\n40", ["Больше ста не запишется."], "Setter заменил 250 на 100, а 40 оставил."),
        T["l4_09_t2"],
        changed(T["l4_09_t5"], difficulty="hard"),
    ],
    quiz=[q("Когда выполняется setter?", ["При чтении свойства", "При присваивании p.age = 5", "При удалении"], 1, "Для чтения есть часть под @property."),
          q("Почему в setter пишут self._age = value?", ["Так короче", "Иначе setter вызовет сам себя без конца", "Подчёркивание ускоряет код"], 1, "Запись в self.age снова запустит setter."),
          qt("Что выведет код?", "1", "Setter записал длину строки.", code='class A:\n    @property\n    def n(self):\n        return self._n\n    @n.setter\n    def n(self, v):\n        self._n = len(v)\n\na = A()\na.n = "я"\nprint(a.n)'),
          q("Всегда ли нужен setter?", ["Да", "Только если запись нужно проверять"], 1, "Обычный атрибут проще.")],
    sources=S["l4_09"],
))

L(lesson(
    "l4_10", "Полиморфизм: одна команда, разные ответы", 20,
    summary="Вызываем один метод у разных объектов и не спрашиваем, кто перед нами.",
    theory=r"""
    ## Одна кнопка для всех
    Кнопка «Играть» есть и у фильма, и у песни, и у игры. Нажимаете одинаково, а происходит разное. В программировании это называется **полиморфизм**: страшное слово для простой вещи.

    ## Без него
    ```
    def sound(animal):
        if animal == "кот":
            return "мяу"
        elif animal == "пёс":
            return "гав"
        return "?"
    ```
    Добавился попугай, и функцию надо менять. Таких функций десять, и менять придётся все.

    ## С ним
    ```
    class Cat:
        def sound(self):
            return "мяу"

    class Dog:
        def sound(self):
            return "гав"

    for animal in [Cat(), Dog()]:
        print(animal.sound())
    ```
    Цикл не знает, кто там внутри. Он просто просит `sound()`, и каждый отвечает по-своему. Появится класс `Parrot` с методом `sound`, и цикл заработает с ним без правок.

    ## Общий родитель не обязателен
    `Cat` и `Dog` здесь не связаны наследованием. Python не проверяет происхождение, ему важно, чтобы метод был. Об этом говорят: «если крякает как утка, значит, утка». По-английски duck typing.

    ## Вы это уже видели
    `len` работает со строкой, списком и словарём. Плюс складывает числа и склеивает строки. Одна команда, а действие зависит от объекта.

    ## Запомните
    - Дайте разным классам метод с **одинаковым именем**.
    - Вместо цепочки `if` по типам просто вызовите его.
    """,
    examples=[
        ex("Способы оплаты", 'class Cash:\n    def pay(self, amount):\n        return f"наличные: {amount}"\n\nclass Card:\n    def pay(self, amount):\n        return f"карта: {amount * 1.01:.0f}"\n\ndef checkout(method, amount):\n    print("Оплата,", method.pay(amount))\n\ncheckout(Cash(), 1000)\ncheckout(Card(), 1000)', ["Наличные.", "Метод pay.", "Без комиссии.", "Карта.", "Метод с тем же именем.", "Комиссия один процент.", "Касса получает любой способ.", "И просто просит заплатить.", "Наличными.", "Картой."], "Оплата, наличные: 1000\nОплата, карта: 1010", "Захотите добавить оплату по QR-коду, функцию checkout менять не придётся."),
        ex("Разные фигуры в одном списке", 'class Square:\n    def __init__(self, a):\n        self.a = a\n    def area(self):\n        return self.a ** 2\n\nclass Triangle:\n    def __init__(self, base, height):\n        self.base = base\n        self.height = height\n    def area(self):\n        return self.base * self.height / 2\n\nshapes = [Square(4), Triangle(6, 3)]\nprint(sum(s.area() for s in shapes))\nprint(max(shapes, key=lambda s: s.area()).area())', ["Квадрат.", "Сторона.", "Сохраняем.", "Площадь.", "По своей формуле.", "Треугольник.", "Основание и высота.", "Сохраняем.", "Сохраняем.", "Площадь.", "Другая формула.", "Список разных фигур.", "Общая площадь.", "Самая большая."], "25.0\n16", "Функции sum и max ничего не знают о формулах, они спрашивают саму фигуру."),
    ],
    note=note("Полиморфизм", "Разные объекты отвечают на один и тот же вызов по-своему.",
              ["Одинаковое имя метода в разных классах.", "Общий родитель не обязателен.", "Не проверяйте тип, просто вызывайте метод."],
              "for shape in shapes:\n    print(shape.area())", 'class A:\n    def hi(self):\n        return "a"\n\nclass B:\n    def hi(self):\n        return "b"\n\nprint([x.hi() for x in [A(), B()]])', "['a', 'b']", ["Новый класс работает со старым кодом без правок."]),
    tasks=[
        changed(T["l4_10_t6"], difficulty="easy"), T["l4_10_t2"], T["l4_10_t1"], T["l4_10_t4"],
        changed(T["l4_10_t3"], solution="class Rect:\n    def __init__(self, w, h):\n        self.w = w\n        self.h = h\n    def area(self):\n        return self.w * self.h\n\nclass Circle:\n    def __init__(self, r):\n        self.r = r\n    def area(self):\n        return 3.14 * self.r ** 2\n\ndef total_area(shapes):\n    return round(sum(s.area() for s in shapes), 2)"),
        practical("l4_10_t7", "Меню команд", "Создайте три класса с методом `run(text)`: `Upper` возвращает текст заглавными, `Reverse` задом наперёд, `Count` количество символов (число). Соберите словарь команд `upper`, `reverse`, `count` → объект. Читайте строки вида `upper привет` до слова `конец` и выводите результат. Для незнакомой команды выведите `Нет команды`.",
                  'class Upper:\n    def run(self, text):\n        return text.upper()\n\nclass Reverse:\n    def run(self, text):\n        return text[::-1]\n\nclass Count:\n    def run(self, text):\n        return len(text)\n\ncommands = {"upper": Upper(), "reverse": Reverse(), "count": Count()}\nwhile True:\n    line = input()\n    if line == "конец":\n        break\n    name, text = line.split()\n    if name in commands:\n        print(commands[name].run(text))\n    else:\n        print("Нет команды")',
                  [("upper привет\ncount кот\nконец", "ПРИВЕТ\n3"), ("reverse кот\nfly кот\nконец", "ток\nНет команды"), ("count a\nконец", "1", True)], ["Объекты можно хранить значениями словаря.", "commands[name].run(text) вызовет нужный метод без единого if по командам."]),
    ],
    quiz=[Q["l4_10"][0], Q["l4_10"][2], Q["l4_10"][3],
          q("Нужен ли классам общий родитель, чтобы лежать в одном цикле?", ["Да", "Нет, достаточно одинакового метода"], 1, "Python проверяет только наличие метода.")],
    sources=S["l4_10"],
))

L(lesson(
    "l4_10b", "Абстрактные классы: обязательные методы", 20,
    summary="Как потребовать, чтобы каждый наследник написал нужный метод.",
    theory=r"""
    ## Забыли метод
    Договорились: у каждой фигуры есть `area()`. Кто-то написал класс `Star` и забыл про площадь. Ошибка вылезет потом, в самом неудобном месте. Хорошо бы Python предупредил сразу.

    ## Незаполненная анкета
    **Абстрактный класс** это анкета с обязательными полями. Сама анкета ничего не делает, но пока поля пустые, её не примут.
    ```
    from abc import ABC, abstractmethod

    class Shape(ABC):
        @abstractmethod
        def area(self):
            pass

    class Square(Shape):
        def __init__(self, a):
            self.a = a
        def area(self):
            return self.a ** 2

    print(Square(3).area())
    ```
    - `ABC` это готовый родитель для абстрактных классов.
    - `@abstractmethod` помечает метод: «наследник обязан его написать».

    ## Что запрещено
    Создать сам `Shape()` нельзя: будет `TypeError`. И наследника, который забыл `area`, тоже нельзя:
    ```
    from abc import ABC, abstractmethod

    class Shape(ABC):
        @abstractmethod
        def area(self):
            pass

    class Star(Shape):
        pass

    try:
        Star()
    except TypeError:
        print("Star не готов: нет area")
    ```
    Ошибка возникает сразу при создании объекта. Так её легко найти.

    ## Обычные методы тоже можно
    В абстрактном классе могут быть готовые методы, общие для всех. Они спокойно вызывают абстрактный: к моменту вызова наследник его уже написал.

    ## Нужно ли это новичку
    Для маленькой программы хватит обычного родителя. Абстрактные классы помогают, когда над кодом работают несколько человек или классов становится много.

    ## Запомните
    - `class Shape(ABC):` и `@abstractmethod` над обязательным методом.
    - Абстрактный класс нельзя создать напрямую.
    """,
    examples=[
        ex("Отчёты", 'from abc import ABC, abstractmethod\n\nclass Report(ABC):\n    @abstractmethod\n    def body(self):\n        pass\n    def show(self):\n        print("=== Отчёт ===")\n        print(self.body())\n\nclass Sales(Report):\n    def body(self):\n        return "Продано: 10"\n\nSales().show()', ["Берём два инструмента.", "Основа для отчётов.", "Обязательный метод.", "Что внутри отчёта.", "Здесь не знаем.", "Общий для всех метод.", "Заголовок одинаковый.", "Содержимое даст наследник.", "Отчёт о продажах.", "Пишем обязательную часть.", "Свой текст.", "Заголовок достался от родителя."], "=== Отчёт ===\nПродано: 10", "Родитель описал порядок, наследник заполнил пустое место."),
        ex("Проверяем запрет", 'from abc import ABC, abstractmethod\n\nclass Player(ABC):\n    @abstractmethod\n    def play(self):\n        pass\n\ntry:\n    Player()\nexcept TypeError:\n    print("Это только шаблон")', ["Инструменты.", "Абстрактный класс.", "Обязательный метод.", "Играть.", "Без действия.", "Пробуем создать.", "Так нельзя.", "Ловим.", "Сообщаем."], "Это только шаблон", "Создать можно только наследника, у которого есть play."),
    ],
    note=note("Абстрактный класс", "Класс-шаблон с методами, которые обязан написать наследник.",
              ["from abc import ABC, abstractmethod", "class Shape(ABC):", "@abstractmethod над обязательным методом.", "Без этого метода объект не создастся: TypeError."],
              "class Shape(ABC):\n    @abstractmethod\n    def area(self):\n        pass", 'from abc import ABC, abstractmethod\n\nclass A(ABC):\n    @abstractmethod\n    def f(self):\n        pass\n\nclass B(A):\n    def f(self):\n        return 7\n\nprint(B().f())', "7", ["Обычные методы в таком классе тоже можно писать."]),
    tasks=[
        fill("l4_10b_t1", "easy", "Обязательный метод", "Сделайте класс абстрактным, а метод обязательным.", 'from abc import ABC, abstractmethod\n\nclass Animal(___):\n    @___\n    def sound(self):\n        pass\n\nclass Cat(Animal):\n    def sound(self):\n        return "мяу"\n\nprint(Cat().sound())\ntry:\n    Animal()\nexcept TypeError:\n    print("нельзя")', 'from abc import ABC, abstractmethod\n\nclass Animal(ABC):\n    @abstractmethod\n    def sound(self):\n        pass\n\nclass Cat(Animal):\n    def sound(self):\n        return "мяу"\n\nprint(Cat().sound())\ntry:\n    Animal()\nexcept TypeError:\n    print("нельзя")', [("", "мяу\nнельзя")], ["Оба слова есть в первой строке."]),
        predict("l4_10b_t2", "easy", "Готов ли класс", 'from abc import ABC, abstractmethod\n\nclass A(ABC):\n    @abstractmethod\n    def f(self):\n        pass\n\nclass B(A):\n    def g(self):\n        return 1\n\ntry:\n    print(B().g())\nexcept TypeError:\n    print("нет f")', "нет f", ["Написал ли B обязательный метод?"], "B не описал f, поэтому объект даже не создался."),
        write("l4_10b_t3", "easy", "Допишите наследника", "Дан абстрактный класс `Shape`. Напишите `Rect(w, h)` с методом `area()`.", "from abc import ABC, abstractmethod\n\nclass Shape(ABC):\n    @abstractmethod\n    def area(self):\n        pass\n\nclass Rect(Shape):\n    def __init__(self, w, h):\n        self.w = w\n        self.h = h\n    def area(self):\n        return self.w * self.h", ["assert Rect(3, 4).area() == 12\nassert isinstance(Rect(1, 1), Shape)"], ["class Rect(Shape): с конструктором и area."], starter="from abc import ABC, abstractmethod\n\nclass Shape(ABC):\n    @abstractmethod\n    def area(self):\n        pass"),
        fix("l4_10b_t4", "medium", "Опечатка в имени", "Python пишет: `Can't instantiate abstract class Email without an implementation for abstract method 'send'`. Исправьте.", 'from abc import ABC, abstractmethod\n\nclass Message(ABC):\n    @abstractmethod\n    def send(self):\n        pass\n\nclass Email(Message):\n    def sent(self):\n        return "письмо ушло"\n\nprint(Email().send())', 'from abc import ABC, abstractmethod\n\nclass Message(ABC):\n    @abstractmethod\n    def send(self):\n        pass\n\nclass Email(Message):\n    def send(self):\n        return "письмо ушло"\n\nprint(Email().send())', [("", "письмо ушло")], ["Сравните имена методов в двух классах."]),
        T["l4_10_t5"],
    ],
    quiz=[Q["l4_10"][1],
          q("Что делает @abstractmethod?", ["Ускоряет метод", "Требует, чтобы наследник написал этот метод", "Прячет метод"], 1, "Без него объект не создать."),
          q("Можно ли в абстрактном классе писать обычные методы?", ["Да", "Нет"], 0, "Их получат все наследники."),
          q("Когда вы узнаете о забытом методе?", ["Сразу при создании объекта", "Только при вызове метода", "Никогда"], 0, "В этом и польза.")],
    sources=S["l4_10"],
))
