import os
from dotenv import load_dotenv

# Загружаем переменные из .env
load_dotenv()

# Безопасное получение переменных
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
YANDEX_FOLDER_ID = os.getenv("YANDEX_FOLDER_ID")
YANDEX_API_KEY = os.getenv("YANDEX_API_KEY")
DATABASE_URL = os.getenv("DATABASE_URL")

# Проверка, что ключи загрузились (поможет избежать ошибок при запуске)
if not all([TELEGRAM_TOKEN, YANDEX_FOLDER_ID, YANDEX_API_KEY, DATABASE_URL]):
    print("ВНИМАНИЕ: Не все переменные окружения загружены из .env!")