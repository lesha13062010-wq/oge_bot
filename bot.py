import asyncio
import json
import os
import random
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from dotenv import load_dotenv

BOT_TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATS_FILE = os.path.join(BASE_DIR, "stats.json")


def load_stats() -> dict:
    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}
    return {}


def save_stats(stats: dict):
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)


user_stats = load_stats()


def update_user_stat(user: types.User, is_correct: bool):
    uid = str(user.id)
    if uid not in user_stats:
        user_stats[uid] = {"solved": 0, "correct": 0}
    user_stats[uid]["name"] = user.full_name
    user_stats[uid]["username"] = f"@{user.username}" if user.username else "нет юзернейма"
    user_stats[uid]["solved"] += 1
    if is_correct:
        user_stats[uid]["correct"] += 1
    save_stats(user_stats)


THEORY = {
    1: {
        "title": "Задание 1. Количественные параметры информационных объектов",
        "text": (
            "<b>1. Основные формулы:</b>\n"
            "• <code>I = K × i</code>, где <b>I</b> — объём текста, <b>K</b> — число символов, <b>i</b> — вес одного символа.\n"
            "• 1 байт = 8 бит | 1 Кбайт = 1024 байт (2¹⁰) | 1 Мбайт = 1024 Кбайт (2²⁰)\n\n"
            "<b>2. Алгоритм решения (вычеркнули/добавили слово):</b>\n"
            "• Переведите вес одного символа <b>i</b> из бит в байты (разделите на 8).\n"
            "• Разделите изменение объёма (в байтах) на вес 1 символа — получите общее количество удалённых символов.\n"
            "• Вычтите <b>2 символа</b> (лишние запятую и пробел) — получите количество букв в искомом слове."
        ),
    },
    2: {
        "title": "Задание 2. Кодирование и декодирование информации",
        "text": (
            "<b>1. Главный принцип (условие Фано):</b>\n"
            "Для однозначной расшифровки ни один код буквы не должен являться началом другого кода.\n\n"
            "<b>2. Алгоритм решения:</b>\n"
            "• Двигайтесь по шифровке строго слева направо, подбирая коды из таблицы.\n"
            "• Если цепочка зашла в тупик, вернитесь на шаг назад и попробуйте разбить предыдущую группу иначе."
        ),
    },
    3: {
        "title": "Задание 3. Значение логического выражения",
        "text": (
            "<b>1. Логические операции:</b>\n"
            "• <b>НЕ (инверсия)</b> — меняет условие на противоположное:\n"
            "  <code>НЕ (x &gt; 10)</code> → <code>x &lt;= 10</code>\n"
            "  <code>НЕ (x &lt;= 5)</code> → <code>x &gt; 5</code>\n"
            "  <code>НЕ (x нечётное)</code> → <code>x чётное</code>\n"
            "• <b>И (конъюнкция)</b> — истинно, только когда истинны <b>ОБА</b> условия.\n"
            "• <b>ИЛИ (дизъюнкция)</b> — истинно, когда истинно <b>ХОТЯ БЫ ОДНО</b> условие."
        ),
    },
    4: {
        "title": "Задание 4. Кратчайший путь в таблице дорог",
        "text": (
            "<b>Алгоритм решения:</b>\n"
            "• Нарисуйте на черновике точки (пункты) и соедините их линиями по таблице, подписав длины дорог.\n"
            "• Выпишите все возможные маршруты из старта в финиш без повторного захода в один пункт.\n"
            "• Посчитайте длину каждого маршрута и выберите наименьшую."
        ),
    },
    5: {
        "title": "Задание 5. Простой линейный алгоритм для исполнителя",
        "text": (
            "<b>Алгоритм решения:</b>\n"
            "• Запишите действия программы по порядку слева направо, подставляя переменную <b>b</b> там, где встречается неизвестная команда.\n"
            "• Приравняйте полученное выражение к конечному числу и решите уравнение."
        ),
    },
    6: {
        "title": "Задание 6. Программа с условным оператором",
        "text": (
            "<b>Как читать условие:</b>\n"
            "• <code>and</code> (И) — должны выполняться <b>оба</b> неравенства одновременно.\n"
            "• <code>or</code> (ИЛИ) — достаточно выполнения <b>хотя бы одного</b> неравенства.\n"
            "• Подставьте каждую пару <code>(s, t)</code> в условие и посчитайте, сколько раз вывелось YES или NO."
        ),
    },
    7: {
        "title": "Задание 7. Адрес файла в интернете (URL)",
        "text": (
            "<b>Универсальная схема адреса:</b>\n"
            "<code>протокол://сервер/каталог/имя_файла.расширение</code>\n\n"
            "<b>Пример:</b> <code>https://inf.ru</code>"
        ),
    },
    8: {
        "title": "Задание 8. Запросы для поисковых систем",
        "text": (
            "<b>Обозначения:</b>\n"
            "• <code>|</code> — логическое <b>ИЛИ</b> (объединение — страниц больше).\n"
            "• <code>&amp;</code> — логическое <b>И</b> (пересечение — страниц меньше).\n\n"
            "<b>Формула включений и исключений:</b>\n"
            "<code>N(А | Б) = N(А) + N(Б) - N(А &amp; Б)</code>"
        ),
    },
    9: {
        "title": "Задание 9. Подсчёт путей в ориентированном графе",
        "text": (
            "<b>Алгоритм:</b>\n"
            "• Начальному пункту присвойте вес <b>1</b>.\n"
            "• Вес любого следующего пункта равен <b>сумме весов</b> всех пунктов, из которых в него входят стрелки.\n"
            "• Если нужно пройти через пункт В — заранее зачеркните все стрелки в обход него."
        ),
    },
    10: {
        "title": "Задание 10. Системы счисления",
        "text": (
            "<b>Перевод из любой системы в 10-ю:</b>\n"
            "Пронумеруйте цифры числа справа налево, начиная с <b>0</b>. Умножьте каждую цифру на основание системы в степени её номера и сложите.\n"
            "<b>Пример:</b> <code>1101₂ = 1×2³ + 1×2² + 0×2¹ + 1×2⁰ = 8 + 4 + 0 + 1 = 13₁₀</code>\n\n"
            "<b>Цифры 16-й системы:</b> <code>A=10, B=11, C=12, D=13, E=14, F=15</code>."
        ),
    },
}

TASKS = [
    # --- ЗАДАНИЕ 2 ---
    {
        "number": 2,
        "topic": "Декодирование",
        "question": "Расшифруйте сообщение <code>001001110110100</code>, если А=01, Б=100, К=101, Л=111, О=00, С=110.",
        "answer": "облако",
        "explanation": "Разбиваем слева направо: 00 (О) | 100 (Б) | 111 (Л) | 01 (А) | 101 (К) | 00 (О) → <b>облако</b>.",
    },
    {
        "number": 2,
        "topic": "Декодирование",
        "question": "Расшифруйте сообщение <code>000110001101</code>, если Б=00, Е=01, Р=100, Г=101.",
        "answer": "берег",
        "explanation": "Разбиваем слева направо: 00 (Б) | 01 (Е) | 100 (Р) | 01 (Е) | 101 (Г) → <b>берег</b>.",
    },
    {
        "number": 2,
        "topic": "Декодирование",
        "question": "Расшифруйте слово <code>1011110001101</code>, если И=01, К=101, Н=10, О=111, Т=00.",
        "answer": "котик",
        "explanation": "Если начать с Н (10), цепочка зайдёт в тупик. Единственный верный разбор: 101 (К) | 111 (О) | 00 (Т) | 01 (И) | 101 (К) → <b>котик</b>.",
    },

    # --- ЗАДАНИЕ 4 ---
    {
        "number": 4,
        "topic": "Кратчайший путь",
        "question": "Между пунктами построены дороги: A–B = 3, A–C = 7, B–C = 2, B–D = 8, C–D = 4. Найдите длину кратчайшего пути из A в D.",
        "answer": "9",
        "explanation": "Пути из A в D: A–B–D = 11; A–C–D = 11; A–B–C–D = 3 + 2 + 4 = <b>9</b>.",
    },
    {
        "number": 4,
        "topic": "Кратчайший путь",
        "question": "Дороги между пунктами: A–B = 4, A–C = 9, B–C = 3, B–D = 6, C–D = 2, C–E = 5, D–E = 1. Найдите длину кратчайшего пути из A в E, проходящего через пункт C.",
        "answer": "10",
        "explanation": "Кратчайший путь от A до C: A–B–C = 4 + 3 = 7. От C до E: C–D–E = 2 + 1 = 3. Итого: 7 + 3 = <b>10</b>.",
    },
    {
        "number": 4,
        "topic": "Кратчайший путь",
        "question": "Дороги между пунктами: A–B = 5, A–D = 12, B–C = 4, B–D = 6, C–D = 1, C–E = 7, D–E = 3. Найдите длину кратчайшего пути из A в E.",
        "answer": "13",
        "explanation": "Сравним маршруты: A–D–E = 15; A–B–D–E = 14; A–B–C–D–E = 5 + 4 + 1 + 3 = <b>13</b>.",
    },

    # --- ЗАДАНИЕ 6 ---
    {
        "number": 6,
        "topic": "Условный оператор",
        "question": "Программа печатает YES, если <code>s &gt; 10 or t &gt; 10</code>, иначе NO. Было 5 запусков: (1, 2), (11, 2), (1, 12), (11, 12), (-11, -12). Сколько раз напечаталось YES?",
        "answer": "3",
        "explanation": "Подходят пары, где хотя бы одно число &gt; 10: (11,2), (1,12), (11,12). Итого <b>3</b> раза.",
    },
    {
        "number": 6,
        "topic": "Условный оператор",
        "question": "Программа печатает YES, если <code>s &gt; 5 and t &gt; 5</code>, иначе NO. Было 6 запусков: (6, 4), (7, 8), (5, 9), (10, 10), (3, 12), (8, 6). Сколько раз напечаталось NO?",
        "answer": "3",
        "explanation": "YES выведется только когда ОБА числа &gt; 5: это (7,8), (10,10), (8,6) — 3 раза. Значит NO выведется 6 - 3 = <b>3</b> раза.",
    },
    {
        "number": 6,
        "topic": "Условный оператор",
        "question": "Программа печатает YES, если <code>s &gt;= 8 or t &lt; 4</code>, иначе NO. Было 6 запусков: (8, 5), (7, 4), (2, 3), (9, 1), (6, 4), (8, 4). Сколько раз напечаталось YES?",
        "answer": "4",
        "explanation": "Условие истинно для пар (8,5), (2,3), (9,1) и (8,4). Итого <b>4</b> раза.",
    },

    # --- ЗАДАНИЕ 7 ---
    {
        "number": 7,
        "topic": "URL-адрес",
        "question": "Доступ к файлу <code>rus.doc</code> на сервере <code>obr.org</code> осуществляется по протоколу <code>https</code>. Запишите полный адрес файла в сети.",
        "answer": "https://obr.org",
        "explanation": "Собираем по шаблону протокол://сервер/файл: <b>https://obr.org</b>.",
    },
    {
        "number": 7,
        "topic": "URL-адрес",
        "question": "Доступ к файлу <code>box.png</code>, находящемуся на сервере <code>home.ru</code> в каталоге <code>photo</code>, осуществляется по протоколу <code>ftp</code>. Запишите полный адрес файла.",
        "answer": "ftp://home.ru/photo/box.png",
        "explanation": "Шаблон протокол://сервер/каталог/файл: <b>ftp://home.ru/photo/box.png</b>.",
    },
    {
        "number": 7,
        "topic": "URL-адрес",
        "question": "Доступ к файлу <code>oge.pdf</code>, находящемуся на сервере <code>fipi.org</code> в каталоге <code>inf</code>, осуществляется по протоколу <code>http</code>. Запишите полный адрес файла.",
        "answer": "http://fipi.org",
        "explanation": "Шаблон протокол://сервер/каталог/файл: <b>http://fipi.org</b>.",
    },

    # --- ЗАДАНИЕ 9 ---
    {
        "number": 9,
        "topic": "Графы",
        "question": "Сколько существует различных путей из города А в город Г, если есть дороги: А→Б, А→В, Б→В, Б→Г, В→Г?",
        "answer": "3",
        "explanation": "N(А)=1, N(Б)=1, N(В)=N(А)+N(Б)=2, N(Г)=N(Б)+N(В)=1+2 = <b>3</b>.",
    },
    {
        "number": 9,
        "topic": "Графы",
        "question": "Сколько путей из города А в город Д, если есть дороги: А→Б, А→В, А→Г, Б→Д, В→Б, В→Д, Г→В, Г→Д?",
        "answer": "6",
        "explanation": "N(А)=1, N(Г)=1, N(В)=А+Г=2, N(Б)=А+В=3, N(Д)=Б+В+Г=3+2+1 = 6.",
    },
    {
        "number": 9,
        "topic": "Графы",
        "question": "Дороги: А→Б, А→В, Б→Г, Б→Д, В→Б, В→Д, Г→Е, Д→Г, Д→Е. Сколько путей из А в Е проходят через город В?",
        "answer": "5",
        "explanation": "Убираем дорогу А→Б (идёт мимо В). Считаем: А=1, В=1, Б=1, Д=В+Б=2, Г=Б+Д=3, Е=Г+Д=3+2 = 5.",
    },
]
def generate_dynamic_task(task_num: int):
    # --- ГЕНЕРАТОР №1 (Объём текста) ---
    if task_num == 1:
        bits = random.choice([8, 16, 32])
        byte_per_char = bits // 8
        words = ["ель", "липа", "осина", "берёза", "рябина", "орешник", "боярышник"]
        chosen = random.choice(words)
        diff_bytes = (len(chosen) + 2) * byte_per_char
        return {
            "number": 1,
            "topic": "Объём текста (генератор)",
            "question": (
                f"В одной из кодировок каждый символ кодируется <b>{bits} битами</b>. "
                f"Ученик вычеркнул из списка <i>«{', '.join(words).capitalize()} — деревья»</i> "
                f"одно название, а также ставшие лишними запятую и пробел. Размер нового предложения "
                f"оказался на <b>{diff_bytes} байт</b> меньше исходного. Напишите вычеркнутое слово."
            ),
            "answer": chosen,
            "explanation": (
                f"1. 1 символ = {bits} бит = {byte_per_char} байт.\n"
                f"2. Удалили {diff_bytes} / {byte_per_char} = {len(chosen) + 2} символов.\n"
                f"3. Вычитаем 2 символа (запятая и пробел) = {len(chosen)} букв. Это слово <b>{chosen}</b>."
            ),
        }

# --- ГЕНЕРАТОР №3 (Логика) ---
    if task_num == 3:
        find_min = random.choice([True, False])
        n = random.randint(8, 35)
        is_strict = random.choice([True, False])
        use_neg1 = random.choice([True, False])

        if find_min:
            word = "наименьшее"
            if is_strict:
                # Реальное условие: x > n
                cond1 = f"НЕ (x &lt;= {n})" if use_neg1 else f"(x &gt; {n})"
                sign_desc = f"x &gt; {n}"
                start_x = n + 1
            else:
                # Реальное условие: x >= n
                cond1 = f"НЕ (x &lt; {n})" if use_neg1 else f"(x &gt;= {n})"
                sign_desc = f"x &gt;= {n}"
                start_x = n
            step = 1
        else:
            word = "наибольшее"
            if is_strict:
                # Реальное условие: x < n
                cond1 = f"НЕ (x &gt;= {n})" if use_neg1 else f"(x &lt; {n})"
                sign_desc = f"x &lt; {n}"
                start_x = n - 1
            else:
                # Реальное условие: x <= n
                cond1 = f"НЕ (x &gt; {n})" if use_neg1 else f"(x &lt;= {n})"
                sign_desc = f"x &lt;= {n}"
                start_x = n
            step = -1

        # Второе условие
        want_even = random.choice([True, False])
        use_neg2 = random.choice([True, False])
        target_parity = "чётное" if want_even else "нечётное"

        if use_neg2:
            shown_parity = "нечётное" if want_even else "чётное"
            cond2 = f"НЕ (x {shown_parity})"
        else:
            cond2 = f"(x {target_parity})"

        # Случайно меняем части выражения местами
        parts = [cond1, cond2]
        random.shuffle(parts)
        expr = f"{parts[0]} И {parts[1]}"

        # Вычисляем ответ
        x = start_x
        while (x % 2 == 0) != want_even:
            x += step

        return {
            "number": 3,
            "topic": "Логика (генератор)",
            "question": (
                f"Напишите <b>{word}</b> натуральное число <b>x</b>, для которого истинно высказывание:\n"
                f"<code>{expr}</code>"
            ),
            "answer": str(x),
            "explanation": (
                f"1. Приводим выражение к виду без отрицаний: <code>({sign_desc}) И (x {target_parity})</code>.\n"
                f"2. Подходящее {word} натуральное число — <b>{x}</b>."
            ),
        }

# --- ГЕНЕРАТОР №5 (Исполнитель) ---
    if task_num == 5:
        start = random.randint(2, 7)
        add_val = random.choice([1, 2, 3])
        b = random.randint(3, 9)
        res = (start + add_val + add_val) * b + add_val + add_val
        return {
            "number": 5,
            "topic": "Исполнитель (генератор)",
            "question": (
                f"У исполнителя две команды: <b>1. прибавь {add_val}</b>, <b>2. умножь на b</b> (b ≥ 2). "
                f"Программа <code>11211</code> переводит число <b>{start}</b> в число <b>{res}</b>. Найдите b."
            ),
            "answer": str(b),
            "explanation": (
                f"1. После двух команд «1»: {start} + {add_val} + {add_val} = {start + 2 * add_val}.\n"
                f"2. Умножаем на b и дважды прибавляем {add_val}: "
                f"{start + 2 * add_val}·b + {2 * add_val} = {res} → b = <b>{b}</b>."
            ),
        }

# --- ГЕНЕРАТОР №8 (Поисковые запросы) ---
    if task_num == 8:
        n_and = random.randint(20, 120)
        n_a = random.randint(150, 450)
        n_b = random.randint(150, 450)
        n_or = n_a + n_b - n_and
        return {
            "number": 8,
            "topic": "Поисковые запросы (генератор)",
            "question": (
                f"В таблице приведены запросы и количество найденных страниц (в тысячах):\n"
                f"<code>Солнце | Луна = {n_or}</code>\n"
                f"<code>Солнце = {n_a}</code>\n"
                f"<code>Солнце &amp; Луна = {n_and}</code>\n\n"
                f"Сколько страниц (в тысячах) будет найдено по запросу <code>Луна</code>?"
            ),
            "answer": str(n_b),
            "explanation": f"N(Луна) = N(Солнце | Луна) - N(Солнце) + N(Солнце &amp; Луна) = {n_or} - {n_a} + {n_and} = <b>{n_b}</b>.",
        }

 # --- ГЕНЕРАТОР №10 (Системы счисления) ---
    if task_num == 10:
        base = random.choice([2, 8, 16])
        val = random.randint(25, 120)
        if base == 2:
            num_str = bin(val)[2:] + "₂"
        elif base == 8:
            num_str = oct(val)[2:] + "₈"
        else:
            num_str = hex(val)[2:].upper() + "₁₆"
        return {
            "number": 10,
            "topic": "Системы счисления (генератор)",
            "question": f"Переведите число <code>{num_str}</code> в десятичную систему счисления.",
            "answer": str(val),
            "explanation": f"Переводим из {base}-й системы счисления по разрядам справа налево и получаем <b>{val}</b>.",
        }

    return None



class QuizState(StatesGroup):
    waiting_for_answer = State()


def get_main_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📖 Теория по темам"), KeyboardButton(text="📝 Выбрать номер (1–10)")],
            [KeyboardButton(text="🎯 Случайное задание"), KeyboardButton(text="📊 Моя статистика")],
        ],
        resize_keyboard=True,
    )


def get_numbers_keyboard(prefix: str):
    buttons = []
    row = []
    for num in range(1, 11):
        row.append(InlineKeyboardButton(text=f"№ {num}", callback_data=f"{prefix}_{num}"))
        if len(row) == 5:
            buttons.append(row)
            row = []
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_task_keyboard(task_num: int):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💡 Показать решение", callback_data="show_solution")],
            [
                InlineKeyboardButton(text=f"📖 Теория к №{task_num}", callback_data=f"theory_{task_num}"),
                InlineKeyboardButton(text="➡️ Случайное", callback_data="random_task"),
            ],
        ]
    )


@dp.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        f"Привет, {message.from_user.first_name}! 👋\n"
        "Я тренажёр по <b>1-й части ОГЭ по информатике (задания №1–10)</b>.\n\n"
        "Сначала изучи <b>Теорию по темам</b> или сразу переходи к решению задач:",
        reply_markup=get_main_keyboard(),
        parse_mode="HTML",
    )


async def send_task(target, state: FSMContext, task_num: int = None):
    chosen_num = task_num if task_num else random.randint(1, 10)
    task = generate_dynamic_task(chosen_num)
    if not task:
        pool = [t for t in TASKS if t["number"] == chosen_num]
        task = random.choice(pool)

    await state.update_data(current_task=task)
    await state.set_state(QuizState.waiting_for_answer)

    text = (
        f"📌 <b>Задание №{task['number']}</b> ({task['topic']})\n\n"
        f"{task['question']}\n\n"
        "✍️ <i>Напиши ответ в чат:</i>"
    )
    msg = target.message if isinstance(target, types.CallbackQuery) else target
    await msg.answer(text, reply_markup=get_task_keyboard(task["number"]), parse_mode="HTML")


@dp.message(F.text == "🎯 Случайное задание")
async def btn_random(message: types.Message, state: FSMContext):
    await send_task(message, state)


@dp.message(F.text == "📝 Выбрать номер (1–10)")
async def btn_choose_task(message: types.Message):
    await message.answer("Выбери номер задания для тренировки:", reply_markup=get_numbers_keyboard("task"))


@dp.message(F.text == "📖 Теория по темам")
async def btn_theory(message: types.Message):
    await message.answer("Выбери номер задания, чтобы открыть теорию:", reply_markup=get_numbers_keyboard("theory"))


@dp.callback_query(F.data.startswith("theory_"))
async def cb_theory(call: types.CallbackQuery):
    num = int(call.data.split("_")[1])
    item = THEORY[num]
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=f"🎯 Решить задание №{num}", callback_data=f"task_{num}")]]
    )
    await call.message.answer(f"📖 <b>{item['title']}</b>\n\n{item['text']}", reply_markup=kb, parse_mode="HTML")
    await call.answer()


@dp.callback_query(F.data.startswith("task_"))
async def cb_specific_task(call: types.CallbackQuery, state: FSMContext):
    num = int(call.data.split("_")[1])
    await call.answer()
    await send_task(call, state, task_num=num)


@dp.callback_query(F.data == "random_task")
async def cb_random_task(call: types.CallbackQuery, state: FSMContext):
    await call.answer()
    await send_task(call, state)


@dp.callback_query(F.data == "show_solution")
async def cb_solution(call: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    task = data.get("current_task")
    if task:
        update_user_stat(call.from_user, is_correct=False)
        await call.message.answer(
            f"💡 <b>Разбор задания №{task['number']}:</b>\n{task['explanation']}\n\n"
            f"✅ <b>Ответ:</b> <code>{task['answer']}</code>",
            parse_mode="HTML",
        )
        await state.clear()
    await call.answer()


@dp.message(F.text == "📊 Моя статистика")
async def btn_stats(message: types.Message):
    uid = str(message.from_user.id)
    stats = user_stats.get(uid, {"solved": 0, "correct": 0})
    solved, correct = stats["solved"], stats["correct"]
    percent = round(correct / solved * 100) if solved else 0
    await message.answer(
        f"📊 <b>Твоя статистика:</b>\n"
        f"• Всего попыток: <b>{solved}</b>\n"
        f"• Верных ответов: <b>{correct}</b>\n"
        f"• Точность: <b>{percent}%</b>",
        parse_mode="HTML",
    )


@dp.message(QuizState.waiting_for_answer)
async def check_answer(message: types.Message, state: FSMContext):
    data = await state.get_data()
    task = data.get("current_task")

    user_ans = message.text.strip().lower().replace(",", ".")
    right_ans = task["answer"].strip().lower()

    if user_ans == right_ans:
        update_user_stat(message.from_user, is_correct=True)
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text=f"🔄 Ещё №{task['number']}", callback_data=f"task_{task['number']}"),
                    InlineKeyboardButton(text="➡️ Следующее", callback_data="random_task"),
                ]
            ]
        )
        await message.answer(
            f"🎉 <b>Верно!</b>\n\n💡 <b>Разбор:</b>\n{task['explanation']}",
            reply_markup=kb,
            parse_mode="HTML",
        )
        await state.clear()
    else:
        update_user_stat(message.from_user, is_correct=False)
        await message.answer(
            "❌ <b>Неверно.</b> Попробуй ещё раз, посмотри теорию или нажми «Показать решение».",
            parse_mode="HTML",
        )


async def main():
    print("Бот запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
