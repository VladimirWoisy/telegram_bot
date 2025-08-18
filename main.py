import logging
from telegram.ext import Application, PicklePersistence
from flask import Flask
import os
import asyncio
from multiprocessing import Process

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
async def run_bot():
    """Асинхронный запуск бота"""
    try:
        persistence = PicklePersistence(filepath=os.getenv('PERSISTENCE_FILE', 'bot_data.pickle'))
        application = Application.builder() \
            .token(os.getenv('TELEGRAM_TOKEN')) \
            .persistence(persistence) \
            .build()
        
        # Регистрация обработчиков
        # from telegram.ext import CommandHandler
        # application.add_handler(CommandHandler("start", start_command))
        
        logger.info("🤖 Telegram Bot запущен в режиме Long Polling")
        await application.run_polling()
    except Exception as e:
        logger.error(f"❌ Ошибка в боте: {str(e)}")
        raise

def run_bot_process():
    """Запуск бота в отдельном процессе"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(run_bot())

# ===== 4. Запуск приложения =====
def run_app():
    # Запуск бота в отдельном процессе
    bot_process = Process(target=run_bot_process)
    bot_process.daemon = True
    bot_process.start()
    
    # Запуск Flask
    port = int(os.getenv('PORT', 10000))
    flask_app.run(host='0.0.0.0', port=port, use_reloader=False)

if __name__ == "__main__":
    run_app()