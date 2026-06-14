import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from server.security.hasher import SimpleHasher, PasswordHasher


class TestHasher(unittest.TestCase):

    def setUp(self):
        """Выполняется перед каждым тестом"""
        self.hasher = SimpleHasher()

    def test_hash_length(self):
        """Проверяем, что хеш имеет правильную длину (64 символа)"""
        password = "test123"
        hashed = self.hasher.hash_password(password)
        self.assertEqual(len(hashed), 64)

    def test_correct_password_verification(self):
        """Проверяем, что правильный пароль проходит проверку"""
        password = "mypassword"
        hashed = self.hasher.hash_password(password)
        self.assertTrue(self.hasher.verify_password(password, hashed))

    def test_wrong_password_verification(self):
        """Проверяем, что неправильный пароль НЕ проходит проверку"""
        password = "correct"
        wrong = "wrong"
        hashed = self.hasher.hash_password(password)
        self.assertFalse(self.hasher.verify_password(wrong, hashed))

    def test_same_password_same_hash(self):
        """Проверяем, что одинаковые пароли дают одинаковый хеш"""
        password = "secret"
        hash1 = self.hasher.hash_password(password)
        hash2 = self.hasher.hash_password(password)
        self.assertEqual(hash1, hash2)


if __name__ == "__main__":
    unittest.main()