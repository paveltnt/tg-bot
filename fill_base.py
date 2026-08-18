import scraper
import vector_store

# Список ссылок на документацию, которую мы хотим загрузить в "мозг" бота
URLS_TO_PARSE = [
    "https://dev.1c-bitrix.ru/rest_help/crm/leads/crm_lead_add.php",
    "https://dev.1c-bitrix.ru/rest_help/crm/leads/crm_lead_get.php",
    "https://dev.1c-bitrix.ru/rest_help/crm/leads/crm_lead_update.php"
    # Позже сюда можно будет добавить хоть 100 ссылок
]

def main():
    print("Начинаем наполнение векторной базы знаний...")
    for url in URLS_TO_PARSE:
        print(f"Обработка: {url}")
        
        # 1. Скачиваем и чистим текст
        text = scraper.fetch_and_clean_doc(url)
        
        if text:
            # 2. Нарезаем и сохраняем в ChromaDB
            vector_store.add_document_to_db(url, text)
        else:
            print("Пропуск из-за ошибки скачивания.")
            
    print("Успешно! База знаний заполнена.")

if __name__ == "__main__":
    main()