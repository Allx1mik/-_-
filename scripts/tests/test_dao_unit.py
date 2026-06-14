import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
import tempfile
from server.database.dao import BookDAO, UserDAO
from server.database.connection import DatabaseConnection
import server.config


class TestDAO(unittest.TestCase):

    def setUp(self):
        """Создаём временную БД для тестов"""
        # Временный файл
        self.temp_db = tempfile.NamedTemporaryFile(delete=False)
        self.db_path = self.temp_db.name

        # Подменяем путь к БД
        server.config.ServerConfig.DB_PATH = self.db_path

        # Создаём подключение и таблицы
        self.db = DatabaseConnection()
        self.book_dao = BookDAO()
        self.user_dao = UserDAO()

    def tearDown(self):
        """Удаляем временную БД после тестов"""
        os.unlink(self.db_path)

    def test_add_user_sql(self):
        """Проверяем добавление пользователя через SQL"""
        result = self.user_dao.add_user_sql("testuser", "hash123")
        self.assertTrue(result)

    def test_add_book_sql(self):
        """Проверяем добавление книги через SQL"""
        # Сначала добавляем пользователя
        self.user_dao.add_user_sql("user1", "hash")

        # Добавляем книгу
        book_id = self.book_dao.add_book_sql(
            title="Тестовая книга",
            author="Тестовый автор",
            year=2024,
            isbn="1234567890",
            genre="Тест",
            user_id=1
        )
        self.assertIsNotNone(book_id)
        self.assertGreater(book_id, 0)

    def test_get_books_sql(self):
        """Проверяем получение книг через SQL"""
        self.user_dao.add_user_sql("user2", "hash")
        self.book_dao.add_book_sql("Книга 1", "Автор 1", 2023, "111", "Роман", 1)
        self.book_dao.add_book_sql("Книга 2", "Автор 2", 2024, "222", "Детектив", 1)

        books = self.book_dao.get_all_books_sql()
        self.assertEqual(len(books), 2)

    def test_delete_book_sql(self):
        """Проверяем удаление книги через SQL"""
        self.user_dao.add_user_sql("user3", "hash")
        book_id = self.book_dao.add_book_sql("Книга для удаления", "Автор", 2024, "333", "Жанр", 1)

        # Удаляем
        result = self.book_dao.delete_book_sql(book_id)
        self.assertTrue(result)

        # Проверяем, что книга удалилась
        books = self.book_dao.get_all_books_sql()
        self.assertEqual(len(books), 0)


if __name__ == "__main__":
    unittest.main()