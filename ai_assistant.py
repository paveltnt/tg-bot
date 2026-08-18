import requests
import config
import vector_store

def ask_yandex_gpt(prompt: str, context: str) -> str:
    """
    Отправляет запрос в YandexGPT, передавая системный промпт и найденный контекст.
    """
    url = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"
    
    headers = {
        "Authorization": f"Api-Key {config.YANDEX_API_KEY}",
        "x-folder-id": config.YANDEX_FOLDER_ID
    }
    
    # Смягчили промпт: ИИ теперь охотнее отвечает на основе текста
    system_text = (
        "Ты — технический ассистент для разработчиков Bitrix24. "
        "Изучи предоставленный контекст из официальной документации и ответь на вопрос пользователя. "
        "Отвечай понятно, структурировано и обязательно приводи примеры кода, если они есть в тексте. "
        "Если ответа в тексте вообще нет, так и скажи."
    )
    
    user_text = f"Контекст из документации:\n{context}\n\nВопрос пользователя: {prompt}"
    
    data = {
        "modelUri": f"gpt://{config.YANDEX_FOLDER_ID}/yandexgpt-lite/latest",
        "completionOptions": {
            "stream": False,
            "temperature": 0.3, # Чуть повысили, чтобы ответ был более связным
            "maxTokens": "2000"
        },
        "messages": [
            {"role": "system", "text": system_text},
            {"role": "user", "text": user_text}
        ]
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=15)
        if response.status_code == 200:
            result = response.json()
            return result['result']['alternatives'][0]['message']['text']
        else:
            print(f"Ошибка YandexGPT: {response.text}")
            return "Произошла ошибка при обращении к языковой модели."
    except Exception as e:
        print(f"Ошибка сети: {e}")
        return "Не удалось связаться с сервером Yandex Cloud."

def get_answer(query: str) -> str:
    """
    Главная функция ИИ-модуля: ищет информацию и генерирует ответ.
    """
    # 1. Ищем релевантные абзацы в локальной БД Chroma (теперь берем 5 кусков текста)
    relevant_chunks = vector_store.search_similar_chunks(query, top_k=5)
    
    if not relevant_chunks:
        return "Я пока не загрузил в свою базу документацию по этому вопросу."
        
    # 2. Склеиваем найденные куски текста в единый контекст
    context_parts = [chunk['text'] for chunk in relevant_chunks]
    context = "\n\n---\n\n".join(context_parts)
    
    # ОТЛАДКА: выводим в терминал то, что бот нашел в базе
    print("\n=================================================")
    print(f"[RAG SEARCH] Найдено для запроса: '{query}'")
    print(context[:600] + "...\n(текст обрезан для удобства чтения)")
    print("=================================================\n")
    
    # 3. Отправляем вопрос и контекст в нейросеть
    answer = ask_yandex_gpt(query, context)
    
    return answer