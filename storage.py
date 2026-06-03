"""
Хранилище задач в JSON-файле
Простое, без базы данных — идеально для начинающих
"""

import json
import os
from datetime import datetime
from config import TASKS_FILE


def load_tasks() -> dict:
    """Загружаем все задачи из файла"""
    if not os.path.exists(TASKS_FILE):
        return {}
    with open(TASKS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_tasks(tasks: dict):
    """Сохраняем задачи в файл"""
    with open(TASKS_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)


def get_user_tasks(user_id: int) -> list:
    """Получаем задачи конкретного пользователя"""
    tasks = load_tasks()
    return tasks.get(str(user_id), [])


def add_task(user_id: int, title: str, deadline: str = None) -> dict:
    """Добавляем новую задачу пользователю"""
    tasks = load_tasks()
    user_key = str(user_id)

    # Создаём список задач для нового пользователя
    if user_key not in tasks:
        tasks[user_key] = []

    # Формируем задачу
    task = {
        "id": len(tasks[user_key]) + 1,
        "title": title,
        "deadline": deadline,
        "done": False,
        "created_at": datetime.now().strftime("%d.%m.%Y %H:%M"),
    }

    tasks[user_key].append(task)
    save_tasks(tasks)
    return task


def mark_done(user_id: int, task_id: int) -> bool:
    """Отмечаем задачу как выполненную"""
    tasks = load_tasks()
    user_key = str(user_id)

    if user_key not in tasks:
        return False

    for task in tasks[user_key]:
        if task["id"] == task_id:
            task["done"] = True
            save_tasks(tasks)
            return True

    return False


def delete_task(user_id: int, task_id: int) -> bool:
    """Удаляем задачу"""
    tasks = load_tasks()
    user_key = str(user_id)

    if user_key not in tasks:
        return False

    before = len(tasks[user_key])
    tasks[user_key] = [t for t in tasks[user_key] if t["id"] != task_id]

    if len(tasks[user_key]) < before:
        save_tasks(tasks)
        return True

    return False
