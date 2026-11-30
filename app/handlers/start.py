import html

from aiogram import Router, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext

from app.keyboards.reply import get_main_keyboard

router = Router()


@router.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        f"Йоу, {html.escape(message.from_user.first_name)}! 🔥👋\n"
        "Я твой карманный тренажёр по <b>1-й части ОГЭ по информатике (№1–10)</b> 💻⚡\n\n"
        "Помогу затащить экзамен на изи без духоты и паники 😎🚀\n"
        "Залетай в <b>📖 Теорию по темам</b>, чтобы освежить базу, или сразу жми на задачки и фарми баллы 🎯✨:",
        reply_markup=get_main_keyboard(),
        parse_mode="HTML",
    )
