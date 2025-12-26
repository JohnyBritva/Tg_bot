from aiogram import Router, F
from aiogram.types import Message
from bot import bot, user_history
from services.openai_service import get_chat_response

router = Router()


@router.message(F.text)
async def handle_text(message: Message):
    user_id = message.from_user.id
    user_text = message.text

    # Показываем что бот "печатает"
    await bot.send_chat_action(message.chat.id, "typing")

    # Инициализируем историю
    if user_id not in user_history:
        user_history[user_id] = []

    # Добавляем сообщение в историю
    user_history[user_id].append({
        "role": "user",
        "content": user_text
    })

    # Ограничиваем историю
    if len(user_history[user_id]) > 10:
        user_history[user_id] = user_history[user_id][-10:]

    try:
        # Получаем ответ от ChatGPT
        response = await get_chat_response(user_history[user_id])

        # Сохраняем ответ
        user_history[user_id].append({
            "role": "assistant",
            "content": response
        })

        await message.answer(response)

    except Exception as e:
        await message.answer(f" {str(e)}")