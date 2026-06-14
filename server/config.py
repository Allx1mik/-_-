"""
Конфигурация сервера
Здесь хранятся все настройки: пути, порты, параметры
"""

import os


class ServerConfig:
    """Класс с настройками сервера"""

    # Сетевые настройки
    HOST = 'localhost'  # Адрес (localhost = твой компьютер)
    PORT = 8888  # Порт (как дверь для подключений)
    BUFFER_SIZE = 8192  # Размер буфера для приема данных (8 KB)

    # Настройки базы данных
    # Получаем путь к текущей папке и создаем путь к файлу БД
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DB_PATH = os.path.join(BASE_DIR, 'data', 'books.db')

    # Убеждаемся, что папка data существует
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    # Настройки безопасности
    SALT_LENGTH = 32  # Длина соли для хеширования
    TOKEN_EXPIRY_HOURS = 24  # Токен авторизации живет 24 часа

    # Настройки логирования
    LOG_LEVEL = 'INFO'  # Уровень логирования (DEBUG, INFO, WARNING, ERROR)
    LOG_FILE = os.path.join(BASE_DIR, 'logs', 'server.log')

    # Создаем папку для логов
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)