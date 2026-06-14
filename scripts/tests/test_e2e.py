"""
Сквозной тест (End-to-End)
Проверяет полный сценарий: Сервер + Клиент + БД
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
import threading
import time
import socket
import json

from server.server import BookServer
from client.gui_client import BookClient


class TestEndToEnd(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Запускаем сервер в отдельном потоке"""
        cls.server = BookServer(host='localhost', port=8889)
        cls.server_thread = threading.Thread(target=cls.server.start, daemon=True)
        cls.server_thread.start()
        time.sleep(2)  # Ждём запуска сервера

    @classmethod
    def tearDownClass(cls):
        """Останавливаем сервер"""
        cls.server.stop()

    def setUp(self):
        """Создаём клиента для каждого теста"""
        self.client = BookClient(host='localhost', port=8889)
        self.client.connect()

    def tearDown(self):
        """Закрываем клиента"""
        self.client.close()

    def test_full_user_flow(self):
        """Тестируем полный сценарий: регистрация → вход → добавление книги → удаление"""

        # 1. Регистрация
        response = self.client.register("e2e_test_user", "test123")
        self.assertEqual(response.status, "SUCCESS")

        # 2. Вход
        response = self.client.login("e2e_test_user", "test123")
        self.assertEqual(response.status, "SUCCESS")
        self.assertIsNotNone(self.client.token)

        # 3. Добавление книги
        response = self.client.add_book(
            title="Сквозная книга",
            author="Тестовый автор",
            year=2024,
            isbn="TEST-E2E-001",
            genre="Тестирование"
        )
        self.assertEqual(response.status, "SUCCESS")
        book_id = response.data.get('book_id')
        self.assertIsNotNone(book_id)

        # 4. Получение книг (проверяем, что книга добавилась)
        response = self.client.get_books()
        self.assertEqual(response.status, "SUCCESS")
        books = response.data.get('books', [])
        self.assertGreaterEqual(len(books), 1)

        # 5. Удаление книги
        response = self.client.delete_book(book_id)
        self.assertEqual(response.status, "SUCCESS")

    def test_wrong_login(self):
        """Тестируем вход с неверным паролем"""
        response = self.client.login("nonexistent_user", "wrong_password")
        self.assertEqual(response.status, "ERROR")

    def test_add_book_without_login(self):
        """Тестируем добавление книги без авторизации"""
        # Создаём нового клиента без токена
        temp_client = BookClient(host='localhost', port=8889)
        temp_client.connect()

        response = temp_client.add_book("Книга", "Автор", 2024, "111", "Жанр")
        self.assertEqual(response.status, "AUTH_REQUIRED")

        temp_client.close()


if __name__ == "__main__":
    unittest.main()