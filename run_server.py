"""
Запуск сервера книг
Запуск: python run_server.py
"""

import sys
import os

# Добавляем корневую папку в путь
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from server.server import BookServer

if __name__ == "__main__":
    print("=" * 50)
    print("📚 ЗАПУСК СЕРВЕРА УПРАВЛЕНИЯ КНИГАМИ")
    print("=" * 50)

    server = BookServer()
    try:
        server.start()
    except KeyboardInterrupt:
        print("\n🛑 Остановка сервера...")
        server.stop()