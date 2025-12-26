from handlers.commands import router as commands_router
from handlers.tasks import router as tasks_router
from handlers.reminders import router as reminders_router
from handlers.messages import router as messages_router
from handlers.voice import router as voice_router

# Порядок важен! messages_router должен быть последним
routers = [
    commands_router,
    tasks_router,
    reminders_router,
    voice_router,
    messages_router,  # Ловит все остальные текстовые сообщения
]