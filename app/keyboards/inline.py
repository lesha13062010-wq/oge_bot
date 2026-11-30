from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_numbers_keyboard(prefix: str):
    buttons = []
    row = []
    for num in range(1, 11):
        row.append(InlineKeyboardButton(text=f"№ {num}", callback_data=f"{prefix}_{num}"))
        if len(row) == 5:
            buttons.append(row)
            row = []
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_task_keyboard(task_num: int, task_id: str):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💡 Показать решение", callback_data=f"show_solution_{task_id}")],
            [
                InlineKeyboardButton(text=f"📖 Теория к №{task_num}", callback_data=f"theory_{task_num}"),
                InlineKeyboardButton(text="➡️ Случайное", callback_data="random_task"),
            ],
        ]
    )


def get_theory_task_keyboard(num: int):
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=f"🎯 Решить задание №{num}", callback_data=f"task_{num}")]]
    )


def get_next_task_keyboard(task_num: int):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=f"🔄 Ещё №{task_num}", callback_data=f"task_{task_num}"),
                InlineKeyboardButton(text="➡️ Следующее", callback_data="random_task"),
            ]
        ]
    )
