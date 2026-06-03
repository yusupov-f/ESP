"""
Конфигурация бота
"""

import os

# Токен бота от @BotFather
BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

# API ключ Groq (бесплатно на console.groq.com)
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "YOUR_GROQ_API_KEY_HERE")

# Файл для хранения задач
TASKS_FILE = "tasks.json"
