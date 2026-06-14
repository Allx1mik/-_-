import sqlite3
import hashlib

# Хешируем пароль "admin123"
password_hash = hashlib.sha256("admin123".encode()).hexdigest()

# Подключаемся к БД
conn = sqlite3.connect("server/data/books.db")
cursor = conn.cursor()

try:
    cursor.execute("""
        INSERT INTO users (username, password_hash, role, is_blocked)
        VALUES (?, ?, 'admin', 0)
    """, ("admin", password_hash))
    conn.commit()
    print("✅ Администратор создан!")
    print("   Логин: admin")
    print("   Пароль: admin123")
except Exception as e:
    print(f"❌ Ошибка: {e}")
finally:
    conn.close()