from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database import db
from keyboards.inline import get_tasks_menu, get_task_actions, get_cancel_button, get_back_button

router = Router()


class TaskStates(StatesGroup):
    waiting_for_task_text = State()


@router.callback_query(F.data == "task_add")
async def callback_task_add(callback: CallbackQuery, state: FSMContext):
    await state.set_state(TaskStates.waiting_for_task_text)
    await callback.message.edit_text(
        "📝 <b>Новая задача</b>\n\nНапиши текст задачи:",
        parse_mode="HTML",
        reply_markup=get_cancel_button()
    )


@router.message(TaskStates.waiting_for_task_text)
async def process_task_text(message: Message, state: FSMContext):
    task_text = message.text
    user_id = message.from_user.id
    
    task_id = await db.add_task(user_id, task_text)
    
    await state.clear()
    await message.answer(
        f"✅ Задача добавлена!\n\n"
        f"📝 {task_text}",
        reply_markup=get_tasks_menu()
    )


@router.callback_query(F.data == "task_list")
async def callback_task_list(callback: CallbackQuery):
    user_id = callback.from_user.id
    tasks = await db.get_tasks(user_id)
    
    if not tasks:
        await callback.message.edit_text(
            "📋 <b>Мои задачи</b>\n\n"
            "У тебя пока нет задач. Добавь первую!",
            parse_mode="HTML",
            reply_markup=get_tasks_menu()
        )
        return
    
    await callback.message.edit_text(
        "📋 <b>Мои задачи</b>\n\n"
        "Выбери задачу для действий:",
        parse_mode="HTML"
    )
    
    for task in tasks:
        await callback.message.answer(
            f"📌 {task['text']}",
            reply_markup=get_task_actions(task['id'])
        )


@router.callback_query(F.data.startswith("task_done_"))
async def callback_task_done(callback: CallbackQuery):
    task_id = int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    
    success = await db.complete_task(task_id, user_id)
    
    if success:
        await callback.message.edit_text("✅ Задача выполнена!")
    else:
        await callback.message.edit_text("❌ Ошибка")


@router.callback_query(F.data.startswith("task_delete_"))
async def callback_task_delete(callback: CallbackQuery):
    task_id = int(callback.data.split("_")[2])
    user_id = callback.from_user.id
    
    success = await db.delete_task(task_id, user_id)
    
    if success:
        await callback.message.edit_text("🗑 Задача удалена!")
    else:
        await callback.message.edit_text("❌ Ошибка")