import os
import requests
import logging
from dotenv import load_dotenv

load_dotenv()
YANDEX_API_KEY = os.getenv("YANDEX_API_KEY")
YANDEX_FOLDER_ID = os.getenv("YANDEX_FOLDER_ID")

logger = logging.getLogger(__name__)

def ask_yandex_gpt(prompt, context_text=None):
    """Отправляет запрос к YandexGPT, учитывая найденный текст с сайта."""
    if not YANDEX_API_KEY or not YANDEX_FOLDER_ID:
        logger.error("Ключи Yandex не найдены в .env")
        return "Техническая ошибка: не настроен доступ к ИИ."

    url = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Api-Key {YANDEX_API_KEY}"
    }
    
    # Формируем системную подсказку с учетом текста от парсера
    system_text = "Ты — технический ассистент, помогающий разработчикам с API Bitrix24. Отвечай понятно, структурированно и профессионально."
    if context_text and context_text != "Точной информации в документации не найдено.":
        system_text += f"\n\nОбязательно опирайся на эту выдержку из официальной документации:\n{context_text}"
    
    data = {
        "modelUri": f"gpt://{YANDEX_FOLDER_ID}/yandexgpt/latest",
        "completionOptions": {
            "stream": False,
            "temperature": 0.3,
            "maxTokens": "1000"
        },
        "messages": [
            {
                "role": "system",
                "text": system_text
            },
            {
                "role": "user",
                "text": prompt
            }
        ]
    }
    
    try:
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        result = response.json()
        return result['result']['alternatives'][0]['message']['text']
    except Exception as e:
        logger.error(f"Ошибка при обращении к Yandex GPT: {e}")
        return "Извините, сервис искусственного интеллекта временно недоступен."