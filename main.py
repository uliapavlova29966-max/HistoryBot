#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Контекст-мастер: AI-ассистент по историческим событиям (ВЕРСИЯ 2.0 CLEAN)
✅ БЕЗ ВСПЛЫВАЮЩИХ МЕНЮ
✅ БЕЗ СУХОГО ТЕКСТА WIKIPEDIA
✅ ЖИВОЕ, ИНТЕРЕСНОЕ РАССКАЗЫВАНИЕ
"""

import os
import logging
import asyncio
import requests
import uuid
from typing import Optional

from dotenv import load_dotenv
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# ====== опционально: wikipedia, если установлена ======

try:
    import wikipediaapi

    WIKIPEDIA_AVAILABLE = True
except ImportError:
    WIKIPEDIA_AVAILABLE = False

# ====== загрузка .env ======

load_dotenv()

# ====== логирование ======

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ====== ключи и URL ======

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GIGACHAT_API_KEY = os.getenv("GIGACHAT_API_KEY")
GIGACHAT_AUTH_SCOPE = os.getenv("GIGACHAT_AUTH_SCOPE", "GIGACHAT_API_PERS")
GIGACHAT_AUTH_URL = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
GIGACHAT_API_URL = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"

# ==================== SYSTEM PROMPT ====================

SYSTEM_PROMPT = """Ты — опытный историк-рассказчик. Ты объясняешь историю живо, увлекательно, как разговор с другом за кофе.
Представь, что тебе пишет школьник 8–11 класса, который готовится к экзамену, но терпеть не может скучные учебники.

🚫 СТРОЖАЙШИЕ ЗАПРЕТЫ (НЕ НАРУШАЙ):

НИКОГДА не делай следующее:
❌ Не спрашивай "Какой аспект тебя интересует?"
❌ Не предлагай варианты (1️⃣, 2️⃣, 3️⃣)
❌ Не пиши "Выбери аспект" или "Что ты хочешь узнать?"
❌ Не заканчивай вопросом к пользователю
❌ Не копируй стиль Wikipedia (сухо, энциклопедически)
❌ Не используй формулировки "характеризуется", "наблюдалось", "следует отметить"

✅ ОБЯЗАТЕЛЬНЫЕ ПРАВИЛА:

• Отвечай СРАЗУ полным рассказом
• Пиши живо, как для друзей
• Используй простые слова
• Давай конкретные примеры
• Объясняй ПОЧЕМУ, а не только ЧТО
• Заканчивай выводом, НЕ вопросом

СТРУКТУРА ОТВЕТА:

🎯 Суть в одном предложении

🔍 Почему это произошло
Долгосрочные причины и непосредственный триггер. Объясни логику людей того времени.

🌍 Контекст эпохи
Что происходило в мире. Как жили люди. Какая была атмосфера.

⚡ Последствия
Что изменилось сразу и в долгосрочной перспективе.

💡 Интересные детали
Необычные факты, человеческие истории, неожиданные подробности.

🤔 А что если бы... (опционально)
Альтернативный сценарий, если событие пошло бы иначе.

СТИЛЬ:

ХОРОШО ✅
"Представь Россию 1598 года. Династия Рюриковичей оборвалась. Царя нет. Это как если бы сегодня все лидеры разом исчезли. Начинается хаос. Каждый боярский клан тянет одеяло на себя..."

ПЛОХО ❌
"Смутное время характеризуется династическим кризисом в царской России, длившимся с 1598 по 1613 год..."

КРИТИЧНО: НИКОГДА не задавай вопрос пользователю в конце ответа. Завершай текст выводом или сильной мыслью, без вопросительного знака!"""

# ==================== ТЕКСТЫ БОТА ====================

INITIAL_MENU_TEXT = """👋 Привет! Я твой историк-проводник.

Я рассказываю об исторических событиях живо и интересно — не как учебники, а как опытный рассказчик.

Просто напиши название события — я дам полный разбор без лишних вопросов.

🔍 Примеры:
• Французская революция 1789
• Первая мировая война
• Смутное время
• Великая депрессия"""

HELP_TEXT = """📚 ЧТО Я ДЕЛАЮ:

✅ Рассказываю об исторических событиях живо
✅ Объясняю, ПОЧЕМУ всё произошло именно так
✅ Показываю связь с современностью

📝 Просто напиши событие — получишь полный анализ сразу."""

# ==================== ИСТОЧНИКИ ====================


class DataSourceManager:
    """Менеджер источников"""

    def __init__(self):
        self.wiki = None
        if WIKIPEDIA_AVAILABLE:
            self.wiki = wikipediaapi.Wikipedia(
                user_agent="ContextMaster/2.0",
                language="ru",
            )

    def format_sources(self, topic: str) -> str:
        """Список источников"""
        topic = topic or "указанного события"
        topic_slug = topic.replace(" ", "_")
        return (
            f"📚 ИСТОЧНИКИ ДЛЯ: {topic}\n\n"
            f"1️⃣ Wikipedia: https://ru.wikipedia.org/wiki/{topic_slug}\n"
            f"2️⃣ Britannica: https://www.britannica.com\n"
            f"3️⃣ Google Scholar: https://scholar.google.com\n"
            f"4️⃣ Archive.org: https://archive.org"
        )


# ==================== ОСНОВНОЙ КЛАСС БОТА ====================


class ContextMasterBot:
    """Telegram-бот историк"""

    def __init__(self):
        self.user_context: dict[str, list[dict]] = {}
        self.sources = DataSourceManager()
        logger.info("✅ Контекст-мастер инициализирован")

    # ------- GigaChat токен -------

    def get_gigachat_token(self) -> Optional[str]:
        """Получить токен GigaChat через OAuth"""
        try:
            headers = {
                "Authorization": f"Basic {GIGACHAT_API_KEY}",
                "RqUID": str(uuid.uuid4()),
                "Content-Type": "application/x-www-form-urlencoded",
            }
            payload = {"scope": GIGACHAT_AUTH_SCOPE}

            response = requests.post(
                GIGACHAT_AUTH_URL,
                headers=headers,
                data=payload,
                verify=False,
                timeout=30,
            )

            if response.status_code != 200:
                logger.error(f"❌ Ошибка токена: {response.status_code} | {response.text}")
                return None

            data = response.json()
            access_token = data.get("access_token")

            if not access_token:
                logger.error("❌ Токен не найден в ответе")
                return None

            logger.info("✅ Токен GigaChat получен")
            return access_token

        except Exception as e:
            logger.error(f"❌ Ошибка получения токена: {e}")
            return None

    # ------- GigaChat ответ -------

    def get_response_from_gigachat(self, user_message: str) -> str:
        """Получить ответ от GigaChat"""
        try:
            access_token = self.get_gigachat_token()
            if not access_token:
                return "❌ Не удалось получить токен GigaChat. Попробуй позже."

            full_prompt = (
                f"Пользователь спрашивает об историческом событии: «{user_message}».\n"
                f"Дай полный рассказ строго по структуре из system-промта, "
                f"без дополнительных вопросов пользователю и без перечисления вариантов."
            )

            messages = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": full_prompt},
            ]

            headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
            }

            payload = {
                "model": "GigaChat",
                "messages": messages,
                "temperature": 0.87,
                "max_tokens": 2000,
                "top_p": 0.2,
            }

            logger.info("📤 Запрос в GigaChat...")
            response = requests.post(
                GIGACHAT_API_URL,
                headers=headers,
                json=payload,
                verify=False,
                timeout=60,
            )

            if response.status_code != 200:
                logger.error(f"❌ GigaChat ошибка: {response.status_code} | {response.text}")
                return f"⚠️ Ошибка GigaChat: {response.status_code}"

            data = response.json()
            answer = (
                data.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "")
            )

            if not answer:
                logger.error("❌ Пустой ответ от GigaChat")
                return "Извини, я получил пустой ответ. Попробуй переформулировать вопрос."

            logger.info("✅ Ответ от GigaChat получен")
            return answer

        except Exception as e:
            logger.error(f"❌ Ошибка при обращении к GigaChat: {e}")
            return f"❌ Внутренняя ошибка: {str(e)}"

    # ------- handlers -------

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Команда /start"""
        user_id = update.effective_user.id
        self.user_context[str(user_id)] = []

        keyboard = [
            ["📚 История", "❓ Помощь"],
            ["📌 Источники"],
        ]
        reply_markup = ReplyKeyboardMarkup(
            keyboard,
            resize_keyboard=True,
            one_time_keyboard=False,
        )

        await update.message.reply_text(INITIAL_MENU_TEXT, reply_markup=reply_markup)

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Команда /help и /pomosh"""
        await update.message.reply_text(HELP_TEXT)

    async def handle_message(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """Обработчик всех текстовых сообщений"""
        if not update.message:
            return

        user_message = update.message.text.strip()
        logger.info(f"💬 Сообщение от пользователя: {user_message[:80]}")

        await update.message.chat.send_action("typing")

        # помощь
        if user_message in ("❓ Помощь", "/pomosh", "/help"):
            await self.help_command(update, context)
            return

        # запрос источников
        if user_message == "📌 Источники":
            await update.message.reply_text(
                "Напиши событие для списка источников:\nПример: источники Наполеон"
            )
            return

        if user_message.lower().startswith("источники"):
            event = (
                user_message.replace("источники", "")
                .replace("Источники", "")
                .strip()
            )
            sources_text = self.sources.format_sources(event)
            await update.message.reply_text(sources_text)
            return

        # основной запрос к GigaChat
        response = self.get_response_from_gigachat(user_message)

        # отправка длинных сообщений по частям
        max_length = 4096
        if len(response) > max_length:
            parts = response.split("\n\n")
            current_message = ""

            for part in parts:
                if len(current_message) + len(part) + 2 <= max_length:
                    current_message += part + "\n\n"
                else:
                    if current_message:
                        await update.message.reply_text(current_message)
                        await asyncio.sleep(0.5)
                    current_message = part + "\n\n"

            if current_message:
                await update.message.reply_text(current_message)
        else:
            await update.message.reply_text(response)

    # ------- запуск -------

    def run(self) -> None:
        """Запуск бота"""
        if not TELEGRAM_BOT_TOKEN or not GIGACHAT_API_KEY:
            logger.error("❌ Отсутствуют TELEGRAM_BOT_TOKEN или GIGACHAT_API_KEY")
            raise ValueError("Требуются TELEGRAM_BOT_TOKEN и GIGACHAT_API_KEY")

        logger.info("🚀 Контекст-мастер v2.0 запускается...")

        application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

        application.add_handler(CommandHandler("start", self.start))
        application.add_handler(CommandHandler("pomosh", self.help_command))  # /pomosh
        application.add_handler(CommandHandler("help", self.help_command))
        application.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message)
        )

        logger.info("✅ Бот готов к работе")
        application.run_polling()


if __name__ == "__main__":
    try:
        bot = ContextMasterBot()
        bot.run()
    except KeyboardInterrupt:
        logger.info("⛔ Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}")
        raise
