import logging
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, PicklePersistence
from config import TOKEN, PERSISTENCE_FILE
from handlers import get_handlers
from flask import Flask, request
import os

# Добавьте в самое начало
import threading

def run_flask():
    port = int(os.getenv('PORT', 10000))
    flask_app.run(host='0.0.0.0', port=port, debug=False)

if __name__ == "__main__":
    # Запускаем установку вебхука и Flask в разных потоках
    threading.Thread(target=set_webhook).start()
    threading.Thread(target=run_flask).start()

# Настройка логирования
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Инициализация Flask
flask_app = Flask(__name__)

def setup_bot():
    """Создаёт экземпляр бота с persistence"""
    persistence = PicklePersistence(filepath=PERSISTENCE_FILE)
    app = Application.builder().token(TOKEN).persistence(persistence).build()
    
    # Регистрация обработчиков
    for handler in get_handlers():
        app.add_handler(handler)
    
    # Игнорируем обычные сообщения
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, lambda u, c: None))
    
    return app

# Глобальный экземпляр бота
bot_app = setup_bot()

@flask_app.route('/webhook', methods=['POST'])
def webhook():
    """Обработчик вебхука от Telegram"""
    try:
        update = Update.de_json(request.get_json(), bot_app.bot)
        bot_app.process_update(update)
        logger.info("Обработано обновление")
        return "OK", 200
    except Exception as e:
        logger.error(f"Ошибка обработки вебхука: {e}")
        return "Error", 500

@flask_app.route('/')
def health_check():
    """Для проверки работы сервиса"""
    return "Bot is running", 200

def set_webhook():
    """Устанавливает вебхук при запуске"""
    from telegram import Bot
    try:
        bot = Bot(TOKEN)
        webhook_url = f"https://{os.getenv('RENDER_EXTERNAL_URL')}/webhook"
        logger.info(f"Пытаюсь установить вебхук на {webhook_url}")
        
        result = bot.set_webhook(webhook_url)
        logger.info(f"Результат установки вебхука: {result}")
        
        # Дополнительная проверка
        webhook_info = bot.get_webhook_info()
        logger.info(f"Информация о вебхуке: {webhook_info}")
        
    except Exception as e:
        logger.error(f"Ошибка при установке вебхука: {str(e)}", exc_info=True)
        raise
if __name__ == "__main__":
    # Установка вебхука (только при первом запуске)
    set_webhook()
    
    # Запуск Flask-сервера
    flask_app.run(
        host='0.0.0.0',
        port=int(os.getenv('PORT', 5000)),
        debug=False
    )