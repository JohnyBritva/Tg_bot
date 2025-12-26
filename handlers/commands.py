from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from bot import user_history
from keyboards.inline import get_main_menu, get_tasks_menu, get_reminders_menu

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        f"Привет, {message.from_user.first_name}! 👋\n\n"
        f"Я твой персональный ассистент. Вот что я умею:\n\n"
        f"📝 <b>Задачи</b> — записывай и отслеживай дела\n"
        f"⏰ <b>Напоминания</b> — не забуду напомнить\n"
        f"💬 <b>Чат с GPT</b> — отвечу на любые вопросы\n"
        f"🎤 <b>Голосовые</b> — понимаю голосовые сообщения\n\n"
        f"Выбери раздел:",
        parse_mode="HTML",
        reply_markup=get_main_menu()
    )


@router.message(Command("menu"))
async def cmd_menu(message: Message):
    await message.answer(
        "📱 <b>Главное меню</b>\n\nВыбери раздел:",
        parse_mode="HTML",
        reply_markup=get_main_menu()
    )


@router.message(Command("clear"))
async def cmd_clear(message: Message):
    user_id = message.from_user.id
    user_history[user_id] = []
    await message.answer("История диалога очищена! 🧹")


# === CALLBACK HANDLERS ===

@router.callback_query(F.data == "menu_main")
async def callback_main_menu(callback: CallbackQuery):
    await callback.message.edit_text(
        "📱 <b>Главное меню</b>\n\nВыбери раздел:",
        parse_mode="HTML",
        reply_markup=get_main_menu()
    )


@router.callback_query(F.data == "menu_tasks")
async def callback_tasks_menu(callback: CallbackQuery):
    await callback.message.edit_text(
        "📝 <b>Задачи</b>\n\nЧто хочешь сделать?",
        parse_mode="HTML",
        reply_markup=get_tasks_menu()
    )


@router.callback_query(F.data == "menu_reminders")
async def callback_reminders_menu(callback: CallbackQuery):
    await callback.message.edit_text(
        "⏰ <b>Напоминания</b>\n\nЧто хочешь сделать?",
        parse_mode="HTML",
        reply_markup=get_reminders_menu()
    )


@router.callback_query(F.data == "menu_chat")
async def callback_chat(callback: CallbackQuery):
    await callback.message.edit_text(
        "💬 <b>Режим чата с GPT</b>\n\n"
        "Просто напиши мне любое сообщение, и я отвечу!\n\n"
        "Для возврата в меню: /menu",
        parse_mode="HTML"
    )


@router.callback_query(F.data == "cancel")
async def callback_cancel(callback: CallbackQuery):
    await callback.message.edit_text(
        "❌ Действие отменено",
        reply_markup=get_main_menu()
    )