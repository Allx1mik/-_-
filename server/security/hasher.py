"""
Модуль для хеширования паролей
Использует SHA-256 (требование задания)
"""

import hashlib
import secrets
import string


class PasswordHasher:
    """
    Класс для безопасного хеширования паролей
    Использует SHA-256 + соль (salt) для повышения безопасности
    """

    @staticmethod
    def generate_salt(length: int = 32) -> str:
        """
        Генерирует случайную соль (salt)
        Соль - это случайные данные, которые добавляются к паролю перед хешированием
        Это защищает от атак по радужным таблицам
        """
        alphabet = string.ascii_letters + string.digits
        salt = ''.join(secrets.choice(alphabet) for _ in range(length))
        return salt

    @staticmethod
    def hash_password(password: str, salt: str = None) -> tuple:
        """
        Хеширует пароль с солью

        Args:
            password: пароль в открытом виде
            salt: соль (если не указана, генерируется новая)

        Returns:
            tuple: (хеш_пароля, соль)
        """
        if salt is None:
            salt = PasswordHasher.generate_salt()

        # Добавляем соль к паролю
        salted_password = password + salt

        # Хешируем SHA-256
        hash_obj = hashlib.sha256(salted_password.encode('utf-8'))
        password_hash = hash_obj.hexdigest()

        return password_hash, salt

    @staticmethod
    def verify_password(password: str, stored_hash: str, salt: str) -> bool:
        """
        Проверяет, соответствует ли пароль хешу

        Args:
            password: пароль для проверки
            stored_hash: сохраненный хеш из БД
            salt: соль, использованная при хешировании

        Returns:
            bool: True если пароль правильный
        """
        # Хешируем введенный пароль с той же солью
        computed_hash, _ = PasswordHasher.hash_password(password, salt)

        # Сравниваем хеши
        return computed_hash == stored_hash


# Простая версия (без соли - для начала, потом заменим на полную)
class SimpleHasher:
    """
    Упрощенная версия хеширования (только SHA-256, без соли)
    Используется для первого тестирования
    """

    @staticmethod
    def hash_password(password: str) -> str:
        """Простое хеширование пароля SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()

    @staticmethod
    def verify_password(password: str, hashed: str) -> bool:
        """Проверка пароля"""
        return SimpleHasher.hash_password(password) == hashed