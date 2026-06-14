"""
Управление сессиями пользователей
Хранит активные токены авторизации
"""

import hashlib
import time
from datetime import datetime, timedelta
from typing import Optional, Dict
import secrets


class SessionManager:
    """
    Управляет сессиями авторизации
    Каждый успешный вход получает уникальный токен
    """

    def __init__(self):
        # Хранилище активных сессий: token -> {'user_id': int, 'expires_at': datetime}
        self._sessions: Dict[str, dict] = {}
        self._token_expiry_hours = 24

    def create_session(self, user_id: int) -> str:
        """
        Создает новую сессию для пользователя
        Возвращает уникальный токен
        """
        # Генерируем случайный токен
        token = secrets.token_hex(32)

        # Устанавливаем время истечения
        expires_at = datetime.now() + timedelta(hours=self._token_expiry_hours)

        # Сохраняем сессию
        self._sessions[token] = {
            'user_id': user_id,
            'expires_at': expires_at,
            'created_at': datetime.now()
        }

        # Очищаем просроченные сессии
        self._clean_expired()

        return token

    def validate_session(self, token: str) -> Optional[int]:
        """
        Проверяет валидность токена
        Возвращает user_id если токен валиден, иначе None
        """
        if token not in self._sessions:
            return None

        session = self._sessions[token]

        # Проверяем не истекла ли сессия
        if datetime.now() > session['expires_at']:
            # Удаляем просроченную сессию
            del self._sessions[token]
            return None

        return session['user_id']

    def destroy_session(self, token: str) -> bool:
        """Уничтожает сессию (выход пользователя)"""
        if token in self._sessions:
            del self._sessions[token]
            return True
        return False

    def _clean_expired(self):
        """Удаляет все просроченные сессии"""
        now = datetime.now()
        expired_tokens = [
            token for token, session in self._sessions.items()
            if now > session['expires_at']
        ]
        for token in expired_tokens:
            del self._sessions[token]

    def get_active_sessions_count(self) -> int:
        """Возвращает количество активных сессий"""
        self._clean_expired()
        return len(self._sessions)