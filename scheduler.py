"""
Планировщик ежедневных напоминаний в 9:00
Каждое утро ИИ пишет мотивацию с учётом задач
"""

import asyncio
from datetime import datetime, timedelta
from aiogram import Bot

import storage
from ai_helper import generate_morning_message


async def send_morning_reminders(bot: Bot):
    """
    Отправляем утреннее сообщение всем пользователям у кого есть задачи
    """
    all_tasks = storage.load_tasks()

    for user_id, tasks in all_tasks.items():
        # Пропускаем если нет задач
        if not tasks:
            continue

        try:
            # ИИ генерирует персональное утреннее сообщение
            message = generate_morning_message(tasks)
            await bot.send_message(int(user_id), f"🌅 Доброе утро!\n\n{message}")
            await asyncio.sleep(0.1)  # небольшая пауза между отправками
        except Exception:
            pass  # пользователь заблокировал бота — пропускаем


async def wait_until_9am() -> float:
    """
    Считаем сколько секунд до следующих 9:00 утра
    """
    now = datetime.now()
    next_9am = now.replace(hour=9, minute=0, second=0, microsecond=0)

    # Если уже прошло 9:00 — ждём до завтра
    if now >= next_9am:
        next_9am += timedelta(days=1)

    return (next_9am - now).total_seconds()


async def daily_reminder_loop(bot: Bot):
    """
    Бесконечный цикл: ждёт 9:00 → отправляет → ждёт следующего дня
    """
    while True:
        seconds = await wait_until_9am()
        print(f"⏰ Следующее напоминание через {seconds/3600:.1f} часов")
        await asyncio.sleep(seconds)
        await send_morning_reminders(bot)
