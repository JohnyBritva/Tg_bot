from openai import AsyncOpenAI
from config import OPENAI_API_KEY

client = AsyncOpenAI(api_key=OPENAI_API_KEY)


async def get_chat_response(messages: list) -> str:
    """Получить ответ от ChatGPT"""
    try:
        response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "Ты полезный ассистент. Отвечай кратко и по делу. Отвечай на русском языке."
                },
                *messages
            ],
            max_tokens=1000,
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        raise Exception(f"Ошибка ChatGPT: {e}")


async def transcribe_voice(audio_file) -> str:
    """Преобразовать голосовое сообщение в текст"""
    try:
        response = await client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            language="ru"
        )
        return response.text
    except Exception as e:
        raise Exception(f"Ошибка Whisper: {e}")