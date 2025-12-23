import textwrap

main_py_code = '''
import os
import logging
from typing import Optional
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import httpx
import json

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GIGACHAT_API_KEY = os.getenv("GIGACHAT_API_KEY")
GIGACHAT_AUTH_SCOPE = os.getenv("GIGACHAT_AUTH_SCOPE", "GIGACHAT_API_PERS")
GIGACHAT_API_URL = "https://gigachat.devices.sberbank.ru/api/v1"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

class HistoryStates(StatesGroup):
    waiting_for_event = State()
    waiting_for_analysis_type = State()
    waiting_for_event_input = State()

SYSTEM_PROMPT = """Tu - Kontekst-master..."""

async def get_gigachat_response(prompt: str, history: list = None) -> Optional[str]:
    if not GIGACHAT_API_KEY or not TELEGRAM_TOKEN:
        logger.error("Missing API keys")
        return None
    
    try:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": prompt})
        
        payload = {
            "model": "GigaChat-2",
            "messages": messages,
            "temperature": 0.7,
            "top_p": 0.95,
            "max_tokens": 2000,
            "stream": False
        }
        
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": f"Bearer {GIGACHAT_API_KEY}"
        }
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{GIGACHAT_API_URL}/chat/completions",
                json=payload,
                headers=headers
            )
            
            if response.status_code == 200:
                data = response.json()
                if "choices" in data and len(data["choices"]) > 0:
                    return data["choices"][0]["message"]["content"]
            else:
                logger.error(f"API Error ({response.status_code}): {response.text}")
                return None
    except Exception as e:
        logger.error(f"Error: {e}")
        return None

async def cmd_start(message: Message, state: FSMContext):
    welcome_text = """🎓 Hello! I'm Kontekst-Master!"""
    await message.answer(welcome_text, parse_mode="Markdown")
    await state.set_state(HistoryStates.waiting_for_event)

async def main():
    if not TELEGRAM_TOKEN:
        logger.error("Missing TELEGRAM_BOT_TOKEN")
        return
    
    logger.info("Starting bot...")
    bot = Bot(token=TELEGRAM_TOKEN)
    dp = Dispatcher()
    
    dp.message.register(cmd_start, Command("start"))
    
    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Error: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
'''

with open('main.py', 'w', encoding='utf-8') as f:
    f.write(main_py_code)

print("✅ main.py created successfully!")
