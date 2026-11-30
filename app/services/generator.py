import random


# --- ГЕНЕРАТОР №1 (Объём текста) ---
def gen_task_1() -> dict:
    bits = random.choice([8, 16, 32])
    byte_per_char = bits // 8
    words = ["ель", "липа", "осина", "берёза", "орешник", "боярышник"]
    chosen = random.choice(words)
    diff_bytes = (len(chosen) + 2) * byte_per_char
    return {
        "number": 1,
        "topic": "Объём текста",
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


# --- ГЕНЕРАТОР №2 (Кодирование и декодирование) ---
_TASK2_WORDS = [
    "облако", "берег", "котик", "ракета", "сосна", "экран",
    "город", "школа", "лимон", "пират", "книга", "арбуз",
    "ветер", "замок", "космос", "мотор", "робот", "факел",
    "парус", "поезд", "катер", "океан", "салют", "лампа",
]

# Наборы префиксных кодов, гарантированно удовлетворяющих условию Фано
_FANO_TREES = [
    ["00", "01", "100", "101", "110", "111"],
    ["000", "001", "01", "10", "110", "111"],
    ["00", "010", "011", "100", "101", "11"],
    ["000", "001", "010", "011", "10", "110", "111"],
]


def gen_task_2() -> dict:
    word = random.choice(_TASK2_WORDS)
    unique_letters = sorted(set(word.upper()))

    # Подбираем дерево Фано с достаточным количеством кодов
    suitable_trees = [t for t in _FANO_TREES if len(t) >= len(unique_letters)]
    codes = random.sample(random.choice(suitable_trees), len(unique_letters))
    code_map = dict(zip(unique_letters, codes))

    encoded = "".join(code_map[ch] for ch in word.upper())
    table_str = ", ".join(f"{letter}={code}" for letter, code in code_map.items())
    steps = " | ".join(f"{code_map[ch]} ({ch})" for ch in word.upper())

    return {
        "number": 2,
        "topic": "Декодирование",
        "question": f"Расшифруйте сообщение <code>{encoded}</code>, если {table_str}.",
        "answer": word,
        "explanation": f"Разбиваем слева направо: {steps} → <b>{word}</b>.",
    }


# --- ГЕНЕРАТОР №3 (Логика) ---
def gen_task_3() -> dict:
    find_min = random.choice([True, False])
    n = random.randint(8, 35)
    is_strict = random.choice([True, False])
    use_neg1 = random.choice([True, False])

    if find_min:
        word = "наименьшее"
        if is_strict:
            cond1 = f"НЕ (x &lt;= {n})" if use_neg1 else f"(x &gt; {n})"
            sign_desc = f"x &gt; {n}"
            start_x = n + 1
        else:
            cond1 = f"НЕ (x &lt; {n})" if use_neg1 else f"(x &gt;= {n})"
            sign_desc = f"x &gt;= {n}"
            start_x = n
        step = 1
    else:
        word = "наибольшее"
        if is_strict:
            cond1 = f"НЕ (x &gt;= {n})" if use_neg1 else f"(x &lt; {n})"
            sign_desc = f"x &lt; {n}"
            start_x = n - 1
        else:
            cond1 = f"НЕ (x &gt; {n})" if use_neg1 else f"(x &lt;= {n})"
            sign_desc = f"x &lt;= {n}"
            start_x = n
        step = -1

    want_even = random.choice([True, False])
    use_neg2 = random.choice([True, False])
    target_parity = "чётное" if want_even else "нечётное"

    if use_neg2:
        shown_parity = "нечётное" if want_even else "чётное"
        cond2 = f"НЕ (x {shown_parity})"
    else:
        cond2 = f"(x {target_parity})"

    parts = [cond1, cond2]
    random.shuffle(parts)
    expr = f"{parts[0]} И {parts[1]}"

    x = start_x
    while (x % 2 == 0) != want_even:
        x += step

    return {
        "number": 3,
        "topic": "Логика",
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


# --- ГЕНЕРАТОР №4 (Кратчайший путь в графе) ---
def _find_all_simple_paths(adj: dict, start: str, end: str) -> list[tuple[list[str], int]]:
    results = []

    def dfs(node: str, path: list[str], total: int):
        if node == end:
            results.append((path[:], total))
            return
        for nxt, weight in adj[node]:
            if nxt not in path:
                path.append(nxt)
                dfs(nxt, path, total + weight)
                path.pop()

    dfs(start, [start], 0)
    return results


def gen_task_4() -> dict:
    nodes = ["A", "B", "C", "D", "E"]
    # Возможные рёбра (без прямого A–E, чтобы задача не была тривиальной)
    all_pairs = [
        ("A", "B"), ("A", "C"), ("A", "D"),
        ("B", "C"), ("B", "D"), ("B", "E"),
        ("C", "D"), ("C", "E"),
        ("D", "E"),
    ]

    while True:
        # Гарантируем связный каркас + случайные дополнительные дороги
        chosen_edges = [("A", "B"), ("B", "C"), ("C", "D"), ("D", "E")]
        extra_pool = [e for e in all_pairs if e not in chosen_edges]
        chosen_edges += random.sample(extra_pool, random.randint(2, 4))
        chosen_edges.sort()

        edges = [(u, v, random.randint(1, 10)) for u, v in chosen_edges]
        adj = {node: [] for node in nodes}
        for u, v, w in edges:
            adj[u].append((v, w))
            adj[v].append((u, w))

        paths = _find_all_simple_paths(adj, "A", "E")
        if len(paths) < 3:
            continue

        use_via = random.choice([True, False])
        if use_via:
            via = random.choice(["B", "C", "D"])
            valid_paths = [(p, d) for p, d in paths if via in p]
            if len(valid_paths) < 2:
                continue
        else:
            via = None
            valid_paths = paths

        valid_paths.sort(key=lambda item: item[1])
        best_path, best_dist = valid_paths[0]
        # Просим, чтобы оптимальный маршрут был длиной хотя бы 2–3 ребра
        if len(best_path) >= 3:
            break

    roads_str = ", ".join(f"{u}–{v} = {w}" for u, v, w in edges)
    if via:
        ask = f"Найдите длину кратчайшего пути из <b>A</b> в <b>E</b>, проходящего через пункт <b>{via}</b>."
    else:
        ask = "Найдите длину кратчайшего пути из <b>A</b> в <b>E</b>."

    # Собираем пошаговую сумму рёбер лучшего пути
    edge_weights = {(u, v): w for u, v, w in edges}
    edge_weights.update({(v, u): w for u, v, w in edges})
    weights_sum = " + ".join(
        str(edge_weights[(best_path[i], best_path[i + 1])])
        for i in range(len(best_path) - 1)
    )
    best_path_str = "–".join(best_path)

    other_examples = [
        f"{'–'.join(p)} = {d}" for p, d in valid_paths[1:3]
    ]
    others_text = f"Другие варианты: {'; '.join(other_examples)}.\n" if other_examples else ""

    return {
        "number": 4,
        "topic": "Кратчайший путь",
        "question": f"Между пунктами построены дороги: {roads_str}. {ask}",
        "answer": str(best_dist),
        "explanation": (
            f"{others_text}"
            f"Кратчайший маршрут: {best_path_str} = {weights_sum} = <b>{best_dist}</b>."
        ),
    }


# --- ГЕНЕРАТОР №5 (Исполнитель) ---
def gen_task_5() -> dict:
    start = random.randint(2, 7)
    add_val = random.choice([1, 2, 3])
    b = random.randint(3, 9)
    res = (start + add_val + add_val) * b + add_val + add_val
    return {
        "number": 5,
        "topic": "Исполнитель",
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


# --- ГЕНЕРАТОР №6 (Условный оператор) ---
_CMP_OPS = [
    (">", "&gt;", lambda x, y: x > y),
    ("<", "&lt;", lambda x, y: x < y),
    (">=", "&gt;=", lambda x, y: x >= y),
    ("<=", "&lt;=", lambda x, y: x <= y),
]


def gen_task_6() -> dict:
    _, sym1_html, fn1 = random.choice(_CMP_OPS)
    _, sym2_html, fn2 = random.choice(_CMP_OPS)
    a = random.randint(3, 12)
    b = random.randint(3, 12)
    logic = random.choice(["and", "or"])
    ask_word = random.choice(["YES", "NO"])

    # Генерируем 7–9 пар, включая граничные значения (как на реальном ОГЭ)
    count_pairs = random.randint(7, 9)
    pairs = [
        (a, b),
        (a + 1, b - 1),
        (a - 1, b + 1),
    ]
    while len(pairs) < count_pairs:
        pairs.append((random.randint(-5, 16), random.randint(-5, 16)))
    random.shuffle(pairs)

    yes_pairs = []
    no_pairs = []
    for s, t in pairs:
        cond = (fn1(s, a) and fn2(t, b)) if logic == "and" else (fn1(s, a) or fn2(t, b))
        if cond:
            yes_pairs.append((s, t))
        else:
            no_pairs.append((s, t))

    answer = len(yes_pairs) if ask_word == "YES" else len(no_pairs)
    pairs_str = ", ".join(f"({s}, {t})" for s, t in pairs)
    yes_str = ", ".join(f"({s}, {t})" for s, t in yes_pairs) if yes_pairs else "нет таких пар"

    if ask_word == "YES":
        explanation = (
            f"Условие истинно (YES) для пар: {yes_str}.\n"
            f"Итого <b>{answer}</b> раз(а)."
        )
    else:
        explanation = (
            f"Условие истинно (YES) для пар: {yes_str} — {len(yes_pairs)} раз(а).\n"
            f"Значит NO напечаталось {count_pairs} - {len(yes_pairs)} = <b>{answer}</b> раз(а)."
        )

    return {
        "number": 6,
        "topic": "Условный оператор",
        "question": (
            f"Программа печатает YES, если <code>s {sym1_html} {a} {logic} t {sym2_html} {b}</code>, иначе NO. "
            f"Было {count_pairs} запусков: {pairs_str}. Сколько раз напечаталось <b>{ask_word}</b>?"
        ),
        "answer": str(answer),
        "explanation": explanation,
    }


# --- ГЕНЕРАТОР №7 (URL-адрес) ---
_PROTOCOLS = ["http", "https", "ftp"]
_SERVERS = [
    ("obr", ".org"), ("fipi", ".org"), ("school", ".ru"),
    ("home", ".ru"), ("inf", ".net"), ("edu", ".ru"), ("exam", ".org"),
]
_CATALOGS = ["inf", "docs", "photo", "oge", "files", "study"]
_FILES = [
    ("rus", ".doc"), ("oge", ".pdf"), ("box", ".png"),
    ("task", ".txt"), ("map", ".jpg"), ("plan", ".docx"), ("code", ".py"),
]


def gen_task_7() -> dict:
    proto = random.choice(_PROTOCOLS)
    srv_name, srv_zone = random.choice(_SERVERS)
    server = srv_name + srv_zone
    file_name, file_ext = random.choice(_FILES)
    filename = file_name + file_ext
    use_catalog = random.choice([True, False])
    catalog = random.choice(_CATALOGS) if use_catalog else None

    if catalog:
        full_url = f"{proto}://{server}/{catalog}/{filename}"
        location_desc = f"находящемуся на сервере <code>{server}</code> в каталоге <code>{catalog}</code>"
    else:
        full_url = f"{proto}://{server}/{filename}"
        location_desc = f"находящемуся на сервере <code>{server}</code>"

    # Два формата: 50% — формат реального ОГЭ (цифры 1–7), 50% — записать полный URL
    oge_digits_mode = random.choice([True, False])

    if oge_digits_mode:
        if catalog:
            fragments = [proto, "://", server, "/", catalog, "/", filename]
        else:
            fragments = [proto, "://", srv_name, srv_zone, "/", file_name, file_ext]

        # Перемешиваем фрагменты и нумеруем от 1 до 7
        # Чтобы избежать дублей вроде двух одинаковых "/", проверяем уникальность:
        # для случая с каталогом объединяем "/" с каталогом/файлом, чтобы все 7 фрагментов были уникальны!
        if catalog:
            fragments = [proto, "://", srv_name, srv_zone, f"/{catalog}", "/", filename]

        indexed = list(enumerate(fragments))
        random.shuffle(indexed)
        pos_to_digit = {orig_idx: str(num) for num, (orig_idx, _) in enumerate(indexed, start=1)}
        answer_digits = "".join(pos_to_digit[i] for i in range(len(fragments)))

        table_lines = "\n".join(
            f"{num}) <code>{frag}</code>"
            for num, (_, frag) in enumerate(indexed, start=1)
        )
        return {
            "number": 7,
            "topic": "URL-адрес",
            "question": (
                f"Доступ к файлу <code>{filename}</code>, {location_desc}, "
                f"осуществляется по протоколу <code>{proto}</code>. "
                f"Фрагменты адреса файла закодированы цифрами от 1 до 7:\n\n"
                f"{table_lines}\n\n"
                f"Запишите последовательность этих цифр, кодирующую адрес файла."
            ),
            "answer": answer_digits,
            "explanation": (
                f"Полный адрес: <code>{full_url}</code>.\n"
                f"Собираем цифры по порядку фрагментов → <b>{answer_digits}</b>."
            ),
        }

    return {
        "number": 7,
        "topic": "URL-адрес",
        "question": (
            f"Доступ к файлу <code>{filename}</code>, {location_desc}, "
            f"осуществляется по протоколу <code>{proto}</code>. Запишите полный адрес файла в сети."
        ),
        "answer": full_url,
        "explanation": f"Собираем по схеме протокол://сервер/(каталог/)файл: <b>{full_url}</b>.",
    }


# --- ГЕНЕРАТОР №8 (Поисковые запросы) ---
def gen_task_8() -> dict:
    n_and = random.randint(20, 120)
    n_a = random.randint(150, 450)
    n_b = random.randint(150, 450)
    n_or = n_a + n_b - n_and
    return {
        "number": 8,
        "topic": "Поисковые запросы",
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


# --- ГЕНЕРАТОР №9 (Подсчёт путей в ориентированном графе) ---
def _count_dag_paths(nodes: list[str], edges: list[tuple[str, str]], start_idx: int = 0) -> dict[str, int]:
    incoming = {node: [] for node in nodes}
    for u, v in edges:
        incoming[v].append(u)

    dp = {node: 0 for node in nodes}
    dp[nodes[start_idx]] = 1
    for i in range(start_idx + 1, len(nodes)):
        node = nodes[i]
        dp[node] = sum(dp[prev] for prev in incoming[node])
    return dp


def gen_task_9() -> dict:
    nodes = ["А", "Б", "В", "Г", "Д", "Е"]
    n = len(nodes)

    while True:
        edge_set = set()
        # Гарантируем путь вперёд из каждой вершины (кроме последней) и вход в каждую (кроме первой)
        for i in range(n - 1):
            nxt = random.randint(i + 1, min(i + 2, n - 1))
            edge_set.add((nodes[i], nodes[nxt]))
        for j in range(1, n):
            if not any(v == nodes[j] for _, v in edge_set):
                prev = random.randint(max(0, j - 2), j - 1)
                edge_set.add((nodes[prev], nodes[j]))

        # Добавляем ещё несколько направленных дорог вперёд
        all_forward = [(nodes[i], nodes[j]) for i in range(n) for j in range(i + 1, min(i + 4, n))]
        extra_pool = [e for e in all_forward if e not in edge_set]
        edge_set.update(random.sample(extra_pool, min(len(extra_pool), random.randint(3, 5))))

        edges = sorted(edge_set, key=lambda e: (nodes.index(e[0]), nodes.index(e[1])))

        use_via = random.choice([True, False])
        if use_via:
            via = random.choice(["В", "Г"])
            via_idx = nodes.index(via)
            # Оставляем только дороги, которые не перепрыгивают через обязательную вершину
            filtered_edges = [
                (u, v) for u, v in edges
                if not (nodes.index(u) < via_idx < nodes.index(v))
            ]
            # Также отсекаем вершины после via, в которые можно попасть минуя via (т.е. рёбра u->v, где u < via < v уже убраны,
            # но проверим, что из А до via есть пути и от via до Е есть пути)
            dp_to_via = _count_dag_paths(nodes[: via_idx + 1], [(u, v) for u, v in filtered_edges if nodes.index(v) <= via_idx])
            if dp_to_via[via] == 0:
                continue

            # Считаем веса для объяснения, обнуляя все вершины до via, не ведущие в via
            dp = {node: 0 for node in nodes}
            for node in nodes[: via_idx + 1]:
                dp[node] = dp_to_via[node]
            # Для вершин после via считаем только вклад от via и вершин >= via_idx
            for i in range(via_idx + 1, n):
                node = nodes[i]
                dp[node] = sum(dp[u] for u, v in filtered_edges if v == node and nodes.index(u) >= via_idx)

            total = dp["Е"]
            if 2 <= total <= 20:
                break
        else:
            via = None
            dp = _count_dag_paths(nodes, edges)
            total = dp["Е"]
            if 3 <= total <= 20:
                break

    roads_str = ", ".join(f"{u}→{v}" for u, v in edges)
    if via:
        ask = f"Сколько существует различных путей из города <b>А</b> в город <b>Е</b>, проходящих через город <b>{via}</b>?"
        note = f"Учитываем только пути через город {via}. "
    else:
        ask = "Сколько существует различных путей из города <b>А</b> в город <b>Е</b>?"
        note = ""

    steps_str = ", ".join(f"N({node})={dp[node]}" for node in nodes)
    return {
        "number": 9,
        "topic": "Графы",
        "question": f"Есть дороги: {roads_str}. {ask}",
        "answer": str(total),
        "explanation": f"{note}Считаем веса вершин по порядку: {steps_str}. Итого: <b>{total}</b>.",
    }


# --- ГЕНЕРАТОР №10 (Системы счисления) ---
def gen_task_10() -> dict:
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
        "topic": "Системы счисления",
        "question": f"Переведите число <code>{num_str}</code> в десятичную систему счисления.",
        "answer": str(val),
        "explanation": f"Переводим из {base}-й системы счисления по разрядам справа налево и получаем <b>{val}</b>.",
    }


GENERATORS = {
    1: gen_task_1,
    2: gen_task_2,
    3: gen_task_3,
    4: gen_task_4,
    5: gen_task_5,
    6: gen_task_6,
    7: gen_task_7,
    8: gen_task_8,
    9: gen_task_9,
    10: gen_task_10,
}


def generate_dynamic_task(task_num: int):
    gen = GENERATORS.get(task_num)
    return gen() if gen else None
