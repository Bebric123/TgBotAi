import os
from dotenv import load_dotenv
import logging
import datetime

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GIGACHAT_API_KEY = os.getenv("GIGACHAT_API_KEY")

user_contexts = {}

def setup_logging():
    log_directory = "logs"
    if not os.path.exists(log_directory):
        os.makedirs(log_directory)

    current_date = datetime.datetime.now().strftime("%Y-%m-%d")
    log_file = os.path.join(log_directory, f"bot_{current_date}.log")

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

    user_logger = logging.getLogger('user_requests')
    user_handler = logging.FileHandler(os.path.join(log_directory, f"user_requests_{current_date}.log"), encoding='utf-8')
    user_handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s', datefmt='%Y-%m-%d %H:%M:%S'))
    user_logger.addHandler(user_handler)
    user_logger.setLevel(logging.INFO)
    user_logger.propagate = False

    return user_logger

def log_user_request(user_logger, user_id, username, message, response=None, error=None):
    """Логирование пользовательских запросов"""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    user_info = f"User {user_id}"
    if username:
        user_info += f" (@{username})"
    
    log_entry = f"{timestamp} - {user_info} - Запрос: {message}"
    
    if response:
        truncated_response = response[:200] + "..." if len(response) > 200 else response
        log_entry += f" - Ответ: {truncated_response}"
    
    if error:
        log_entry += f" - ОШИБКА: {error}"
    
    user_logger.info(log_entry)