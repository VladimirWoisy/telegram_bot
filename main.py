import logging
from telegram.ext import Application, MessageHandler, filters, PicklePersistence
from config import TOKEN, PERSISTENCE_FILE
from handlers import get_handlers

# Настройка логирования
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def main():
    """Запуск бота с сохранением настроек"""
    persistence = PicklePersistence(filepath=PERSISTENCE_FILE)
    app = Application.builder().token(TOKEN).persistence(persistence).build()

    # Регистрация обработчиков
    for handler in get_handlers():
        app.add_handler(handler)

    # Игнорируем обычные сообщения
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, lambda u, c: None))

    logger.info("Бот запущен с системой тонов")
    app.run_polling()

if __name__ == "__main__":
    main()