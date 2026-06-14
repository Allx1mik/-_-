"""
Протокол обмена между клиентом и сервером
Формат: JSON
"""

import json
from enum import Enum
from dataclasses import dataclass
from typing import Optional, Any


class Command(str, Enum):
    """Все доступные команды"""
    # Авторизация
    LOGIN = "LOGIN"
    REGISTER = "REGISTER"
    LOGOUT = "LOGOUT"

    # CRUD для книг
    ADD_BOOK = "ADD_BOOK"
    GET_BOOKS = "GET_BOOKS"
    GET_BOOK = "GET_BOOK"
    UPDATE_BOOK = "UPDATE_BOOK"
    DELETE_BOOK = "DELETE_BOOK"

    # Поиск
    SEARCH_BOOKS = "SEARCH_BOOKS"

    # Админ команды
    ADMIN_GET_USERS = "ADMIN_GET_USERS"
    ADMIN_GET_USER_LOGS = "ADMIN_GET_USER_LOGS"
    ADMIN_GET_ALL_LOGS = "ADMIN_GET_ALL_LOGS"
    ADMIN_BLOCK_USER = "ADMIN_BLOCK_USER"
    ADMIN_UNBLOCK_USER = "ADMIN_UNBLOCK_USER"
    ADMIN_DELETE_USER = "ADMIN_DELETE_USER"
    ADMIN_UPDATE_ROLE = "ADMIN_UPDATE_ROLE"


class ResponseStatus(str, Enum):
    """Статусы ответов"""
    SUCCESS = "SUCCESS"
    ERROR = "ERROR"
    AUTH_REQUIRED = "AUTH_REQUIRED"


@dataclass
class Request:
    """Запрос от клиента"""
    command: str
    token: Optional[str] = None
    data: Optional[dict] = None

    def to_json(self) -> str:
        return json.dumps({
            'command': self.command,
            'token': self.token,
            'data': self.data
        }, ensure_ascii=False)

    @classmethod
    def from_json(cls, json_str: str) -> 'Request':
        json_str = json_str.strip()
        data = json.loads(json_str)
        return cls(
            command=data['command'],
            token=data.get('token'),
            data=data.get('data')
        )


@dataclass
class Response:
    """Ответ от сервера"""
    status: str
    message: str = ""
    data: Any = None

    def to_json(self) -> str:
        return json.dumps({
            'status': self.status,
            'message': self.message,
            'data': self.data
        }, ensure_ascii=False)

    @classmethod
    def from_json(cls, json_str: str) -> 'Response':
        # Очищаем строку и берем только первый JSON объект
        json_str = json_str.strip()
        if json_str.startswith('{'):
            brace_count = 0
            end_pos = 0
            for i, ch in enumerate(json_str):
                if ch == '{':
                    brace_count += 1
                elif ch == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        end_pos = i + 1
                        break
            if end_pos > 0:
                json_str = json_str[:end_pos]

        data = json.loads(json_str)
        return cls(
            status=data['status'],
            message=data.get('message', ''),
            data=data.get('data')
        )