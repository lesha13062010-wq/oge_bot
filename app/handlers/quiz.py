import random
from aiogram import Router, types
from aiogram.fsm.context import FSMContext

from app.data.tasks import TASKS
from app.keyboards.inline import get_next_task_keyboard, get_task_keyboard
from app.services.generator import generate_dynamic_task
from app.services.stats import update_user_stat
from app.states import QuizState

router = Router()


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


@router.message(QuizState.waiting_for_answer)
async def check_answer(message: types.Message, state: FSMContext):
    data = await state.get_data()
    task = data.get("current_task")

    user_ans = message.text.strip().lower().replace(",", ".")
    right_ans = task["answer"].strip().lower()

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
