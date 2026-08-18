import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

import config
import ai_assistant
import database

# Настройка логирования, чтобы видеть в терминале, что происходит
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user = update.effective_user
    
    # Сохраняем пользователя в нашу реляционную БД PostgreSQL
    database.add_user(user.id, user.username, user.first_name)
    
    welcome_text = (
        f"Привет, {user.first_name}! 🤖\n"
        "Я обновленный ИИ-ассистент разработчика Bitrix24.\n"
        "Я использую векторный поиск по официальной документации.\n\n"
        "Задай мне любой технический вопрос по API."
    )
    await update.message.reply_text(welcome_text)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик текстовых сообщений (вопросов пользователя)"""
    user_id = update.effective_user.id
    user_message = update.message.text
    
    # Отправляем сообщение-заглушку, чтобы пользователь знал, что бот думает
    processing_msg = await update.message.reply_text("⏳ Ищу релевантную информацию в базе знаний...")
    
    try:
        # 1. Идем в RAG-систему за ответом
        bot_reply = ai_assistant.get_answer(user_message)
        
        # 2. Редактируем сообщение-заглушку на готовый ответ
        await processing_msg.edit_text(bot_reply)
        
        # 3. Сохраняем диалог в PostgreSQL для истории
        database.save_interaction(user_id, user_message, bot_reply)
        
    except Exception as e:
        logger.error(f"Ошибка при обработке сообщения: {e}")
        await processing_msg.edit_text("Извините, произошла ошибка при генерации ответа.")

def run_bot():
    """Запуск приложения"""
    application = Application.builder().token(config.TELEGRAM_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Запускаем бота
    application.run_polling(allowed_updates=Update.ALL_TYPES)