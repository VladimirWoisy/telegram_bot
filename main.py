import logging
<<<<<<< HEAD
from telegram.ext import Application, PicklePersistence
from flask import Flask
import threading
import os
=======
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, PicklePersistence
from config import TOKEN, PERSISTENCE_FILE
from handlers import get_handlers
from flask import Flask, request
import os
import threading
>>>>>>> ab7286f30681d21fb46551bbe4b8c29fa34c2c82

# Настройка логирования
logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

# Инициализация Flask
flask_app = Flask(__name__)

<<<<<<< HEAD
@flask_app.route('/')
def home():
    return "Bot is running (Long Polling mode)", 200

def run_bot():
    """Запуск Telegram бота в режиме Long Polling"""
    persistence = PicklePersistence(filepath=os.getenv('PERSISTENCE_FILE', 'bot_data.pickle'))
    app = Application.builder().token(os.getenv('TELEGRAM_TOKEN')).persistence(persistence).build()
    
    # Здесь регистрируйте ваши обработчики команд
    # app.add_handler(CommandHandler("start", start))
    
    logger.info("Бот запущен в режиме Long Polling")
    app.run_polling()

if __name__ == "__main__":
    # Запускаем бота в отдельном потоке
    threading.Thread(target=run_bot, daemon=True).start()
    
    # Запускаем Flask-сервер
    port = int(os.getenv('PORT', 5000))
    flask_app.run(host='0.0.0.0', port=port)
=======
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
        logger.info(f"Получен запрос: {request.data}")
        update = Update.de_json(request.get_json(), bot_app.bot)
        bot_app.process_update(update)
        return "OK", 200
    except Exception as e:
        logger.error(f"Ошибка обработки вебхука: {str(e)}", exc_info=True)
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
        logger.info(f"Устанавливаю вебхук на {webhook_url}")
        
        # Удаляем старый вебхук перед установкой
        bot.delete_webhook()
        
        # Устанавливаем новый
        result = bot.set_webhook(webhook_url)
        logger.info(f"Результат установки вебхука: {result}")
        
        # Проверяем статус
        webhook_info = bot.get_webhook_info()
        logger.info(f"Текущий статус вебхука: {webhook_info}")
        
    except Exception as e:
        logger.error(f"Критическая ошибка при установке вебхука: {str(e)}", exc_info=True)
        raise

def run_flask():
    """Запускает Flask-сервер"""
    port = int(os.getenv('PORT', 10000))
    flask_app.run(host='0.0.0.0', port=port, debug=False, threaded=True)

if __name__ == "__main__":
    # Установка вебхука перед запуском сервера
    set_webhook()
    
    # Запуск сервера в основном потоке
    run_flask()
>>>>>>> ab7286f30681d21fb46551bbe4b8c29fa34c2c82
