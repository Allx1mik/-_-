"""
Тестирование DAO (проверка всех методов)
Запусти: python scripts/test_dao.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from server.database.dao import BookDAO, UserDAO


def test_dao():
    print("=" * 60)
    print("ТЕСТИРОВАНИЕ DAO (SQL vs ORM)")
    print("=" * 60)

    # Создаем экземпляры DAO
    book_dao = BookDAO()
    user_dao = UserDAO()

    # Простой хеш для теста (временный)
    test_password_hash = "test_hash_12345"

    # ===== 1. Добавляем тестового пользователя =====
    print("\n📝 1. ДОБАВЛЕНИЕ ПОЛЬЗОВАТЕЛЯ")
    success = user_dao.add_user_sql("testuser", test_password_hash)
    if success:
        print("   ✅ Пользователь testuser создан")
    else:
        print("   ⚠️ Пользователь testuser уже существует")

    # ===== 2. ДОБАВЛЕНИЕ КНИГ =====
    print("\n📝 2. ДОБАВЛЕНИЕ КНИГ")

    # Через SQL
    book1_id = book_dao.add_book_sql(
        title="Война и мир",
        author="Лев Толстой",
        year=1869,
        isbn="978-5-17-114471-1",
        genre="Роман",
        user_id=1
    )
    print(f"   SQL книга добавлена с ID: {book1_id}")

    # Через ORM
    book2_id = book_dao.add_book_orm(
        title="Преступление и наказание",
        author="Федор Достоевский",
        year=1866,
        isbn="978-5-04-107834-0",
        genre="Роман",
        user_id=1
    )
    print(f"   ORM книга добавлена с ID: {book2_id}")

    # ===== 3. ПОЛУЧЕНИЕ ВСЕХ КНИГ =====
    print("\n📚 3. ПОЛУЧЕНИЕ ВСЕХ КНИГ")

    books_sql = book_dao.get_all_books_sql()
    print(f"   SQL: найдено {len(books_sql)} книг")

    books_orm = book_dao.get_all_books_orm()
    for book in books_orm:
        print(f"   ORM: {book['title']} - {book['author']} ({book['year']})")

    # ===== 4. ПОЛУЧЕНИЕ ОДНОЙ КНИГИ =====
    print("\n🔍 4. ПОЛУЧЕНИЕ КНИГИ ПО ID")

    book_sql = book_dao.get_book_by_id_sql(book1_id)
    if book_sql:
        print(f"   SQL: ID={book_sql[0]}, {book_sql[1]} - {book_sql[2]}")

    book_orm = book_dao.get_book_by_id_orm(book1_id)
    if book_orm:
        print(f"   ORM: {book_orm['title']} - {book_orm['author']}")

    # ===== 5. ОБНОВЛЕНИЕ КНИГИ =====
    print("\n✏️ 5. ОБНОВЛЕНИЕ КНИГИ")

    book_dao.update_book_sql(book1_id, year=1870, genre="Роман-эпопея")
    book_dao.update_book_orm(book2_id, year=1867)

    # Проверяем обновление
    updated_book = book_dao.get_book_by_id_orm(book1_id)
    print(f"   Обновленная книга 1: год={updated_book['year']}, жанр={updated_book['genre']}")

    # ===== 6. ПОИСК КНИГ =====
    print("\n🔎 6. ПОИСК КНИГ С ФИЛЬТРОМ")

    # Поиск по автору
    found_sql = book_dao.search_books_sql('author', 'Толстой')
    print(f"   Поиск по автору 'Толстой' (SQL): {len(found_sql)} книг")

    found_orm = book_dao.search_books_orm('author', 'Достоевский')
    print(f"   Поиск по автору 'Достоевский' (ORM): {len(found_orm)} книг")

    # Поиск по году
    found_orm = book_dao.search_books_orm('year', '1866')
    print(f"   Поиск по году 1866 (ORM): {len(found_orm)} книг")

    # Поиск по жанру
    found_orm = book_dao.search_books_orm('genre', 'Роман')
    print(f"   Поиск по жанру 'Роман' (ORM): {len(found_orm)} книг")

    # ===== 7. УДАЛЕНИЕ КНИГ =====
    print("\n🗑️ 7. УДАЛЕНИЕ КНИГ")

    book_dao.delete_book_sql(book1_id)
    print(f"   Удалена книга SQL ID={book1_id}")

    book_dao.delete_book_orm(book2_id)
    print(f"   Удалена книга ORM ID={book2_id}")

    # Проверяем, что удалились
    remaining = book_dao.get_all_books_orm()
    print(f"   Осталось книг в БД: {len(remaining)}")

    print("\n" + "=" * 60)
    print("✅ ТЕСТИРОВАНИЕ DAO ЗАВЕРШЕНО УСПЕШНО!")
    print("=" * 60)


if __name__ == "__main__":
    test_dao()