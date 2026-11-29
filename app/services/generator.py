import random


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
