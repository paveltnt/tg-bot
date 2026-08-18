import requests
from bs4 import BeautifulSoup
import re

def fetch_and_clean_doc(url: str) -> str:
    """
    Скачивает страницу документации Bitrix24 и возвращает очищенный текст.
    """
    # Маскируемся под обычный браузер, чтобы сайт нас не заблокировал
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status() # Проверка на ошибки (например, 404)
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Удаляем технические и навигационные теги, которые не несут смысла для ИИ
        for element in soup(["script", "style", "header", "footer", "nav", "aside"]):
            element.extract()
            
        # Извлекаем текст
        text = soup.get_text(separator=' ', strip=True)
        
        # Убираем множественные пробелы и переносы строк
        clean_text = re.sub(r'\s+', ' ', text)
        
        return clean_text
    
    except requests.exceptions.RequestException as e:
        print(f"Ошибка при загрузке {url}: {e}")
        return ""

# Тестовый блок: сработает только если запустить именно этот файл
if __name__ == "__main__":
    # Тестовая ссылка на метод создания лида
    test_url = "https://dev.1c-bitrix.ru/rest_help/crm/leads/crm_lead_add.php"
    print(f"Пробуем спарсить: {test_url}")
    
    result = fetch_and_clean_doc(test_url)
    
    if result:
        print("\nУСПЕХ! Длина текста:", len(result), "символов.")
        print("Фрагмент текста:")
        print(result[:500] + "...")
    else:
        print("\nНе удалось получить текст.")