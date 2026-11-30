import random
import uuid
from aiogram import F, Router, types
from aiogram.fsm.context import FSMContext

from app.keyboards.inline import get_next_task_keyboard, get_task_keyboard
from app.services.generator import generate_dynamic_task
from app.services.stats import update_user_stat
from app.states import QuizState

router = Router()


def normalize(text: str) -> str:
    return text.strip().lower().replace(",", ".").replace("ё", "е")


async def send_task(target, state: FSMContext, task_num: int = None):
    chosen_num = task_num if task_num else random.randint(1, 10)
    task = generate_dynamic_task(chosen_num)

    # у каждого задания свой номер, чтобы старая кнопка «Показать решение» не сработала на новом
    task_id = uuid.uuid4().hex[:8]
    await state.update_data(current_task=task, task_id=task_id)
    await state.set_state(QuizState.waiting_for_answer)

    text = (
        f"📌 <b>Задание №{task['number']}</b> ({task['topic']})\n\n"
        f"{task['question']}\n\n"
        "✍️ <i>Напиши ответ в чат:</i>"
    )
    msg = target.message if isinstance(target, types.CallbackQuery) else target
    await msg.answer(text, reply_markup=get_task_keyboard(task["number"], task_id), parse_mode="HTML")


@router.message(QuizState.waiting_for_answer, F.text)
async def check_answer(message: types.Message, state: FSMContext):
    data = await state.get_data()
    task = data.get("current_task")
    if not task:
        await state.clear()
        await message.answer("Задание не найдено, выбери новое в меню.")
        return

    user_ans = normalize(message.text)
    right_ans = normalize(task["answer"])

    if user_ans == right_ans:
        update_user_stat(message.from_user, is_correct=True)
        kb = get_next_task_keyboard(task["number"])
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


@router.message(QuizState.waiting_for_answer)
async def not_text_answer(message: types.Message):
    await message.answer("Ответ нужно написать текстом 🙂")
