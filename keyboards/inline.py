from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder


def get_main_menu() -> InlineKeyboardMarkup:
    """Главное меню"""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="📝 Задачи", callback_data="menu_tasks"),
        InlineKeyboardButton(text="⏰ Напоминания", callback_data="menu_reminders")
    )
    builder.row(
        InlineKeyboardButton(text="💬 Чат с GPT", callback_data="menu_chat")
    )
    
    return builder.as_markup()


def get_tasks_menu() -> InlineKeyboardMarkup:
    """Меню задач"""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="➕ Добавить задачу", callback_data="task_add")
    )
    builder.row(
        InlineKeyboardButton(text="📋 Мои задачи", callback_data="task_list")
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="menu_main")
    )
    
    return builder.as_markup()


def get_reminders_menu() -> InlineKeyboardMarkup:
    """Меню напоминаний"""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="➕ Добавить напоминание", callback_data="reminder_add")
    )
    builder.row(
        InlineKeyboardButton(text="📋 Мои напоминания", callback_data="reminder_list")
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="menu_main")
    )
    
    return builder.as_markup()


def get_task_actions(task_id: int) -> InlineKeyboardMarkup:
    """Действия с задачей"""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="✅ Выполнено", callback_data=f"task_done_{task_id}"),
        InlineKeyboardButton(text="🗑 Удалить", callback_data=f"task_delete_{task_id}")
    )
    
    return builder.as_markup()


def get_reminder_actions(reminder_id: int) -> InlineKeyboardMarkup:
    """Действия с напоминанием"""
    builder = InlineKeyboardBuilder()
    
    builder.row(
        InlineKeyboardButton(text="🗑 Удалить", callback_data=f"reminder_delete_{reminder_id}")
    )
    
    return builder.as_markup()


def get_back_button(callback_data: str = "menu_main") -> InlineKeyboardMarkup:
    """Кнопка назад"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data=callback_data)
    )
    return builder.as_markup()


def get_cancel_button() -> InlineKeyboardMarkup:
    """Кнопка отмены"""
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")
    )
    return builder.as_markup()