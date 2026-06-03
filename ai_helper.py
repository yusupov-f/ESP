"""
ИИ-ассистент на базе Groq (бесплатно)
Помогает с задачами и генерирует мотивацию
"""

from groq import Groq
from config import GROQ_API_KEY

# Инициализируем клиент
client = Groq(api_key=GROQ_API_KEY)

# Системный промпт — личность бота
SYSTEM_PROMPT = """Ты — дружелюбный ИИ-ассистент в Telegram-боте для управления задачами.

Твои правила:
- Отвечай КОРОТКО (2-4 предложения максимум)
- Будь тёплым и поддерживающим
- Используй эмодзи умеренно
- Говори только по-русски
- Помогай с задачами, дедлайнами и мотивацией
- Если видишь список задач пользователя — учитывай их в ответе
- Никогда не придумывай задачи которых нет в списке"""


def ask_ai(user_message: str, tasks: list = None) -> str:
    """
    Отправляем вопрос в Groq и получаем ответ
    tasks — список задач пользователя для контекста
    """

    # Формируем контекст задач если есть
    tasks_context = ""
    if tasks:
        active = [t for t in tasks if not t["done"]]
        if active:
            tasks_context = "\n\nАктивные задачи пользователя:\n"
            for t in active:
                deadline = f" (дедлайн: {t['deadline']})" if t.get("deadline") else ""
                tasks_context += f"- {t['title']}{deadline}\n"

    # Финальный промпт с контекстом
    full_system = SYSTEM_PROMPT + tasks_context

    try:
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",  # бесплатная быстрая модель
            messages=[
                {"role": "system", "content": full_system},
                {"role": "user", "content": user_message},
            ],
            max_tokens=300,
            temperature=0.8,
        )
        return response.choices[0].message.content

    except Exception as e:
        return f"ИИ временно недоступен 😔 Попробуй позже.\n(Ошибка: {str(e)[:50]})"


def generate_morning_message(tasks: list) -> str:
    """
    Генерируем утреннее мотивационное сообщение с учётом задач
    """
    active = [t for t in tasks if not t["done"]]

    if not active:
        prompt = "Поприветствуй пользователя утром, скажи что у него нет активных задач и пожелай продуктивного дня."
    else:
        tasks_str = "\n".join(
            [f"- {t['title']}" + (f" (дедлайн: {t['deadline']})" if t.get("deadline") else "")
             for t in active]
        )
        prompt = f"""Доброе утро! Напиши короткое мотивационное сообщение пользователю.
У него есть задачи:
{tasks_str}

Упомяни ближайшие дедлайны если они есть. Будь тёплым и заряжающим на день."""

    return ask_ai(prompt)
