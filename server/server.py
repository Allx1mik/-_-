"""
TCP Сервер для обработки запросов от клиентов
"""

import socket
import threading
import json
import signal
import sys
from typing import Optional
from datetime import datetime

from common.protocol import Request, Response, ResponseStatus, Command
from server.database.dao import BookDAO, UserDAO, UserLogDAO
from server.database.connection import db_connection
from server.handlers.auth_handler import AuthHandler
from server.models.models import User


class BookServer:
    """TCP сервер для управления книгами"""

    def __init__(self, host='localhost', port=8888):
        self.host = host
        self.port = port
        self.server_socket = None
        self.running = False

        self.book_dao = BookDAO()
        self.user_dao = UserDAO()
        self.auth_handler = AuthHandler()
        self.db = db_connection
        self.log_dao = UserLogDAO()

    def start(self):
        """Запуск сервера"""
        def signal_handler(sig, frame):
            print("\n🛑 Получен сигнал остановки...")
            self.stop()
            sys.exit(0)

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5)
        self.running = True

        print("=" * 50)
        print("📚 ЗАПУСК СЕРВЕРА УПРАВЛЕНИЯ КНИГАМИ")
        print("=" * 50)
        print(f"🚀 Сервер запущен на {self.host}:{self.port}")
        print(f"📡 Ожидание подключений...")
        print(f"💡 Для остановки нажмите Ctrl+C")

        while self.running:
            try:
                self.server_socket.settimeout(1.0)
                try:
                    client_socket, address = self.server_socket.accept()
                    print(f"🔗 Подключен клиент: {address}")

                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, address)
                    )
                    client_thread.daemon = True
                    client_thread.start()
                except socket.timeout:
                    continue
                except OSError:
                    break
            except Exception as e:
                if self.running:
                    print(f"❌ Ошибка при подключении: {e}")

    def handle_client(self, client_socket: socket.socket, address: tuple):
        """Обработка одного клиента"""
        while self.running:
            try:
                data = client_socket.recv(4096).decode('utf-8')
                if not data:
                    break

                request = Request.from_json(data.strip())
                print(f"📨 Получена команда: {request.command} от {address}")

                response = self.process_request(request)
                client_socket.send(response.to_json().encode('utf-8'))

            except json.JSONDecodeError as e:
                print(f"❌ Ошибка парсинга JSON: {e}")
                error_response = Response(
                    status=ResponseStatus.ERROR,
                    message="Неверный формат запроса"
                )
                try:
                    client_socket.send(error_response.to_json().encode('utf-8'))
                except:
                    pass
            except Exception as e:
                print(f"❌ Ошибка обработки: {e}")
                break

        client_socket.close()
        print(f"🔌 Клиент {address} отключен")

    def is_user_blocked(self, user_id: int) -> tuple:
        """Проверяет, заблокирован ли пользователь"""
        session = self.db.get_session()
        try:
            user = session.query(User).filter(User.id == user_id).first()
            if user:
                return user.is_blocked, user.role
            return False, None
        finally:
            session.close()

    def process_request(self, request: Request) -> Response:
        """Обработка запроса"""

        if request.command == Command.REGISTER:
            return self.handle_register(request)

        if request.command == Command.LOGIN:
            return self.handle_login(request)

        if not request.token:
            return Response(
                status=ResponseStatus.AUTH_REQUIRED,
                message="Требуется авторизация"
            )

        user_id = self.auth_handler.validate_token(request.token)
        if not user_id:
            return Response(
                status=ResponseStatus.AUTH_REQUIRED,
                message="Недействительный токен"
            )

        is_blocked, role = self.is_user_blocked(user_id)

        admin_commands = [
            Command.ADMIN_GET_USERS, Command.ADMIN_GET_ALL_LOGS,
            Command.ADMIN_BLOCK_USER, Command.ADMIN_UNBLOCK_USER,
            Command.ADMIN_DELETE_USER, Command.ADMIN_UPDATE_ROLE
        ]

        if is_blocked and request.command not in admin_commands:
            self.log_dao.add_log(user_id, "Попытка действия",
                                f"Заблокированный пользователь пытался выполнить: {request.command}")
            return Response(
                status=ResponseStatus.ERROR,
                message="❌ Ваш аккаунт заблокирован. Обратитесь к администратору."
            )

        if request.command == Command.LOGOUT:
            return self.handle_logout(request, user_id)
        elif request.command == Command.ADD_BOOK:
            return self.handle_add_book(request, user_id)
        elif request.command == Command.GET_BOOKS:
            return self.handle_get_books(request, user_id)
        elif request.command == Command.GET_BOOK:
            return self.handle_get_book(request, user_id)
        elif request.command == Command.UPDATE_BOOK:
            return self.handle_update_book(request, user_id)
        elif request.command == Command.DELETE_BOOK:
            return self.handle_delete_book(request, user_id)
        elif request.command == Command.SEARCH_BOOKS:
            return self.handle_search_books(request, user_id)
        elif request.command == Command.ADMIN_GET_USERS:
            return self.handle_admin_get_users(request, user_id)
        elif request.command == Command.ADMIN_GET_ALL_LOGS:
            return self.handle_admin_get_all_logs(request, user_id)
        elif request.command == Command.ADMIN_BLOCK_USER:
            return self.handle_admin_block_user(request, user_id)
        elif request.command == Command.ADMIN_UNBLOCK_USER:
            return self.handle_admin_unblock_user(request, user_id)
        elif request.command == Command.ADMIN_DELETE_USER:
            return self.handle_admin_delete_user(request, user_id)
        elif request.command == Command.ADMIN_UPDATE_ROLE:
            return self.handle_admin_update_role(request, user_id)
        else:
            return Response(
                status=ResponseStatus.ERROR,
                message=f"Неизвестная команда: {request.command}"
            )

    def handle_register(self, request: Request) -> Response:
        """Регистрация"""
        username = request.data.get('username')
        password = request.data.get('password')
        success, message, _ = self.auth_handler.register(username, password)
        return Response(
            status=ResponseStatus.SUCCESS if success else ResponseStatus.ERROR,
            message=message
        )

    def handle_login(self, request: Request) -> Response:
        """Вход в систему"""
        username = request.data.get('username')
        password = request.data.get('password')

        success, message, token = self.auth_handler.login(username, password)

        role = None
        user_id = None
        if success and token:
            user_id = self.auth_handler.validate_token(token)
            if user_id:
                session = self.db.get_session()
                user = session.query(User).filter(User.id == user_id).first()
                if user:
                    role = user.role
                    if user.is_blocked:
                        session.close()
                        return Response(
                            status=ResponseStatus.ERROR,
                            message="❌ Ваш аккаунт заблокирован. Обратитесь к администратору."
                        )
                    user.last_login = datetime.now()
                    session.commit()
                session.close()
                self.log_dao.add_log(user_id, "Вход в систему", f"Вход выполнен")

        return Response(
            status=ResponseStatus.SUCCESS if success else ResponseStatus.ERROR,
            message=message,
            data={'token': token, 'role': role} if token else None
        )

    def handle_logout(self, request: Request, user_id: int = None) -> Response:
        """Выход из системы"""
        if user_id is None:
            user_id = self.auth_handler.validate_token(request.token)

        success, message = self.auth_handler.logout(request.token)

        if success and user_id:
            self.log_dao.add_log(user_id, "Выход из системы", f"Выход выполнен")

        return Response(
            status=ResponseStatus.SUCCESS if success else ResponseStatus.ERROR,
            message=message
        )

    def handle_add_book(self, request: Request, user_id: int) -> Response:
        """Добавление книги"""
        data = request.data
        book_id = self.book_dao.add_book_orm(
            title=data['title'],
            author=data['author'],
            year=data.get('year'),
            isbn=data.get('isbn'),
            genre=data.get('genre'),
            user_id=user_id
        )
        self.log_dao.add_log(user_id, "Добавление книги", f"Добавлена книга: {data['title']}")
        return Response(
            status=ResponseStatus.SUCCESS,
            message="Книга добавлена",
            data={'book_id': book_id}
        )

    def handle_get_books(self, request: Request, user_id: int) -> Response:
        """Получение всех книг"""
        books = self.book_dao.get_all_books_orm(user_id)
        return Response(
            status=ResponseStatus.SUCCESS,
            data={'books': books}
        )

    def handle_get_book(self, request: Request, user_id: int) -> Response:
        """Получение одной книги"""
        book_id = request.data.get('book_id')
        book = self.book_dao.get_book_by_id_orm(book_id)
        if book and book['user_id'] == user_id:
            return Response(status=ResponseStatus.SUCCESS, data={'book': book})
        else:
            return Response(status=ResponseStatus.ERROR, message="Книга не найдена")

    def handle_update_book(self, request: Request, user_id: int) -> Response:
        """Обновление книги"""
        book_id = request.data.get('book_id')
        book = self.book_dao.get_book_by_id_orm(book_id)
        if not book or book['user_id'] != user_id:
            return Response(status=ResponseStatus.ERROR, message="Книга не найдена")

        update_data = {k: v for k, v in request.data.items() if k != 'book_id'}
        success = self.book_dao.update_book_orm(book_id, **update_data)

        if success:
            self.log_dao.add_log(user_id, "Обновление книги", f"Обновлена книга ID: {book_id}")

        return Response(
            status=ResponseStatus.SUCCESS if success else ResponseStatus.ERROR,
            message="Книга обновлена" if success else "Ошибка обновления"
        )

    def handle_delete_book(self, request: Request, user_id: int) -> Response:
        """Удаление книги"""
        book_id = request.data.get('book_id')
        book = self.book_dao.get_book_by_id_orm(book_id)
        if not book or book['user_id'] != user_id:
            return Response(status=ResponseStatus.ERROR, message="Книга не найдена")

        success = self.book_dao.delete_book_orm(book_id)

        if success:
            self.log_dao.add_log(user_id, "Удаление книги", f"Удалена книга ID: {book_id}")

        return Response(
            status=ResponseStatus.SUCCESS if success else ResponseStatus.ERROR,
            message="Книга удалена" if success else "Ошибка удаления"
        )

    def handle_search_books(self, request: Request, user_id: int) -> Response:
        """Поиск книг"""
        filter_by = request.data.get('filter_by')
        value = request.data.get('value')
        books = self.book_dao.search_books_orm(filter_by, value, user_id)
        return Response(
            status=ResponseStatus.SUCCESS,
            data={'books': books, 'count': len(books)}
        )

    def handle_admin_get_users(self, request: Request, user_id: int) -> Response:
        """Получить всех пользователей (только для админа)"""
        session = self.db.get_session()
        user = session.query(User).filter(User.id == user_id).first()
        session.close()

        if user.role != 'admin':
            return Response(status=ResponseStatus.ERROR, message="Нет прав доступа")

        users = self.user_dao.get_all_users_orm()
        return Response(status=ResponseStatus.SUCCESS, data={'users': users})

    def handle_admin_get_all_logs(self, request: Request, user_id: int) -> Response:
        """Получить все логи (только для админа)"""
        session = self.db.get_session()
        user = session.query(User).filter(User.id == user_id).first()
        session.close()

        if user.role != 'admin':
            return Response(status=ResponseStatus.ERROR, message="Нет прав доступа")

        logs = self.log_dao.get_all_logs(200)
        return Response(status=ResponseStatus.SUCCESS, data={'logs': logs})

    def handle_admin_block_user(self, request: Request, user_id: int) -> Response:
        """Заблокировать пользователя"""
        session = self.db.get_session()
        user = session.query(User).filter(User.id == user_id).first()
        session.close()

        if user.role != 'admin':
            return Response(status=ResponseStatus.ERROR, message="Нет прав доступа")

        target_user_id = request.data.get('target_user_id')
        success = self.user_dao.block_user_sql(target_user_id, True)

        if success:
            self.log_dao.add_log(user_id, "Блокировка пользователя", f"Заблокирован пользователь ID: {target_user_id}")

        return Response(status=ResponseStatus.SUCCESS if success else ResponseStatus.ERROR)

    def handle_admin_unblock_user(self, request: Request, user_id: int) -> Response:
        """Разблокировать пользователя"""
        session = self.db.get_session()
        user = session.query(User).filter(User.id == user_id).first()
        session.close()

        if user.role != 'admin':
            return Response(status=ResponseStatus.ERROR, message="Нет прав доступа")

        target_user_id = request.data.get('target_user_id')
        success = self.user_dao.block_user_sql(target_user_id, False)

        if success:
            self.log_dao.add_log(user_id, "Разблокировка пользователя",
                                 f"Разблокирован пользователь ID: {target_user_id}")

        return Response(status=ResponseStatus.SUCCESS if success else ResponseStatus.ERROR)

    def handle_admin_delete_user(self, request: Request, user_id: int) -> Response:
        """Удалить пользователя"""
        session = self.db.get_session()
        user = session.query(User).filter(User.id == user_id).first()
        session.close()

        if user.role != 'admin':
            return Response(status=ResponseStatus.ERROR, message="Нет прав доступа")

        target_user_id = request.data.get('target_user_id')

        if target_user_id == user_id:
            return Response(status=ResponseStatus.ERROR, message="Нельзя удалить самого себя")

        success = self.user_dao.delete_user_sql(target_user_id)

        if success:
            self.log_dao.add_log(user_id, "Удаление пользователя", f"Удалён пользователь ID: {target_user_id}")

        return Response(status=ResponseStatus.SUCCESS if success else ResponseStatus.ERROR)

    def handle_admin_update_role(self, request: Request, user_id: int) -> Response:
        """Изменить роль пользователя"""
        session = self.db.get_session()
        user = session.query(User).filter(User.id == user_id).first()
        session.close()

        if user.role != 'admin':
            return Response(status=ResponseStatus.ERROR, message="Нет прав доступа")

        target_user_id = request.data.get('target_user_id')
        role = request.data.get('role')

        success = self.user_dao.update_user_role_sql(target_user_id, role)

        if success:
            self.log_dao.add_log(user_id, "Изменение роли", f"Пользователю ID: {target_user_id} назначена роль {role}")

        return Response(status=ResponseStatus.SUCCESS if success else ResponseStatus.ERROR)

    def stop(self):
        """Остановка сервера"""
        print("\n🛑 Остановка сервера...")
        self.running = False
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
        print("✅ Сервер остановлен")


if __name__ == "__main__":
    server = BookServer()
    try:
        server.start()
    except KeyboardInterrupt:
        print("\n👋 Остановка сервера...")
        server.stop()