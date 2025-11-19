import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackQueryHandler, CommandHandler, MessageHandler, filters

from config.settings import user_contexts, log_user_request
from services.gigachat import call_gigachat_api

# КОМАНДА /start 
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE, user_logger):
    user_id = update.effective_user.id
    username = update.effective_user.username
    user_contexts[user_id] = []

    logging.info(f"Пользователь {user_id} (@{username}) запустил бота командой /start")
    log_user_request(user_logger, user_id, username, "/start - сброс контекста")

    keyboard = [[InlineKeyboardButton("Новый запрос", callback_data="new_request")]]
    markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text("Контекст очищен, задавайте ваш вопрос!",
        reply_markup=markup
    )

# ОБРАБОТКА КНОПКИ 
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE, user_logger):
    query = update.callback_query
    user_id = query.from_user.id
    username = query.from_user.username

    if query.data == "new_request":
        user_contexts[user_id] = []
        logging.info(f"Пользователь {user_id} (@{username}) сбросил контекст через кнопку")
        log_user_request(user_logger, user_id, username, "Кнопка 'Новый запрос' - сброс контекста")
        await query.answer()
        await query.edit_message_text("Контекст сброшен! Задавайте новый вопрос.")

# КОМАНДА /help 
async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE, user_logger):
    user_id = update.effective_user.id
    username = update.effective_user.username
    
    logging.info(f"Пользователь {user_id} (@{username}) запросил помощь")
    log_user_request(user_logger, user_id, username, "/help")

    help_text = """
**Помощь по боту**
**Что умею:**
• Отвечать на сложные вопросы
• Объяснять научные концепции
• Помогать с программированием
• Поддерживать глубокие беседы
Напишите любой вопрос и я вам отвечу!)
"""
    await update.message.reply_text(help_text)

# ОБРАБОТКА ТЕКСТА 
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE, user_logger, gigachat):
    user_id = update.effective_user.id
    username = update.effective_user.username
    text = update.message.text

    logging.info(f"Пользователь {user_id} (@{username}) отправил сообщение: {text}")
    log_user_request(user_logger, user_id, username, text)

    if user_id not in user_contexts:
        user_contexts[user_id] = []

    user_contexts[user_id].append({"role": "user", "content": text})
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    reply = await call_gigachat_api(gigachat, user_contexts[user_id])
    user_contexts[user_id].append({"role": "assistant", "content": reply})
    
    log_user_request(user_logger, user_id, username, text, response=reply)

    keyboard = [[InlineKeyboardButton("Новый запрос", callback_data="new_request")]]
    markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(reply, reply_markup=markup)

# ОБРАБОТКА ОШИБОК
async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE, user_logger):
    """Глобальный обработчик ошибок"""
    logging.error(f"Ошибка в боте: {context.error}", exc_info=True)
    
    if update and update.effective_user:
        user_id = update.effective_user.id
        username = update.effective_user.username
        log_user_request(user_logger, user_id, username, "SYSTEM_ERROR", error=str(context.error))
    
    if update and update.effective_message:
        await update.effective_message.reply_text("Произошла внутренняя ошибка. Попробуйте еще раз.")