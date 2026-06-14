"""
Модель User - описывает пользователя системы
Упрощенная версия без сложных зависимостей
"""

from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime

# Не создаем Base здесь, получим из book.py
class User:
    pass