import logging
from telegram.ext import Application, PicklePersistence
from flask import Flask
import os
import asyncio
from threading import Thread

# Настройка логирования
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", 
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Инициализация Flask
flask_app = Flask(__name__)

@flask_app.route('/')
def home():
    return "Bot is running (Long Polling mode)", 200

async def run_bot():
    """Асинхронный запуск Telegram бота"""
    persistence = PicklePersistence(filepath=os.getenv('PERSISTENCE_FILE', 'bot_data.pickle'))
    application = Application.builder() \
        .token(os.getenv('TELEGRAM_TOKEN')) \
        .persistence(persistence) \
        .build()
    
    # Регистрация обработчиков
    # from telegram.ext import CommandHandler
    # application.add_handler(CommandHandler("start", start))
    
    logger.info("Бот запущен в режиме Long Polling")
    await application.run_polling()

def bot_thread():
    """Запуск бота в отдельном потоке с event loop"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(run_bot())

if __name__ == "__main__":
    # Запуск бота в фоновом потоке
    Thread(target=bot_thread, daemon=True).start()
    
    # Запуск Flask-сервера
    port = int(os.getenv('PORT', 10000))
    flask_app.run(host='0.0.0.0', port=port)