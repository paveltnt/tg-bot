import tg_bot
# Мы убрали импорт database, так как инициализация теперь 
# происходит автоматически внутри модуля database

def main():
    print("Запуск Telegram-бота...")
    tg_bot.run_bot()

if __name__ == "__main__":
    main()