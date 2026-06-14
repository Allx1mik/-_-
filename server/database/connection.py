"""
Управление подключением к базе данных
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from server.config import ServerConfig
import sqlite3
import os


class DatabaseConnection:
    """Подключение к БД (Singleton)"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        """Инициализация"""
        # Создаем папку для БД
        os.makedirs(os.path.dirname(ServerConfig.DB_PATH), exist_ok=True)

        # Создаем движок
        self.engine = create_engine(
            f'sqlite:///{ServerConfig.DB_PATH}',
            echo=False,
            connect_args={'check_same_thread': False}
        )

        # Импортируем модели и создаем таблицы
        from server.models.models import Base

        # Создаем таблицы
        Base.metadata.create_all(self.engine)

        # Проверяем результат
        from sqlalchemy import inspect
        inspector = inspect(self.engine)
        tables = inspector.get_table_names()
        print(f"✅ Таблицы созданы: {tables}")

        # Создаем фабрику сессий
        self.SessionLocal = sessionmaker(bind=self.engine)

    def get_session(self):
        """Получить сессию ORM"""
        return self.SessionLocal()

    def get_raw_connection(self):
        """Получить сырое SQLite соединение"""
        return sqlite3.connect(ServerConfig.DB_PATH)

    def close(self):
        """Закрыть соединение"""
        if self.engine:
            self.engine.dispose()


# Глобальный экземпляр
db_connection = DatabaseConnection()