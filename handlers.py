from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackQueryHandler, CommandHandler
from constants import TONES, START_MESSAGE, TONE_CHANGED_MESSAGE
from ai_service import request_to_ai
import logging

logger = logging.getLogger(__name__)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start с выбором тона"""
    if 'tone' not in context.user_data:
        context.user_data['tone'] = 'neutral'

    keyboard = [
        [InlineKeyboardButton(TONES["friendly"]["name"], callback_data="tone_friendly")],
        [InlineKeyboardButton(TONES["neutral"]["name"], callback_data="tone_neutral")],
        [InlineKeyboardButton(TONES["rude"]["name"], callback_data="tone_rude")]
    ]
    
    await update.message.reply_text(
        START_MESSAGE.format(current_tone=TONES[context.user_data['tone']]['name']),
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="HTML"
    )

async def tone_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик выбора тона"""
    query = update.callback_query
    await query.answer()
    
    tone = query.data.replace("tone_", "")
    context.user_data['tone'] = tone
    
    await query.edit_message_text(
        TONE_CHANGED_MESSAGE.format(tone_name=TONES[tone]['name']),
        parse_mode="HTML"
    )

async def generate_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Генерация ответа с учетом выбранного тона"""
    if not update.message.reply_to_message:
        await update.message.reply_text("Ответь на сообщение сначала!")
        return

    current_tone = context.user_data.get('tone', 'neutral')
    tone_prompt = TONES[current_tone]["prompt"]
    original_text = update.message.reply_to_message.text

    await update.message.chat.send_action(action="typing")

    try:
        prompt = f"{tone_prompt}\n\nОтветь на это:\n{original_text}"
        response = await request_to_ai(prompt)

        if response:
            if current_tone == "rude":
                response = "⚠️ <b>Грубый режим:</b>\n\n" + response

            await update.message.reply_text(
                response,
                reply_to_message_id=update.message.reply_to_message.message_id,
                parse_mode="HTML"
            )
        else:
            await update.message.reply_text("Ошибка генерации ответа")

    except Exception as e:
        logger.error(f"Error: {str(e)}")
        await update.message.reply_text("Что-то пошло не так...")

async def koroche(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Краткое содержание с учетом тона"""
    if not update.message.reply_to_message:
        await update.message.reply_text("Ответь на сообщение сначала!")
        return

    current_tone = context.user_data.get('tone', 'neutral')
    original_text = update.message.reply_to_message.text

    await update.message.chat.send_action(action="typing")

    try:
        tone_prompt = TONES[current_tone]["prompt"]
        prompt = f"{tone_prompt}\nСделай краткое содержание (1 максимально краткое предложение):\n{original_text}"

        response = await request_to_ai(prompt)

        if response:
            await update.message.reply_text(
                f"📌 <b>Кратко ({TONES[current_tone]['name']}):</b>\n\n{response}",
                parse_mode="HTML"
            )
        else:
            await update.message.reply_text("Не удалось сократить текст")

    except Exception as e:
        logger.error(f"Error: {str(e)}")
        await update.message.reply_text("Ошибка при сокращении")

def get_handlers():
    """Возвращает список обработчиков"""
    return [
        CommandHandler("start", start),
        CommandHandler("reply", generate_reply),
        CommandHandler("koroche", koroche),
        CallbackQueryHandler(tone_handler, pattern="^tone_")
    ]