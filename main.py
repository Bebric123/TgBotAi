import datetime
import logging
from telegram.ext import Application
import logging
import datetime
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    ContextTypes, filters, CallbackQueryHandler
)

from config.settings import (
    TELEGRAM_BOT_TOKEN, 
    GIGACHAT_API_KEY, 
    user_contexts,
    setup_logging, 
    log_user_request
)
from services.gigachat import GigaChatAPI
from handlers.message import start, help_cmd, button_handler, handle_message, error_handler

def create_application(user_logger, gigachat):
    """Создание и настройка приложения"""
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", lambda update, context: start(update, context, user_logger)))
    app.add_handler(CommandHandler("help", lambda update, context: help_cmd(update, context, user_logger)))
    app.add_handler(CallbackQueryHandler(lambda update, context: button_handler(update, context, user_logger)))
    app.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND, 
        lambda update, context: handle_message(update, context, user_logger, gigachat)
    ))
    app.add_error_handler(lambda update, context: error_handler(update, context, user_logger))
    
    return app

def main():
    user_logger = setup_logging()
    
    logging.info("=" * 50)
    logging.info("Запуск бота...")
    logging.info(f"Дата запуска: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logging.info("=" * 50)

    gigachat = GigaChatAPI(GIGACHAT_API_KEY)
    app = create_application(user_logger, gigachat)
    print("Бот запущен")
    logging.info("Бот успешно запущен и готов к работе")
    
    try:
        app.run_polling()
    except Exception as e:
        logging.critical(f"Критическая ошибка при работе бота: {e}")
    finally:
        logging.info("Бот остановлен")

if __name__ == "__main__":
    main()