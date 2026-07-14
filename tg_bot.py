import os
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

import database
import yandex_ai
import parser  # Подключаем наш парсер сайта

load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    database.add_user(user.id, user.username, user.first_name)
    welcome_text = (
        f"Привет, {user.first_name}! 👋\n\n"
        "Я умный помощник по Bitrix24.\n"
        "Задай мне любой вопрос, и я найду актуальную информацию в официальной документации!"
    )
    await update.message.reply_text(welcome_text)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_message = update.message.text
    
    # Шаг 1: Уведомляем о начале поиска
    processing_msg = await update.message.reply_text("🔎 Ищу информацию на портале разработчиков Bitrix24...")
    
    try:
        # Шаг 2: Парсим сайт в фоновом режиме
        parsed_data = parser.fetch_bitrix_data(user_message)
        
        # Шаг 3: Обновляем статус в Telegram
        await context.bot.edit_message_text(
            chat_id=update.message.chat_id,
            message_id=processing_msg.message_id,
            text="🧠 Анализирую найденную документацию с помощью YandexGPT..."
        )
        
        # Шаг 4: Отправляем вопрос + текст статьи в ИИ
        bot_reply = yandex_ai.ask_yandex_gpt(user_message, context_text=parsed_data)
        
        # Шаг 5: Сохраняем в базу и выдаем финальный ответ
        database.save_interaction(user.id, user_message, bot_reply)
        
        await context.bot.edit_message_text(
            chat_id=update.message.chat_id,
            message_id=processing_msg.message_id,
            text=bot_reply
        )
    except Exception as e:
        logger.error(f"Ошибка при обработке сообщения: {e}")
        await context.bot.edit_message_text(
            chat_id=update.message.chat_id,
            message_id=processing_msg.message_id,
            text="Извините, произошла внутренняя ошибка. Попробуйте позже."
        )

def run_bot():
    if not TELEGRAM_TOKEN:
        logger.error("ОШИБКА: TELEGRAM_TOKEN не найден! Проверьте файл .env")
        return

    application = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Бот запущен и готов к работе!")
    application.run_polling()