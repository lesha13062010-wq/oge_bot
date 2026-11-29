from aiogram import Router, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext

from app.keyboards.reply import get_main_keyboard

router = Router()


@router.message(CommandStart())
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        f"Привет, {message.from_user.first_name}! 👋\n"
        "Я тренажёр по <b>1-й части ОГЭ по информатике (задания №1–10)</b>.\n\n"
        "Сначала изучи <b>Теорию по темам</b> или сразу переходи к решению задач:",
        reply_markup=get_main_keyboard(),
        parse_mode="HTML",
    )
