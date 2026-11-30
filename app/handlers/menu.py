from aiogram import F, Router, types
from aiogram.fsm.context import FSMContext

from app.handlers.quiz import send_task
from app.keyboards.inline import get_numbers_keyboard
from app.services.stats import user_stats

router = Router()


@router.message(F.text == "🎯 Случайное задание")
async def btn_random(message: types.Message, state: FSMContext):
    await send_task(message, state)


@router.message(F.text == "📝 Выбрать номер (1–10)")
async def btn_choose_task(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Выбери номер задания для тренировки:", reply_markup=get_numbers_keyboard("task"))


@router.message(F.text == "📖 Теория по темам")
async def btn_theory(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Выбери номер задания, чтобы открыть теорию:", reply_markup=get_numbers_keyboard("theory"))


@router.message(F.text == "📊 Моя статистика")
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
