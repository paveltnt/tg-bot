from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import logging

logger = logging.getLogger(__name__)

def fetch_bitrix_data(query):
    """Ищет информацию в документации разработчиков Bitrix24."""
    
    # Настраиваем браузер для работы в скрытом (фоновом) режиме
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    # Отключаем лишние логи в консоли от самого браузера
    chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])
    
    try:
        # Запускаем фоновый Chrome
        driver = webdriver.Chrome(options=chrome_options)
        
        # Формируем ссылку для поиска по порталу разработчиков
        search_url = f"https://dev.1c-bitrix.ru/search/?q={query}"
        driver.get(search_url)
        
        # Даем странице пару секунд на загрузку (чтобы успели отработать скрипты сайта)
        driver.implicitly_wait(3)
        
        # Пытаемся найти результаты поиска (блоки с классом search-item)
        results = driver.find_elements(By.CLASS_NAME, "search-item")
        
        if results:
            # Берем текст из первого, самого релевантного результата
            best_match_text = results[0].text
            driver.quit()
            return best_match_text
        else:
            driver.quit()
            return "Точной информации в документации не найдено."
            
    except Exception as e:
        logger.error(f"Ошибка при парсинге сайта: {e}")
        return None