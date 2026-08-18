import os
import time
import requests
import chromadb
import config

# Инициализируем локальную базу данных Chroma
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(name="bitrix_docs")

def get_yandex_embedding(text: str, retries: int = 3) -> list[float]:
    """
    Отправляет текст в Yandex Cloud с механизмом повторных попыток (retries).
    """
    url = "https://llm.api.cloud.yandex.net/foundationModels/v1/textEmbedding"
    headers = {
        "Authorization": f"Api-Key {config.YANDEX_API_KEY}",
        "x-folder-id": config.YANDEX_FOLDER_ID
    }
    data = {
        "modelUri": f"emb://{config.YANDEX_FOLDER_ID}/text-search-doc/latest",
        "text": text
    }
    
    for attempt in range(retries):
        try:
            response = requests.post(url, headers=headers, json=data, timeout=10)
            if response.status_code == 200:
                return response.json().get("embedding", [])
            else:
                print(f"Ошибка Yandex API: {response.text}")
                return []
        except requests.exceptions.RequestException as e:
            print(f"Сетевая задержка (попытка {attempt + 1}/{retries}). Ждем 2 секунды...")
            time.sleep(2)
            
    print("Не удалось получить вектор после всех попыток.")
    return []

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> list[str]:
    """
    Разбивает большой текст на фрагменты (чанки) с перекрытием.
    """
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks

def add_document_to_db(url: str, text: str):
    """
    Обрабатывает документ и сохраняет его в векторную базу.
    """
    chunks = chunk_text(text)
    
    embeddings = []
    ids = []
    metadatas = []
    
    for i, chunk in enumerate(chunks):
        emb = get_yandex_embedding(chunk)
        if emb:
            embeddings.append(emb)
            ids.append(f"{url}_chunk_{i}")
            metadatas.append({"url": url, "text": chunk})
            
        time.sleep(0.5) # Пауза, чтобы не перегружать сервер
            
    if embeddings:
        collection.upsert(
            embeddings=embeddings,
            ids=ids,
            metadatas=metadatas
        )
        print(f"Документ {url} успешно добавлен в базу ({len(embeddings)}/{len(chunks)} фрагментов).")

def search_similar_chunks(query: str, top_k: int = 3) -> list[dict]:
    """
    Ищет наиболее подходящие фрагменты текста по смыслу запроса.
    """
    query_embedding = get_yandex_embedding(query)
    
    if not query_embedding:
        return []
        
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )
    
    return results['metadatas'][0] if results['metadatas'] else []