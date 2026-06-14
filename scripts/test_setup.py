"""
Проверка, что все установлено правильно
Запусти: python scripts/test_setup.py
"""

import sys
import os

# Добавляем путь к корню проекта
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_imports():
    """Проверяем, что все библиотеки установлены"""
    print("1. Проверка установки библиотек...")
    try:
        import sqlalchemy
        print(f"   ✅ SQLAlchemy {sqlalchemy.__version__}")
    except ImportError:
        print("   ❌ SQLAlchemy не установлен. Выполни: pip install SQLAlchemy")
        return False

    try:
        import pytest
        print(f"   ✅ pytest {pytest.__version__}")
    except ImportError:
        print("   ❌ pytest не установлен")
        return False

    return True


def test_database():
    """Проверяем создание базы данных"""
    print("\n2. Проверка базы данных...")
    try:
        from server.database.connection import db_connection
        from server.models.book import Book
        from server.models.user import User

        # Пробуем создать сессию
        session = db_connection.get_session()
        print("   ✅ Подключение к БД успешно")

        # Проверяем, что таблицы создались
        from sqlalchemy import inspect
        inspector = inspect(db_connection.engine)
        tables = inspector.get_table_names()
        print(f"   ✅ Таблицы в БД: {tables}")

        session.close()
        return True
    except Exception as e:
        print(f"   ❌ Ошибка: {e}")
        return False


def test_models():
    """Проверяем модели"""
    print("\n3. Проверка моделей...")
    try:
        from server.models.book import Book
        from server.models.user import User

        # Создаем тестовый объект книги
        test_book = Book(
            title="Война и мир",
            author="Лев Толстой",
            year=1869,
            isbn="978-5-17-114471-1",
            genre="Роман"
        )

        print(f"   ✅ Книга создана: {test_book}")
        print(f"   ✅ to_dict(): {test_book.to_dict()}")
        return True
    except Exception as e:
        print(f"   ❌ Ошибка: {e}")
        return False


if __name__ == "__main__":
    print("=" * 50)
    print("ПРОВЕРКА УСТАНОВКИ ПРОЕКТА")
    print("=" * 50)

    all_passed = True
    all_passed &= test_imports()
    all_passed &= test_database()
    all_passed &= test_models()

    print("\n" + "=" * 50)
    if all_passed:
        print("✅ ВСЕ ПРОВЕРКИ ПРОЙДЕНЫ! Можно продолжать.")
    else:
        print("❌ ЕСТЬ ОШИБКИ. Исправь их перед продолжением.")
    print("=" * 50)