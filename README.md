
# 🤖 Telegram-бот "Контекст-мастер"

Интеграция с **GigaChat API** для глубокого анализа исторических событий.

## 🎉 Описание

Ответы на вопросы о исторических событиях не просто дают факты, а глубокий анализ:

- 🔍 Объяснение причин и предпосылок
- 🌍 Мировая антура и контекст
- ⚡ Последствия и влияние  
- 💡 Контрфактические сценарии

## 🚀 Быстрый старт

### 1. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 2. Конфигурация .env

Отвори файл `.env` и заполни переменные:

```env
TELEGRAM_BOT_TOKEN=your_telegram_token_here
GIGACHAT_API_KEY=your_gigachat_api_key_here
GIGACHAT_AUTH_SCOPE=GIGACHAT_API_PERS
```

### 3. Запуск

```bash
python3 main.py
```

## 📁 Структура проекта

```
.
├── main.py              # Основной файл бота
├── .env                 # Переменные окружения (конфиденциально)
├── requirements.txt     # Зависимости Python
└── README.md            # Эта документация
```

## 🌳 Основные функции

### `get_gigachat_response(prompt, history)`

Отправляет запрос в GigaChat API и возвращает ответ.

**Параметры:**
- `prompt` (str): Запрос пользователя
- `history` (list, опционально): История диалога

**Возвращает:** str или None

## 📚 Рекомендации

1. **GigaChat API**: https://developers.sber.ru/docs/ru/gigachat/models
2. **aiogram**: https://docs.aiogram.dev/
3. **Telegram Bot API**: https://core.telegram.org/bots/api

## 📝 Лицензия

MIT Лицензия
