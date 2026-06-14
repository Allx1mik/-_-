"""
Принудительное создание таблиц в базе данных
Запусти: python scripts/init_db.py
"""

import sys
import os

# Добавляем путь к корню проекта
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def init_database():
    print("=" * 50)
    print("ИНИЦИАЛИЗАЦИЯ БАЗЫ ДАННЫХ")
    print("=" * 50)

    # Удаляем старую БД если есть
    db_path = "server/data/books.db"
    if os.path.exists(db_path):
        os.remove(db_path)
        print(f"🗑️ Удалена старая БД: {db_path}")

    # Импортируем модели (это регистрирует их в SQLAlchemy)
    print("📦 Импорт моделей...")
    from server.models.user import User
    from server.models.book import Book

    # Импортируем Base из любой модели
    from server.models.book import Base

    # Создаем движок и таблицы
    from sqlalchemy import create_engine
    engine = create_engine(f'sqlite:///{db_path}', echo=True)

    print("🔨 Создание таблиц...")
    Base.metadata.create_all(bind=engine)

    # Проверяем результат
    from sqlalchemy import inspect
    inspector = inspect(engine)
    tables = inspector.get_table_names()

    print(f"\n📊 Результат:")
    if tables:
        print(f"✅ Созданы таблицы: {tables}")

        # Выводим структуру каждой таблицы
        for table in tables:
            columns = inspector.get_columns(table)
            print(f"\n📋 Таблица '{table}':")
            for col in columns:
                print(f"   - {col['name']} ({col['type']})")
    else:
        print("❌ Таблицы не созданы!")

    print("\n" + "=" * 50)


if __name__ == "__main__":
    init_database()