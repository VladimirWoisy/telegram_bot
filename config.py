import os
from dotenv import load_dotenv

load_dotenv()

# Настройки бота
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = os.getenv("AI_MODEL", "openai/gpt-oss-20b:free")

# Проверка обязательных переменных
if not TOKEN or not OPENROUTER_API_KEY:
    raise ValueError("Необходимо указать TELEGRAM_BOT_TOKEN и OPENROUTER_API_KEY в .env файле")

# Настройки сохранения состояния
PERSISTENCE_FILE = "bot_data.pickle"