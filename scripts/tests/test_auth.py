import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from server.security.hasher import SimpleHasher


class TestAuth(unittest.TestCase):

    def test_password_hashing(self):
        hasher = SimpleHasher()
        password = "test123"
        hashed = hasher.hash_password(password)

        # Хеш должен быть 64 символа (SHA256)
        self.assertEqual(len(hashed), 64)

        # Проверка пароля
        self.assertTrue(hasher.verify_password(password, hashed))
        self.assertFalse(hasher.verify_password("wrong", hashed))

    def test_different_passwords_different_hashes(self):
        hasher = SimpleHasher()
        hash1 = hasher.hash_password("password1")
        hash2 = hasher.hash_password("password2")
        self.assertNotEqual(hash1, hash2)


if __name__ == "__main__":
    unittest.main()