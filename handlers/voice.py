from aiogram import Router, F
from aiogram.types import Message
from bot import bot, user_history
from services.openai_service import transcribe_voice, get_chat_response
import io

router = Router()


@router.message(F.voice)
async def handle_voice(message: Message):
    user_id = message.from_user.id

    # Показываем что бот работает
    await bot.send_chat_action(message.chat.id, "typing")

    try:
        # Скачиваем голосовое сообщение
        voice = message.voice
        file = await bot.get_file(voice.file_id)
        file_bytes = await bot.download_file(file.file_path)

        # Преобразуем в формат для OpenAI
        audio_file = io.BytesIO(file_bytes.read())
        audio_file.name = "voice.ogg"

        # Распознаём текст
        text = await transcribe_voice(audio_file)

        # Отправляем что распознали
        await message.answer(f" Распознано: {text}")

        # Инициализируем историю
        if user_id not in user_history:
            user_history[user_id] = []

        # Добавляем в историю
        user_history[user_id].append({
            "role": "user",
            "content": text
        })

        # Ограничиваем историю
        if len(user_history[user_id]) > 10:
            user_history[user_id] = user_history[user_id][-10:]

        # Получаем ответ от ChatGPT
        await bot.send_chat_action(message.chat.id, "typing")
        response = await get_chat_response(user_history[user_id])

        # Сохраняем ответ
        user_history[user_id].append({
            "role": "assistant",
            "content": response
        })

        await message.answer(response)

    except Exception as e:
        await message.answer(f" Ошибка: {str(e)}")