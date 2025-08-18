from openai import OpenAI
from config import OPENROUTER_API_KEY, MODEL
import logging

logger = logging.getLogger(__name__)

# Инициализация клиента OpenAI
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=OPENROUTER_API_KEY,
)

async def request_to_ai(prompt: str) -> str:
    """Универсальный запрос к AI"""
    try:
        completion = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.9 if "rude" in prompt else 0.7,
            max_tokens=500
        )
        return completion.choices[0].message.content
    except Exception as e:
        logger.error(f"AI request failed: {str(e)}")
        return None