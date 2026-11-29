from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def get_main_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📖 Теория по темам"), KeyboardButton(text="📝 Выбрать номер (1–10)")],
            [KeyboardButton(text="🎯 Случайное задание"), KeyboardButton(text="📊 Моя статистика")],
        ],
        resize_keyboard=True,
    )
