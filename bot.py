"""
🤖 Deadline & Motivation Bot
Telegram-бот для управления задачами и мотивации
"""

import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN
from handlers import router
from scheduler import daily_reminder_loop

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def main():
    """Запускаем бота и планировщик одновременно"""
    bot = Bot(token=BOT_TOKEN)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    dp.include_router(router)

    logger.info("🚀 Бот запущен!")
    logger.info("⏰ Ежедневные напоминания в 9:00")

    # Запускаем бота И планировщик параллельно
    await asyncio.gather(
        dp.start_polling(bot),
        daily_reminder_loop(bot),
    )


if __name__ == "__main__":
    asyncio.run(main())
