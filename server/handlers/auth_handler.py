"""
Обработчик авторизации (логин, регистрация, выход)
"""

from server.database.dao import UserDAO
from server.security.hasher import SimpleHasher
from server.security.session_manager import SessionManager


class AuthHandler:
    """Обрабатывает запросы на авторизацию"""

    def __init__(self):
        self.user_dao = UserDAO()
        self.hasher = SimpleHasher()
        self.session_manager = SessionManager()

    def register(self, username: str, password: str) -> tuple:
        """
        Регистрация нового пользователя

        Returns:
            tuple: (success: bool, message: str, token: str or None)
        """
        # Проверяем, что username и password не пустые
        if not username or not password:
            return False, "Логин и пароль не могут быть пустыми", None

        if len(password) < 4:
            return False, "Пароль должен быть не менее 4 символов", None

        # Проверяем, существует ли пользователь
        existing_user = self.user_dao.get_user_by_username_sql(username)
        if existing_user:
            return False, "Пользователь с таким логином уже существует", None

        # Хешируем пароль
        password_hash = self.hasher.hash_password(password)

        # Добавляем пользователя
        success = self.user_dao.add_user_sql(username, password_hash)

        if success:
            return True, "Регистрация успешна", None
        else:
            return False, "Ошибка при создании пользователя", None

    def login(self, username: str, password: str) -> tuple:
        """
        Вход пользователя в систему

        Returns:
            tuple: (success: bool, message: str, token: str or None)
        """
        # Ищем пользователя
        user = self.user_dao.get_user_by_username_sql(username)

        if not user:
            return False, "Неверный логин или пароль", None

        # user имеет структуру: (id, username, password_hash, created_at, last_login)
        user_id = user[0]
        stored_hash = user[2]

        # Отладка: выводим хеши для проверки
        print(f"🔐 Отладка: введенный пароль '{password}'")
        print(f"🔐 Отладка: хеш пароля = {self.hasher.hash_password(password)}")
        print(f"🔐 Отладка: хеш из БД   = {stored_hash}")

        # Проверяем пароль
        if self.hasher.verify_password(password, stored_hash):
            # Создаем сессию
            token = self.session_manager.create_session(user_id)
            return True, "Вход выполнен успешно", token
        else:
            return False, "Неверный логин или пароль", None

    def logout(self, token: str) -> tuple:
        """Выход пользователя"""
        if self.session_manager.destroy_session(token):
            return True, "Выход выполнен"
        else:
            return False, "Сессия не найдена"

    def validate_token(self, token: str):
        """Проверяет валидность токена"""
        user_id = self.session_manager.validate_session(token)
        return user_id