import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
import tempfile
from server.database.dao import BookDAO, UserDAO
from server.database.connection import DatabaseConnection


class TestDAO(unittest.TestCase):

    def setUp(self):
        # Создаем временную БД для тестов
        self.temp_db = tempfile.NamedTemporaryFile(delete=False)
        self.db_path = self.temp_db.name

        # Переопределяем путь к БД
        import server.config
        server.config.ServerConfig.DB_PATH = self.db_path

        # Создаем подключение
        self.db = DatabaseConnection()
        self.book_dao = BookDAO()
        self.user_dao = UserDAO()

    def tearDown(self):
        os.unlink(self.db_path)

    def test_add_user(self):
        result = self.user_dao.add_user_sql("testuser", "hash123")
        self.assertTrue(result)

    def test_add_book_sql(self):
        self.user_dao.add_user_sql("user", "hash")
        book_id = self.book_dao.add_book_sql(
            title="Test Book",
            author="Test Author",
            year=2024,
            isbn="1234567890",
            genre="Test",
            user_id=1
        )
        self.assertIsNotNone(book_id)


if __name__ == "__main__":
    unittest.main()