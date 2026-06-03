"""
Обработчики команд бота
/start, /add, /tasks, /done, /ai, /help
"""

from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

import storage
from ai_helper import ask_ai

router = Router()


class AddTaskStates(StatesGroup):
    waiting_for_title = State()
    waiting_for_deadline = State()


# --- /start ---
@router.message(CommandStart())
async def cmd_start(message: Message):
    name = message.from_user.first_name or "друг"
    await message.answer(
        f"Привет, {name}! 👋\n\n"
        "Я помогу не забыть о важных задачах 📋\n\n"
        "➕ /add — добавить задачу\n"
        "📋 /tasks — список задач\n"
        "✅ /done — выполнить задачу\n"
        "🤖 /ai — спросить ИИ-ассистента\n"
        "❓ /help — помощь\n\n"
        "Каждое утро в 9:00 — мотивация от ИИ с учётом твоих задач 🌅\n\n"
        "Начнём? 🚀"
    )


# --- /help ---
@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "📌 Список команд:\n\n"
        "/add — добавить задачу\n"
        "/tasks — список задач\n"
        "/done — выполнить задачу\n"
        "/ai — спросить ИИ-ассистента\n"
        "/help — справка\n\n"
        "Каждое утро в 9:00 — мотивация от ИИ 🌅"
    )


# --- /add шаг 1 ---
@router.message(Command("add"))
async def cmd_add(message: Message, state: FSMContext):
    await message.answer("📝 Напиши название задачи:")
    await state.set_state(AddTaskStates.waiting_for_title)


# --- /add шаг 2 ---
@router.message(AddTaskStates.waiting_for_title)
async def process_title(message: Message, state: FSMContext):
    title = message.text.strip()
    if not title:
        await message.answer("Напиши название задачи 👇")
        return
    await state.update_data(title=title)
    await message.answer(
        "⏰ Укажи дедлайн (например: 25.12 18:00)\n"
        "Или напиши «нет» если дедлайна нет"
    )
    await state.set_state(AddTaskStates.waiting_for_deadline)


# --- /add шаг 3 ---
@router.message(AddTaskStates.waiting_for_deadline)
async def process_deadline(message: Message, state: FSMContext):
    deadline_text = message.text.strip()
    data = await state.get_data()
    title = data["title"]
    deadline = None if deadline_text.lower() in ("нет", "no", "-") else deadline_text

    task = storage.add_task(message.from_user.id, title, deadline)
    deadline_str = f"\n⏰ Дедлайн: {task['deadline']}" if task["deadline"] else ""

    tasks = storage.get_user_tasks(message.from_user.id)
    ai_comment = ask_ai(
        f"Пользователь добавил задачу: '{title}'"
        f"{f' с дедлайном {deadline}' if deadline else ''}. "
        "Скажи что-то мотивирующее. Очень коротко — 1-2 предложения.",
        tasks
    )

    await message.answer(
        f"Задача добавлена ✅\n\n"
        f"📌 {task['title']}{deadline_str}\n\n"
        f"🤖 {ai_comment}"
    )
    await state.clear()


# --- /tasks ---
@router.message(Command("tasks"))
async def cmd_tasks(message: Message):
    user_tasks = storage.get_user_tasks(message.from_user.id)

    if not user_tasks:
        await message.answer("У тебя пока нет задач 🙂\nДобавь первую: /add")
        return

    active = [t for t in user_tasks if not t["done"]]
    done = [t for t in user_tasks if t["done"]]
    text = "📋 Твои задачи:\n\n"

    if active:
        text += "🔥 Активные:\n"
        for task in active:
            deadline_str = f" | ⏰ {task['deadline']}" if task["deadline"] else ""
            text += f"  {task['id']}. {task['title']}{deadline_str}\n"

    if done:
        text += "\n✅ Выполненные:\n"
        for task in done:
            text += f"  {task['id']}. {task['title']} ✓\n"

    text += f"\n{'Все задачи выполнены! 🎉' if not active else f'Осталось: {len(active)} 💪'}"
    await message.answer(text)


# --- /done ---
@router.message(Command("done"))
async def cmd_done(message: Message):
    user_tasks = storage.get_user_tasks(message.from_user.id)
    active = [t for t in user_tasks if not t["done"]]

    if not active:
        await message.answer("Нет активных задач! Добавь новую: /add 😊")
        return

    text = "Какую задачу выполнил? Напиши номер:\n\n"
    for task in active:
        deadline_str = f" | ⏰ {task['deadline']}" if task["deadline"] else ""
        text += f"  {task['id']}. {task['title']}{deadline_str}\n"
    await message.answer(text)


# --- Номер задачи ---
@router.message(F.text.regexp(r"^\d+$"))
async def process_done_number(message: Message):
    task_id = int(message.text.strip())
    user_tasks = storage.get_user_tasks(message.from_user.id)
    task = next((t for t in user_tasks if t["id"] == task_id), None)
    success = storage.mark_done(message.from_user.id, task_id)

    if success and task:
        remaining = storage.get_user_tasks(message.from_user.id)
        ai_comment = ask_ai(
            f"Пользователь выполнил задачу: '{task['title']}'. "
            "Поздравь коротко и мотивируй на следующие.",
            remaining
        )
        await message.answer(f"Задача #{task_id} выполнена! ✅\n\n🤖 {ai_comment}")
    else:
        await message.answer(f"Задача #{task_id} не найдена 🤔\nПроверь номер: /tasks")


# --- /ai ---
@router.message(Command("ai"))
async def cmd_ai(message: Message):
    await message.answer(
        "🤖 Спрашивай! Помогу с задачами, планированием или просто поддержу 💪\n"
        "Просто напиши свой вопрос:"
    )


# --- Любое текстовое сообщение — отвечает ИИ ---
@router.message(F.text & ~F.text.startswith("/"))
async def handle_free_text(message: Message):
    text = message.text.lower()

    # Собираем задачи для контекста
    tasks = storage.get_user_tasks(message.from_user.id)

    # Если устал — специальный промпт
    if any(w in text for w in ["устал", "лень", "не хочу", "скучно", "надоело"]):
        response = ask_ai(
            f"Пользователь говорит: '{message.text}'. "
            "Поддержи тепло и мотивируй продолжать. Коротко.",
            tasks
        )
    else:
        response = ask_ai(message.text, tasks)

    await message.answer(f"🤖 {response}")
