# Telegram-бот: RAG-ассистент разработчика Bitrix24 🤖

Полноценный AI-ассистент для помощи программистам в работе с API Bitrix24. 
Проект реализован на базе микросервисной **RAG-архитектуры (Retrieval-Augmented Generation)**: бот использует локальное векторное хранилище для смыслового поиска по предварительно спарсенной официальной документации и генерирует ответы с помощью LLM YandexGPT.

## 🌟 Архитектура и функционал

1. **Модуль сбора данных (`scraper.py`):** Извлекает чистый текст из официальной документации `dev.1c-bitrix.ru`.
2. **Векторное хранилище (`vector_store.py` / ChromaDB):** Нарезает текст на чанки, получает эмбеддинги через Yandex API и сохраняет их в локальную БД.
3. **AI-Ассистент (`ai_assistant.py`):** Выполняет семантический поиск по запросу пользователя и формирует контекстный промпт для YandexGPT.
4. **Реляционная БД (`database.py` / PostgreSQL + SQLAlchemy):** Асинхронно логирует всех пользователей и историю взаимодействий (вопрос-ответ).

## 🛠 Стек технологий
* **Язык:** Python 3.x
* **Бот-фреймворк:** `python-telegram-bot`
* **Векторная СУБД:** `ChromaDB`
* **Реляционная СУБД:** PostgreSQL + SQLAlchemy
* **LLM & Embeddings:** Yandex Cloud API (Foundation Models)
* **Скрапинг:** `requests` + `beautifulsoup4`

## ⚙️ Установка и запуск

1. Склонируйте репозиторий и создайте виртуальное окружение:
   ```bash
   git clone [https://github.com/ВАШ_ЛОГИН/ВАШ_РЕПОЗИТОРИЙ.git](https://github.com/ВАШ_ЛОГИН/ВАШ_РЕПОЗИТОРИЙ.git)
   python -m venv venv
   venv\Scripts\activate

Установите зависимости:
pip install -r requirements.txt

Создайте файл .env (пример данных в репозиторий не входит):
Фрагмент кода
TELEGRAM_TOKEN=123456789:ABCdef...
YANDEX_FOLDER_ID=b1g123abc...
YANDEX_API_KEY=AQVN_ВАШ_КЛЮЧ_ЗДЕСЬ
DATABASE_URL=postgresql://postgres:пароль@localhost:5432/bitrix_bot_db

Инициализируйте базу знаний (парсинг и векторизация):
python fill_base.py

Запустите бота:
python main.py

### Шаг 3: Обновляем `requirements.txt`
Так как мы добавили новые библиотеки (`chromadb`, `requests`, `beautifulsoup4`), нужно обновить список зависимостей. В терминале введите:

pip freeze > requirements.txt
