from aiogram import F, Router, types
from aiogram.fsm.context import FSMContext

from app.data.theory import THEORY
from app.handlers.quiz import send_task
from app.keyboards.inline import get_theory_task_keyboard
from app.services.stats import update_user_stat

router = Router()


@router.callback_query(F.data.startswith("theory_"))
async def cb_theory(call: types.CallbackQuery):
    num = int(call.data.split("_")[1])
    item = THEORY[num]
    kb = get_theory_task_keyboard(num)
    await call.message.answer(f"📖 <b>{item['title']}</b>\n\n{item['text']}", reply_markup=kb, parse_mode="HTML")
    await call.answer()


@router.callback_query(F.data.startswith("task_"))
async def cb_specific_task(call: types.CallbackQuery, state: FSMContext):
    num = int(call.data.split("_")[1])
    await call.answer()
    await send_task(call, state, task_num=num)


@router.callback_query(F.data == "random_task")
async def cb_random_task(call: types.CallbackQuery, state: FSMContext):
    await call.answer()
    await send_task(call, state)


@router.callback_query(F.data.startswith("show_solution"))
async def cb_solution(call: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    task = data.get("current_task")
    button_id = call.data.removeprefix("show_solution_")
    if not task or button_id != data.get("task_id"):
        await call.answer("Это задание уже неактуально, возьми новое.", show_alert=True)
        return

    update_user_stat(call.from_user, is_correct=False)
    await call.message.answer(
        f"💡 <b>Разбор задания №{task['number']}:</b>\n{task['explanation']}\n\n"
        f"✅ <b>Ответ:</b> <code>{task['answer']}</code>",
        parse_mode="HTML",
    )
    await state.clear()
    await call.answer()
