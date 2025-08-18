import logging
from telegram.ext import Application, PicklePersistence
from flask import Flask
import threading
import os
import asyncio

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

def run_bot():
    """Запуск Telegram бота в режиме Long Polling"""
    # Создаем новый event loop для этого потока
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    persistence = PicklePersistence(filepath=os.getenv('PERSISTENCE_FILE', 'bot_data.pickle'))
    app = Application.builder() \
        .token(os.getenv('TELEGRAM_TOKEN')) \
        .persistence(persistence) \
        .build()
    
    # Здесь регистрируйте ваши обработчики команд
    # app.add_handler(CommandHandler("start", start))
    
    logger.info("Бот запущен в режиме Long Polling")
    loop.run_until_complete(app.run_polling())

if __name__ == "__main__":
    # Запускаем бота в отдельном потоке
    bot_thread = threading.Thread(target=run_bot, daemon=True)
    bot_thread.start()
    
    # Запускаем Flask-сервер
    port = int(os.getenv('PORT', 5000))
    flask_app.run(host='0.0.0.0', port=port)