import logging
from telegram.ext import Application, PicklePersistence
from flask import Flask
import os
import asyncio
from threading import Thread
from concurrent.futures import ThreadPoolExecutor

# ===== 1. Настройка логирования =====
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ===== 2. Инициализация Flask =====
flask_app = Flask(__name__)

@flask_app.route('/')
def health_check():
    return "🚀 Flask + Telegram Bot is running", 200

# ===== 3. Функции бота =====
async def run_bot_async():
    """Асинхронный запуск бота"""
    try:
        persistence = PicklePersistence(filepath=os.getenv('PERSISTENCE_FILE', 'bot_data.pickle'))
        application = Application.builder() \
            .token(os.getenv('TELEGRAM_TOKEN')) \
            .persistence(persistence) \
            .build()
        
        # Здесь регистрируем обработчики:
        # from telegram.ext import CommandHandler
        # application.add_handler(CommandHandler("start", start_command))
        
        logger.info("🤖 Telegram Bot запущен в режиме Long Polling")
        await application.run_polling()
    except Exception as e:
        logger.error(f"❌ Ошибка в боте: {e}")

def run_bot():
    """Запуск бота в отдельном event loop"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(run_bot_async())

# ===== 4. Запуск приложения =====
def run_app():
    # Запуск бота в отдельном потоке
    bot_thread = Thread(target=run_bot, daemon=True)
    bot_thread.start()
    
    # Запуск Flask
    port = int(os.getenv('PORT', 10000))
    flask_app.run(host='0.0.0.0', port=port, use_reloader=False)

if __name__ == "__main__":
    # Для корректной работы asyncio в потоках
    executor = ThreadPoolExecutor(max_workers=2)
    
    # Запускаем основное приложение
    run_app()