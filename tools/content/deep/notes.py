"""
Дополнения конспектов уровней 2–6 (версия курса 4).

Конспект становится шпаргалкой для решения задач. Расширяются только
существующие поля, поэтому дополнения видны во всех версиях приложения:
- syntax  — дописываются шаблоны решений (блок кода с комментариями);
- rules   — дописываются правила, без которых задачи не решаются;
- remarks — частые ошибки в виде «Ошибка: … → верно: …» и памятка
  «Как решать» — с чего начинать задачу по этой теме.
"""

NOTES = {}

# ================================================================= уровень 2
NOTES["l2_01"] = dict(
    rules=["`[int(x) for x in input().split()]` — список чисел из строки ввода.", "`print(*a)` — элементы через пробел, без скобок."],
    syntax="""
# Шаблон: пройти и собрать результат
res = []
for x in nums:
    if условие:
        res.append(x)
print(*res)

# Шаблон: читать строки до пустой
items = []
while True:
    s = input()
    if s == "":
        break
    items.append(s)
""",
    remarks=[
        "Ошибка: `sum(input().split())` → верно: сначала числа `[int(x) for x in ...]`.",
        "Ошибка: деление на `len(a)` при пустом списке → проверьте `if a:`.",
        "Как решать: что на входе → что на выходе → план словами → код → проверка на примере из условия.",
    ],
)
NOTES["l2_02"] = dict(
    rules=["Длина среза `a[i:j]` равна `j - i`."],
    syntax="""
# Частые срезы
a[:3]     # первые 3
a[-3:]    # последние 3
a[1:-1]   # без первого и последнего
a[::2]    # каждый второй
a[::-1]   # задом наперёд

# «Изменить» строку = собрать новую
s = "J" + s[1:]
""",
    remarks=[
        "Ошибка: `s[0] = \"J\"` → верно: `s = \"J\" + s[1:]` (строки неизменяемы).",
        "Ошибка: `s[len(s)]` → верно: `s[-1]` (последний индекс len − 1).",
        "Как решать: подставьте индексы маленького примера и выпишите, какие элементы попадут в срез.",
    ],
)
NOTES["l2_03"] = dict(
    rules=["Методы, меняющие список (append, sort, remove…), возвращают None — пишите их отдельной строкой."],
    syntax="""
# Очередь и стек
queue.append(x); first = queue.pop(0)
stack.append(x); last = stack.pop()

# Безопасный поиск
if x in a:
    print(a.index(x))
else:
    print(-1)

# Удалить по условию — новый список
a = [x for x in a if x >= 0]
""",
    remarks=[
        "Ошибка: `a = a.sort()` → верно: `a.sort()` или `b = sorted(a)`.",
        "Ошибка: `a.remove(x)` внутри `for x in a` → верно: новый список через включение.",
        "Ошибка: `pop()` у пустого списка → проверьте `if queue:`.",
    ],
)
NOTES["l2_04"] = dict(
    rules=["`split()` без аргумента пропускает лишние пробелы, `split(\" \")` — нет.", "Флаг «есть хотя бы один»: `any(c.isdigit() for c in s)`."],
    syntax="""
# Разобрать и собрать
name, age = "Аня 20".split()
words = [w.strip() for w in s.split(",")]
text = "-".join(str(n) for n in nums)

# Проверка символов
has_digit = any(c.isdigit() for c in s)
only_letters = s.isalpha()
""",
    remarks=[
        "Ошибка: `s.upper()` без присваивания → верно: `s = s.upper()`.",
        "Ошибка: `words.join(\", \")` → верно: `\", \".join(words)`.",
        "Ошибка: `\"-\".join([1, 2])` → верно: сначала `str()` каждого числа.",
        "Как решать: разбейте сложную цепочку методов на строки с переменными и выведите каждую.",
    ],
)
NOTES["l2_05"] = dict(
    rules=["Распаковка в цикле: `for name, age in people:`."],
    syntax="""
# Список кортежей и поиск максимума
people.append((name, int(age)))
best = people[0]
for p in people:
    if p[1] > best[1]:
        best = p
# то же короче
best = max(people, key=lambda p: p[1])
""",
    remarks=[
        "Ошибка: `(100) + t[1:]` → верно: `(100,) + t[1:]`.",
        "Ошибка: `append(name, age)` → верно: `append((name, age))` — двойные скобки.",
        "Строгое `>` оставляет первого из равных, `>=` — последнего.",
    ],
)
NOTES["l2_06"] = dict(
    rules=["`x in множество` — быстрая проверка, удобна для «уже видели»."],
    syntax="""
# Шаблон «уже видели»
seen = set()
for x in data:
    if x in seen:
        print(x)       # повтор
        break
    seen.add(x)
else:
    print("нет")   # цикл прошёл без break
""",
    remarks=[
        "Ошибка: `s = {}` для множества → верно: `s = set()`.",
        "Ошибка: сначала `add`, потом проверка → всегда «уже есть»; порядок: проверить, потом добавить.",
        "Ошибка: `s[0]` → верно: `sorted(s)[0]` (у множества нет индексов).",
    ],
)
NOTES["l2_07"] = dict(
    rules=["`d[k] = v` и добавляет, и заменяет.", "`d.setdefault(k, []).append(x)` — группировка «ключ → список»."],
    syntax="""
# Счётчик
counts = {}
for w in words:
    counts[w] = counts.get(w, 0) + 1

# Группировка
groups = {}
for name, g in pairs:
    groups.setdefault(name, []).append(g)

for k, v in d.items():
    print(k, v)
""",
    remarks=[
        "Ошибка: `counts[w] += 1` для нового слова → KeyError; верно: `counts.get(w, 0) + 1`.",
        "Ошибка: `for k, v in d:` → верно: `for k, v in d.items():`.",
        "Как решать: решите, что будет ключом, а что значением, и выпишите словарь для примера из условия.",
    ],
)
NOTES["l2_08"] = dict(
    rules=["Ключ-кортеж: сортировка по первому признаку, при равенстве — по второму.", "Минус перед числом в ключе — по убыванию."],
    syntax="""
# Сортировка по нескольким признакам
sorted(words, key=lambda w: (len(w), w))
sorted(rows, key=lambda p: (-p[1], p[0]))

# Нумерация и пары
for i, (name, score) in enumerate(zip(names, scores), start=1):
    print(f"{i}. {name} — {score}")

d = dict(zip(names, ages))
""",
    remarks=[
        "Ошибка: `key=len()` → верно: `key=len` (функция, а не вызов).",
        "Ошибка: забыть `start=1` в enumerate → нумерация с нуля.",
        "Как решать: непонятное включение разверните в обычный цикл.",
    ],
)
NOTES["l2_09"] = dict(
    rules=["`zip(*m)` — столбцы матрицы."],
    syntax="""
# Чтение матрицы
n = int(input())
m = [[int(x) for x in input().split()] for _ in range(n)]

# Перебор
for row in m:
    for x in row:
        ...

# Максимум по всем группам словаря
best = None
for items in d.values():
    for name, price in items:
        if best is None or price > best[1]:
            best = (name, price)
""",
    remarks=[
        "Ошибка: `[[0] * 3] * 3` → верно: `[[0] * 3 for _ in range(3)]`.",
        "Ошибка: путать `m[i][j]` и `m[j][i]` — первый индекс строка.",
        "Как решать: печатайте структуру по уровням: `d`, `d[\"a\"]`, `d[\"a\"][0]`.",
    ],
)

# ================================================================= уровень 3
NOTES["l3_01"] = dict(
    rules=["`def` только запоминает функцию; тело выполняется при каждом вызове."],
    syntax="""
# Структура программы
def show_menu():
    print("1. Старт")
    print("0. Выход")

while True:
    show_menu()
    cmd = input()
    if cmd == "0":
        break
""",
    remarks=[
        "Ошибка: вызов выше `def` → NameError; сначала все def, потом основной код.",
        "Ошибка: `cmd == 0` → верно: `cmd == \"0\"` (input возвращает строку).",
    ],
)
NOTES["l3_02"] = dict(
    rules=["Если в условии «функция возвращает» — нужен return, а не print."],
    syntax="""
# Ищем контрпример
def all_even(nums):
    for x in nums:
        if x % 2 != 0:
            return False   # нашли — сразу выходим
    return True            # ПОСЛЕ цикла

# Простое число
d = 2
while d * d <= n:
    if n % d == 0:
        return False
    d += 1
""",
    remarks=[
        "Ошибка: `return True` внутри цикла → функция завершится на первом элементе.",
        "Ошибка: print вместо return → вызов равен None, `None + 0` → TypeError.",
        "Как решать: напишите 2–3 вызова с ожидаемыми ответами и проверяйте их print.",
    ],
)
NOTES["l3_03"] = dict(
    rules=["Умолчание вычисляется один раз — при выполнении def."],
    syntax="""
# Изменяемое умолчание — правильно
def add(x, items=None):
    if items is None:
        items = []
    items.append(x)
    return items

# Формат чисел
f"{x:.2f}"     f"{x:,.2f}"     f"{x:.{n}f}"
""",
    remarks=[
        "Ошибка: `def f(x, items=[])` → список общий для всех вызовов.",
        "Ошибка: `f(b=1, 2)` → SyntaxError; позиционные пишутся первыми.",
        "`*nums` — кортеж; пустой: `if not nums:`.",
    ],
)
NOTES["l3_04"] = dict(
    rules=["`nonlocal x` — менять переменную внешней функции (замыкание)."],
    syntax="""
# Замыкание
def make_counter():
    count = 0
    def step():
        nonlocal count
        count += 1
        return count
    return step        # без скобок!

# Без global: передать и вернуть
def inc(c):
    return c + 1
counter = inc(counter)
""",
    remarks=[
        "Ошибка: `count += 1` в функции без global → UnboundLocalError.",
        "Ошибка: `return step()` → вернётся число, а не функция.",
    ],
)
NOTES["l3_05"] = dict(
    rules=["filter/map возвращают одноразовый объект — оберните в list() или sorted()."],
    syntax="""
# Конвейер
cheap = filter(lambda it: it[1] <= m, items)
ok = sorted(cheap, key=lambda it: it[1])
names = [it[0] for it in ok]
print(", ".join(names) if names else "ничего")
""",
    remarks=[
        "Ошибка: `lambda x: return x * 2` → верно: `lambda x: x * 2`.",
        "Ошибка: `if filter(...):` → объект всегда истинный; сначала list().",
        "sorted устойчив: при равных ключах сохраняется исходный порядок.",
    ],
)
NOTES["l3_06"] = dict(
    rules=["Три вопроса: самый простой вход? как уменьшить задачу? как собрать ответ из меньшего?"],
    syntax="""
# Число: последняя цифра + остальные
def digit_sum(n):
    if n < 10:
        return n
    return n % 10 + digit_sum(n // 10)

# Строка: хвост + первый символ
def reverse(s):
    if len(s) <= 1:
        return s
    return reverse(s[1:]) + s[0]

# Вложенный список
if isinstance(x, list):
    total += f(x)
""",
    remarks=[
        "Ошибка: базовый случай проверяется после рекурсивного вызова → RecursionError.",
        "Ошибка: `f(n)` вызывает `f(n)` → задача не уменьшается.",
        "Как решать: представьте, что функция для меньшей задачи уже работает.",
    ],
)
NOTES["l3_07"] = dict(
    rules=["Сдвиг буквы по кругу: `chr((ord(c) - ord(\"a\") + k) % 26 + ord(\"a\"))`."],
    syntax="""
nums = list(map(int, input().split()))
q, r = divmod(17, 5)                 # 3, 2
yes = lambda b: "Да" if b else "Нет"
print(yes(all(x >= 3 for x in nums)))
print(*sorted(nums, reverse=True))
""",
    remarks=[
        "Ошибка: `sum = 0` → встроенная sum перестаёт работать; называйте `total`.",
        "Ошибка: `\"1.10\" > \"1.9\"` как строки → False; сравнивайте числа.",
    ],
)

# ================================================================= уровень 4
NOTES["l4_01"] = dict(
    rules=["KeyError — нет ключа, TypeError — не тот тип, ValueError — недопустимое значение.", "Проверки в валидаторе: наличие → тип → значение."],
    syntax="""
def withdraw(balance, amount):
    if amount <= 0:
        raise ValueError("Сумма должна быть положительной")
    if amount > balance:
        raise ValueError("Недостаточно средств")
    return balance - amount

try:
    ...
except Exception as e:
    print(type(e).__name__, e)
""",
    remarks=[
        "Ошибка: проверять значение до проверки типа → упадёт не та ошибка.",
        "Как решать: читайте traceback снизу вверх — тип ошибки, строка, кто вызвал.",
    ],
)
NOTES["l4_02"] = dict(
    rules=["После ошибки остаток try пропускается.", "try внутри цикла ломает только текущий шаг."],
    syntax="""
# Пропускать плохие строки
total, bad = 0, 0
for s in lines:
    try:
        total += float(s)
    except ValueError:
        bad += 1

# Повтор ввода
while True:
    try:
        n = int(input())
        break
    except ValueError:
        print("Введите число")
""",
    remarks=[
        "Ошибка: `except Exception:` первым → частные except не сработают.",
        "Ошибка: голый `except:` прячет опечатки (NameError) → ловите конкретный тип.",
    ],
)
NOTES["l4_03"] = dict(
    rules=["Строки из файла заканчиваются `\\n` — чистите `rstrip(\"\\n\")` или `strip()`."],
    syntax="""
# Прочитать, если файл есть
def load():
    try:
        with open("data.txt", encoding="utf-8") as f:
            return [line.rstrip("\\n") for line in f]
    except FileNotFoundError:
        return []

# Дописать строку
with open("data.txt", "a", encoding="utf-8") as f:
    f.write(text + "\\n")
""",
    remarks=[
        "Ошибка: `print(line)` → пустые строки между строками; верно: `print(line.strip())`.",
        "Ошибка: `f.write(5)` → верно: `f.write(str(5))`.",
    ],
)
NOTES["l4_04"] = dict(
    rules=["Сортировка словаря по значению: `dict(sorted(d.items(), key=lambda kv: kv[1], reverse=True))`."],
    syntax="""
# Агрегация по ключу
totals = {}
with open(path, newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        key = row["product"]
        totals[key] = totals.get(key, 0) + float(row["price"])

# Запись
with open(path, "w", newline="", encoding="utf-8") as f:
    csv.writer(f).writerows(rows)
""",
    remarks=[
        "Ошибка: `sum(r[\"price\"] ...)` → строки; верно: `float(r[\"price\"])`.",
        "Ошибка: без `newline=\"\"` → пустые строки в файле на Windows.",
    ],
)
NOTES["l4_05"] = dict(
    rules=["`most_common(1)` возвращает список: `word, n = c.most_common(1)[0]`."],
    syntax="""
from collections import Counter
from datetime import date
import random, string

word, n = Counter(words).most_common(1)[0]
days = (date.fromisoformat(d2) - date.fromisoformat(d1)).days
r = random.Random(seed)
pwd = "".join(r.choice(string.ascii_letters + string.digits) for _ in range(n))
""",
    remarks=[
        "Ошибка: `import math` + `sqrt(16)` → NameError; верно: `math.sqrt(16)`.",
        "Ошибка: `from math import sqrt` + `math.sqrt` → имени math нет.",
    ],
)
NOTES["l4_06"] = dict(
    rules=["Метод либо меняет данные (без return), либо отвечает на вопрос (return)."],
    syntax="""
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
""",
    remarks=[
        "Ошибка: `value = 0` в методе → переменная пропадёт; верно: `self.value = 0`.",
        "Как решать: выпишите данные объекта (атрибуты) и для каждого метода — меняет он их или возвращает ответ.",
    ],
)
NOTES["l4_07"] = dict(
    rules=["Оператор возвращает новый объект: `return ИмяКласса(...)`."],
    syntax="""
class Vector:
    def __init__(self, x, y):
        self.x, self.y = x, y
    def __add__(self, other):
        return Vector(self.x + other.x, self.y + other.y)
    def __mul__(self, k):
        return Vector(self.x * k, self.y * k)
    def __eq__(self, other):
        return self.x == other.x and self.y == other.y
    def __repr__(self):
        return f"Vector({self.x}, {self.y})"
""",
    remarks=[
        "Ошибка: `name = name` в __init__ → AttributeError позже; верно: `self.name = name`.",
        "Без __eq__ два объекта с одинаковыми данными не равны.",
    ],
)
NOTES["l4_08"] = dict(
    rules=["`self.метод()` ищется с класса самого объекта — родитель вызывает метод наследника."],
    syntax="""
class Account:
    def __init__(self, owner, balance=0):
        self.owner, self.balance = owner, balance
    def withdraw(self, x):
        if x > self.balance:
            raise ValueError("Недостаточно средств")
        self.balance -= x

class Credit(Account):
    def __init__(self, owner, balance=0, limit=1000):
        super().__init__(owner, balance)
        self.limit = limit
    def withdraw(self, x):          # переопределяем
        ...
""",
    remarks=[
        "Как решать: общее → в super(), новое → свои атрибуты, иное поведение → переопределить метод.",
    ],
)
NOTES["l4_09"] = dict(
    rules=["Свойство без setter — только чтение.", "Отдавайте наружу копию списка: `list(self._items)`."],
    syntax="""
class Person:
    def __init__(self, age):
        self.age = age             # вызовет setter
    @property
    def age(self):
        return self._age
    @age.setter
    def age(self, v):
        if not 0 <= v <= 150:
            raise ValueError("Неверный возраст")
        self._age = v              # внутреннее имя!
""",
    remarks=[
        "Ошибка: `self.age = v` внутри setter → RecursionError; верно: `self._age = v`.",
        "Ошибка: getter возвращает `self._history` → снаружи смогут изменить список.",
    ],
)
NOTES["l4_10"] = dict(
    rules=["Абстрактный класс нельзя создать; наследник обязан реализовать абстрактные методы."],
    syntax="""
from abc import ABC, abstractmethod

class Notifier(ABC):
    @abstractmethod
    def send(self, user, text):
        pass
    def notify_all(self, users, text):
        return [self.send(u, text) for u in users]

total = sum(s.area() for s in shapes)
""",
    remarks=[
        "Ошибка: цепочка `if isinstance(x, A) ... elif isinstance(x, B)` → верно: метод в каждом классе.",
    ],
)
NOTES["l4_11"] = dict(
    rules=["Многоразовый объект: `__iter__` каждый раз возвращает новый итератор."],
    syntax="""
class Evens:
    def __init__(self, limit):
        self.limit, self.n = limit, 0
    def __iter__(self):
        return self
    def __next__(self):
        if self.n > self.limit:
            raise StopIteration
        value = self.n
        self.n += 2          # сдвиг позиции!
        return value

it = iter(data)
try:
    x = next(it)
except StopIteration:
    ...
""",
    remarks=[
        "Ошибка: нет сдвига позиции или условия остановки → бесконечный цикл.",
    ],
)
NOTES["l4_12"] = dict(
    rules=["`a, b = b, a + b` — правая часть считается целиком до присваивания."],
    syntax="""
def fib():
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b

def chunks(lst, n):
    for i in range(0, len(lst), n):
        yield lst[i:i + n]

# Конвейер
list(messages(only_errors(read_lines(text))))
""",
    remarks=[
        "Ошибка: `return` вместо `yield` в цикле → только первый элемент.",
    ],
)
NOTES["l4_13"] = dict(
    rules=["`@d` над def — это `f = d(f)`.", "Декоратор с параметром — три уровня: параметр → функция → обёртка."],
    syntax="""
def retry(times):
    def decorator(func):
        def wrapper(*args, **kwargs):
            last = None
            for _ in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last = e
            raise last
        return wrapper
    return decorator

# Атрибут обёртки
wrapper.calls = 0    # до return wrapper
""",
    remarks=[
        "Ошибка: `func(*args, **kwargs)` без return → декорированная функция возвращает None.",
        "Ошибка: `return wrapper()` → вернётся результат, а не функция.",
    ],
)
NOTES["l4_14"] = dict(
    rules=["Подавлять только нужный тип: `exc_type is not None and issubclass(exc_type, нужный)`."],
    syntax="""
@contextmanager
def status():
    print("старт")
    try:
        yield
    finally:
        print("готово")     # даже при ошибке

# Откат в тот же объект
self.data.clear()
self.data.update(self.backup)
""",
    remarks=[
        "Ошибка: код после yield без finally → при ошибке не выполнится.",
        "Ошибка: `self.data = self.backup` → исходный словарь останется испорченным.",
    ],
)

# ================================================================= уровень 5
NOTES["l5_01"] = dict(
    rules=["s на конце (loads/dumps) — работа со строкой, без s — с файлом.", "`max(..., default=0)` — для пустого списка."],
    syntax="""
def load():
    try:
        with open("notes.json", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

new_id = max((n["id"] for n in notes), default=0) + 1
print(json.dumps(data, indent=2, ensure_ascii=False))
""",
    remarks=[
        "Ошибка: `{'a': 1}` или `[1, 2,]` → не JSON (одинарные кавычки, лишняя запятая).",
        "Как решать: непонятную структуру ответа напечатайте с indent=2 и идите по одному уровню.",
    ],
)
NOTES["l5_02"] = dict(
    rules=["Повторять запрос только при временных ошибках (тайм-аут, обрыв)."],
    syntax="""
from urllib.parse import urlparse, parse_qsl, urlencode
url = base.rstrip("/") + "/" + path.lstrip("/")
if params:
    url += "?" + urlencode(params)
for k, v in parse_qsl(urlparse(url).query):
    ...

for _ in range(attempts):
    try:
        return opener(url, timeout=10)
    except (TimeoutError, ConnectionError):
        continue
return None
""",
    remarks=[
        "Ошибка: склеивать параметры вручную → верно: urlencode.",
        "Ошибка: запрос без timeout → программа может ждать вечно.",
    ],
)
NOTES["l5_03"] = dict(
    rules=["Число страниц — вверх: `math.ceil(total / per_page)`."],
    syntax="""
parts = path.strip("/").split("/")
resource = parts[0]
item_id = int(parts[1]) if len(parts) > 1 else None

# Хранилище
self.items = {}
self.next_id = 1

start = (page - 1) * per_page
chunk = items[start:start + per_page] if page >= 1 else []
""",
    remarks=[
        "Как решать маршрутизатор: ресурс известен? → есть id? → id существует? → выбор по методу.",
        "Ошибка: page = 0 → отрицательный start возьмёт элементы с конца.",
    ],
)
NOTES["l5_04"] = dict(
    rules=["Строка результата — кортеж: значение `row[0]`.", "`with conn:` — транзакция: всё или ничего."],
    syntax="""
cur = conn.execute("INSERT INTO t (name) VALUES (?)", (name,))
new_id = cur.lastrowid

row = conn.execute("SELECT phone FROM c WHERE name = ?", (name,)).fetchone()
phone = row[0] if row else None

with conn:
    ...   # ошибка внутри → откат всех изменений
""",
    remarks=[
        "Ошибка: `(name)` → верно: `(name,)` — кортеж из одного элемента.",
        "Ошибка: f-строка в SQL → SQL-инъекция; верно: `?`.",
    ],
)
NOTES["l5_05"] = dict(
    rules=["Порядок выполнения: FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT.", "WHERE — строки, HAVING — группы."],
    syntax="""
-- Без пары в другой таблице
SELECT u.name FROM users u
LEFT JOIN orders o ON o.user_id = u.id
WHERE o.id IS NULL;

-- Топ по сумме
SELECT u.name, SUM(o.total) AS s FROM users u
JOIN orders o ON o.user_id = u.id
GROUP BY u.id HAVING s > 100
ORDER BY s DESC LIMIT 3;
""",
    remarks=[
        "Ошибка: `= NULL` → верно: `IS NULL`.",
        "Как решать: наращивайте запрос по одному предложению и запускайте после каждого.",
    ],
)
NOTES["l5_06"] = dict(
    rules=["Рабочая папка → add → индекс → commit → история → push → GitHub."],
    syntax="""
git init
git add .
git commit -m "Первая версия"
git remote add origin URL
git push -u origin main

# .gitignore
__pycache__/
.venv/
.env
*.log
""",
    remarks=[
        "Ошибка: секрет уже в коммите → .gitignore его не удалит; ключ нужно заменить.",
        "Ошибка: сообщение `fix` или `правки` → пишите, что изменилось.",
    ],
)
NOTES["l5_07"] = dict(
    rules=["Версии сравнивают как списки чисел, выровненные нулями."],
    syntax="""
def parse(v):
    return [int(x) for x in v.split(".")]

a, b = parse(v1), parse(v2)
n = max(len(a), len(b))
a += [0] * (n - len(a)); b += [0] * (n - len(b))
result = (a > b) - (a < b)      # -1, 0 или 1

for op in (">=", "<=", "==", "!=", ">", "<"):   # двухсимвольные первыми
    if cond.startswith(op):
        ...
""",
    remarks=[
        "Ошибка: проверять `>` раньше `>=` → `>=1.2` разберётся как `>` и `=1.2`.",
    ],
)
NOTES["l5_08"] = dict(
    rules=["Задержки повторов: `min(cap, base * 2 ** i)`."],
    syntax="""
temp = resp.get("current", {}).get("temperature")

token = os.environ.get("SERVICE_TOKEN")
if not token:
    raise RuntimeError("Задайте SERVICE_TOKEN")

# Кэш с TTL
cached = cache.get(url)
if cached and now - cached[1] < ttl:
    return cached[0]
""",
    remarks=[
        "Ошибка: `resp[\"a\"][\"b\"]` → KeyError на неполном ответе; верно: цепочка get.",
        "`raise` без аргументов внутри except повторно выбрасывает пойманную ошибку.",
    ],
)
NOTES["l5_09"] = dict(
    rules=["Проверяйте классы данных: обычный, граница (0, пусто, один элемент), чётная/нечётная длина."],
    syntax="""
cases = [([3, 1, 2], 2), ([7], 7), ([1, 2, 3, 4], 2.5)]
for data, expected in cases:
    got = f(data)
    print(data, expected, got, "ok" if got == expected else "ОШИБКА")

with self.assertRaises(ValueError):
    withdraw(100, 500)
""",
    remarks=[
        "Как решать: посчитайте ожидаемый ответ вручную до запуска функции.",
    ],
)
NOTES["l5_10"] = dict(
    rules=["Найдите первое место, где реальное значение расходится с ожидаемым."],
    syntax="""
for n in nums:
    print("n =", n, "count =", count)   # отладочная печать

# Симптом → причина
# нет последнего элемента     → range(1, n) вместо range(1, n + 1)
# работает только 1 шаг цикла → return/break с лишним отступом
# пропуски элементов          → удаление во время for
# результат None              → забыт return
""",
    remarks=[
        "Ошибка: менять несколько мест сразу → непонятно, что помогло.",
        "После исправления снова прогоните все проверки.",
    ],
)

# ================================================================= уровень 6
NOTES["l6_01"] = dict(
    rules=["Скобки и приоритет: expr (+ −) → term (* /) → factor (число или скобки)."],
    syntax="""
def format_number(x):
    x = round(x, 6)
    if x == int(x):
        return str(int(x))
    return f"{x:.6f}".rstrip("0").rstrip(".")

re.findall(r"\\d+(?:\\.\\d+)?|[-+*/()]", expr)   # токены

def term():
    v = factor()
    while peek() in ("*", "/"):
        ...
""",
    remarks=[
        "Как решать: каждая функция — один шаг с понятным входом и выходом; проверяйте их по одной.",
    ],
)
NOTES["l6_02"] = dict(
    rules=["True в арифметике равно 1: баллы можно складывать из условий."],
    syntax="""
groups = [string.ascii_lowercase]
if upper:
    groups.append(string.ascii_uppercase)
chars = [secrets.choice(g) for g in groups]       # гарантия
chars += [secrets.choice("".join(groups)) for _ in range(length - len(chars))]
secrets.SystemRandom().shuffle(chars)
pwd = "".join(chars)

result = set()
while len(result) < n:      # n разных
    result.add(new_password())
""",
    remarks=[
        "Ошибка: без перемешивания гарантированные символы стоят в начале.",
    ],
)
NOTES["l6_03"] = dict(
    rules=["`next((t for t in tasks if t.id == n), None)` — найти или None.", "`@classmethod from_dict(cls, d)` — альтернативный конструктор."],
    syntax="""
cmd, _, arg = line.partition(" ")
if not arg.isdigit():
    print("Нужен номер задачи")

new_id = max((t.id for t in tasks), default=0) + 1
pct = done * 100 // total if total else 0

ORDER = {"high": 0, "medium": 1, "low": 2}
sorted(ts, key=lambda t: (t["done"], ORDER[t["priority"]], t["title"]))
""",
    remarks=[
        "Ошибка: `split()` вместо partition → текст задачи с пробелами разваливается.",
        "Ошибка: `int(arg)` без проверки → ValueError.",
    ],
)
NOTES["l6_04"] = dict(
    rules=["Курс базовой валюты к себе — 1.0."],
    syntax="""
def rate(code):
    if code == base:
        return 1.0
    if code not in rates:
        raise ValueError(f"Неизвестная валюта: {code}")
    return rates[code]
result = round(amount / rate(src) * rate(dst), 2)

f"{x:,.2f}".replace(",", " ")       # 1 234.50
float(parts[0].replace(",", "."))   # 2,5 → 2.5
""",
    remarks=[
        "Как решать оффлайн-режим: внешний try — сеть, внутренний — чтение сохранённого файла.",
    ],
)
NOTES["l6_05"] = dict(
    rules=["Группы `( )` в шаблоне — части, которые нужно достать; `m.groups()` отдаёт их кортежем."],
    syntax="""
PATTERN = re.compile(r"^(\\d{4}-\\d{2}-\\d{2}) (\\d{2}:\\d{2}:\\d{2}) (\\w+) \\[(\\w+)\\] (.+)$")
m = PATTERN.match(line)
if m:
    date, time, level, module, msg = m.groups()

class P(HTMLParser):
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            for name, value in attrs:
                ...

urljoin(base, href)
""",
    remarks=[
        "Ошибка: `[` и `]` без обратного слэша → это набор символов, а не скобки.",
    ],
)
NOTES["l6_06"] = dict(
    rules=["Перебирая папку, которую меняете: `for f in list(folder.iterdir()):`."],
    syntax="""
def unique_path(dst):
    i = 1
    cand = dst
    while cand.exists():
        cand = dst.with_name(f"{dst.stem} ({i}){dst.suffix}")
        i += 1
    return cand

h = hashlib.sha256(f.read_bytes()).hexdigest()
rel = f.relative_to(folder).as_posix()

count, size = result.get(cat, (0, 0))
result[cat] = (count + 1, size + f.stat().st_size)
""",
    remarks=[
        "Ошибка: `suffix` без lower() → `.JPG` не попадёт в изображения.",
    ],
)
NOTES["l6_07"] = dict(
    rules=["Состояние чата: `state = states.setdefault(chat_id, {})`."],
    syntax="""
msg = update.get("message")
if not msg or "text" not in msg:
    return None

# Скользящее окно
q = self.hits[chat_id]                      # defaultdict(deque)
while q and q[0] <= now - self.window:
    q.popleft()
if len(q) >= self.limit:
    return False
q.append(now)
return True
""",
    remarks=[
        "Ошибка: `state = {...}` вместо `state.clear(); state.update({...})` → в states останется старое.",
        "Порядок в обработчике: команды → ответ на активный вопрос → «не понимаю».",
    ],
)
NOTES["l6_08"] = dict(
    rules=["`parse_qs` возвращает списки строк: `params[\"q\"][0]`.", "Content-Length — длина в байтах."],
    syntax="""
try:
    data = json.loads(body)
except (json.JSONDecodeError, TypeError):
    raise ValueError("Некорректный JSON")

body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
line = f"HTTP/1.1 {status} {HTTPStatus(status).phrase}"

path = path.split("?")[0]
""",
    remarks=[
        "Ошибка: id = len(notes) + 1 → после удаления id повторится; храните next_id.",
    ],
)
NOTES["l6_09"] = dict(
    rules=["Хеш токена: `hashlib.sha256(token.encode()).hexdigest()`."],
    syntax="""
marked = {date.fromisoformat(d) for d in days}
d = today if today in marked else today - timedelta(days=1)
count = 0
while d in marked:
    count += 1
    d -= timedelta(days=1)

week = [today - timedelta(days=i) for i in range(6, -1, -1)]
""",
    remarks=[
        "Порядок проверок: токен → владелец → данные → действие.",
        "Ошибка: вычитать даты-строки → сначала `date.fromisoformat`.",
    ],
)
NOTES["l6_10"] = dict(
    rules=["Округление вверх: `math.ceil(a / b)`; процент вниз: `a * 100 // b`."],
    syntax="""
COMMANDS = {"добавить": cmd_add, "список": cmd_list}
cmd, _, arg = line.partition(" ")
handler = COMMANDS.get(cmd)
handler(arg) if handler else print("Неизвестная команда")

name, pages = arg.split(";")
b["read"] = min(b["pages"], b["read"] + n)
books = [Book(**d) for d in json.load(f)]
""",
    remarks=[
        "Как решать: данные → действия → функция на каждое действие → снизу вверх, проверяя каждую.",
    ],
)
