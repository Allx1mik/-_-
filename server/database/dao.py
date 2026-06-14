"""
DAO (Data Access Object) - паттерн проектирования
"""

from typing import List, Dict, Any, Optional
from server.database.connection import db_connection
from server.models.models import Book, User, UserLog
from sqlalchemy import text
import sqlite3


class BookDAO:
    """Data Access Object для работы с книгами"""

    def __init__(self):
        self.db = db_connection

    def add_book_sql(self, title: str, author: str, year: int, isbn: str, genre: str, user_id: int) -> int:
        """Добавляет книгу через SQL"""
        conn = self.db.get_raw_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO books (title, author, year, isbn, genre, user_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (title, author, year, isbn, genre, user_id))

            conn.commit()
            book_id = cursor.lastrowid
            print(f"✅ [SQL] Книга добавлена с ID: {book_id}")
            return book_id

        except sqlite3.Error as e:
            print(f"❌ Ошибка SQL: {e}")
            conn.rollback()
            raise
        finally:
            conn.close()

    def add_book_orm(self, title: str, author: str, year: int, isbn: str, genre: str, user_id: int) -> int:
        """Добавляет книгу через ORM"""
        session = self.db.get_session()

        try:
            book = Book(
                title=title,
                author=author,
                year=year,
                isbn=isbn,
                genre=genre,
                user_id=user_id
            )
            session.add(book)
            session.commit()
            book_id = book.id
            print(f"✅ [ORM] Книга добавлена с ID: {book_id}")
            return book_id

        except Exception as e:
            session.rollback()
            print(f"❌ Ошибка ORM: {e}")
            raise
        finally:
            session.close()

    def get_all_books_sql(self, user_id: int = None) -> List[tuple]:
        """Получает все книги через SQL"""
        conn = self.db.get_raw_connection()
        cursor = conn.cursor()

        try:
            if user_id:
                cursor.execute("SELECT * FROM books WHERE user_id = ?", (user_id,))
            else:
                cursor.execute("SELECT * FROM books")

            books = cursor.fetchall()
            print(f"📚 [SQL] Найдено книг: {len(books)}")
            return books

        except sqlite3.Error as e:
            print(f"❌ Ошибка SQL: {e}")
            return []
        finally:
            conn.close()

    def get_all_books_orm(self, user_id: int = None) -> List[Dict[str, Any]]:
        """Получает все книги через ORM"""
        session = self.db.get_session()

        try:
            query = session.query(Book)
            if user_id:
                query = query.filter(Book.user_id == user_id)

            books = query.all()
            result = [book.to_dict() for book in books]
            print(f"📚 [ORM] Найдено книг: {len(result)}")
            return result

        except Exception as e:
            print(f"❌ Ошибка ORM: {e}")
            return []
        finally:
            session.close()

    def get_book_by_id_sql(self, book_id: int) -> Optional[tuple]:
        """Получает книгу по ID через SQL"""
        conn = self.db.get_raw_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT * FROM books WHERE id = ?", (book_id,))
            book = cursor.fetchone()

            if book:
                print(f"🔍 [SQL] Найдена книга ID={book_id}")
            return book

        except sqlite3.Error as e:
            print(f"❌ Ошибка SQL: {e}")
            return None
        finally:
            conn.close()

    def get_book_by_id_orm(self, book_id: int) -> Optional[Dict[str, Any]]:
        """Получает книгу по ID через ORM"""
        session = self.db.get_session()

        try:
            book = session.query(Book).filter(Book.id == book_id).first()
            if book:
                print(f"🔍 [ORM] Найдена книга ID={book_id}")
                return book.to_dict()
            return None
        except Exception as e:
            print(f"❌ Ошибка ORM: {e}")
            return None
        finally:
            session.close()

    def update_book_sql(self, book_id: int, **kwargs) -> bool:
        """Обновляет книгу через SQL"""
        conn = self.db.get_raw_connection()
        cursor = conn.cursor()

        allowed_fields = ['title', 'author', 'year', 'isbn', 'genre', 'user_id']
        updates = []
        values = []

        for key, value in kwargs.items():
            if key in allowed_fields and value is not None:
                updates.append(f"{key} = ?")
                values.append(value)

        if not updates:
            return False

        values.append(book_id)
        query = f"UPDATE books SET {', '.join(updates)} WHERE id = ?"

        try:
            cursor.execute(query, values)
            conn.commit()
            return cursor.rowcount > 0
        except sqlite3.Error as e:
            print(f"❌ Ошибка SQL: {e}")
            return False
        finally:
            conn.close()

    def update_book_orm(self, book_id: int, **kwargs) -> bool:
        """Обновляет книгу через ORM"""
        session = self.db.get_session()

        try:
            book = session.query(Book).filter(Book.id == book_id).first()
            if not book:
                return False

            for key, value in kwargs.items():
                if hasattr(book, key) and value is not None:
                    setattr(book, key, value)

            session.commit()
            return True
        except Exception as e:
            session.rollback()
            print(f"❌ Ошибка ORM: {e}")
            return False
        finally:
            session.close()

    def delete_book_sql(self, book_id: int) -> bool:
        """Удаляет книгу через SQL"""
        conn = self.db.get_raw_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("DELETE FROM books WHERE id = ?", (book_id,))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"❌ Ошибка SQL: {e}")
            return False
        finally:
            conn.close()

    def delete_book_orm(self, book_id: int) -> bool:
        """Удаляет книгу через ORM"""
        session = self.db.get_session()

        try:
            book = session.query(Book).filter(Book.id == book_id).first()
            if book:
                session.delete(book)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            print(f"❌ Ошибка ORM: {e}")
            return False
        finally:
            session.close()

    def search_books_sql(self, filter_by: str, value: str, user_id: int = None) -> List[tuple]:
        """Поиск книг через SQL"""
        conn = self.db.get_raw_connection()
        cursor = conn.cursor()

        allowed_filters = {
            'title': 'title LIKE ?',
            'author': 'author LIKE ?',
            'genre': 'genre LIKE ?',
            'year': 'year = ?'
        }

        if filter_by not in allowed_filters:
            return []

        if filter_by == 'year':
            search_value = value
        else:
            search_value = f"%{value}%"

        query = f"SELECT * FROM books WHERE {allowed_filters[filter_by]}"
        params = [search_value]

        if user_id:
            query += " AND user_id = ?"
            params.append(user_id)

        try:
            cursor.execute(query, params)
            return cursor.fetchall()
        except Exception as e:
            print(f"❌ Ошибка SQL: {e}")
            return []
        finally:
            conn.close()

    def search_books_orm(self, filter_by: str, value: str, user_id: int = None) -> List[Dict[str, Any]]:
        """Поиск книг через ORM"""
        session = self.db.get_session()

        try:
            query = session.query(Book)

            if filter_by == 'title':
                query = query.filter(Book.title.like(f"%{value}%"))
            elif filter_by == 'author':
                query = query.filter(Book.author.like(f"%{value}%"))
            elif filter_by == 'genre':
                query = query.filter(Book.genre.like(f"%{value}%"))
            elif filter_by == 'year':
                try:
                    query = query.filter(Book.year == int(value))
                except ValueError:
                    return []
            else:
                return []

            if user_id:
                query = query.filter(Book.user_id == user_id)

            return [book.to_dict() for book in query.all()]
        except Exception as e:
            print(f"❌ Ошибка ORM: {e}")
            return []
        finally:
            session.close()


class UserDAO:
    """DAO для работы с пользователями"""

    def __init__(self):
        self.db = db_connection

    def add_user_sql(self, username: str, password_hash: str) -> bool:
        """Добавляет пользователя через SQL"""
        conn = self.db.get_raw_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                INSERT INTO users (username, password_hash, role, is_blocked)
                VALUES (?, ?, 'user', 0)
            """, (username, password_hash))
            conn.commit()
            print(f"✅ [SQL] Пользователь {username} создан")
            return True
        except sqlite3.IntegrityError:
            print(f"⚠️ Пользователь {username} уже существует")
            return False
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return False
        finally:
            conn.close()

    def get_user_by_username_sql(self, username: str) -> Optional[tuple]:
        """Получает пользователя по логину"""
        conn = self.db.get_raw_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            return cursor.fetchone()
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return None
        finally:
            conn.close()

    def get_all_users_sql(self) -> List[tuple]:
        """Получить всех пользователей"""
        conn = self.db.get_raw_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT id, username, role, is_blocked, created_at, last_login FROM users")
            return cursor.fetchall()
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return []
        finally:
            conn.close()

    def get_all_users_orm(self) -> List[Dict]:
        """Получить всех пользователей через ORM"""
        session = self.db.get_session()
        try:
            users = session.query(User).all()
            return [u.to_dict() for u in users]
        except Exception as e:
            print(f"❌ Ошибка ORM: {e}")
            return []
        finally:
            session.close()

    def update_user_role_sql(self, user_id: int, role: str) -> bool:
        """Обновить роль пользователя"""
        conn = self.db.get_raw_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE users SET role = ? WHERE id = ?", (role, user_id))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return False
        finally:
            conn.close()

    def block_user_sql(self, user_id: int, block: bool) -> bool:
        """Заблокировать/разблокировать пользователя"""
        conn = self.db.get_raw_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE users SET is_blocked = ? WHERE id = ?", (1 if block else 0, user_id))
            conn.commit()
            return cursor.rowcount > 0
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return False
        finally:
            conn.close()

    def delete_user_sql(self, user_id: int) -> bool:
        """Удалить пользователя и все его книги"""
        conn = self.db.get_raw_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM books WHERE user_id = ?", (user_id,))
            cursor.execute("DELETE FROM user_logs WHERE user_id = ?", (user_id,))
            cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()


class UserLogDAO:
    """DAO для работы с логами пользователей"""

    def __init__(self):
        self.db = db_connection

    def add_log(self, user_id: int, action: str, details: str = None) -> bool:
        """Добавить запись в лог"""
        session = self.db.get_session()
        try:
            log = UserLog(user_id=user_id, action=action, details=details)
            session.add(log)
            session.commit()
            return True
        except Exception as e:
            print(f"❌ Ошибка записи лога: {e}")
            session.rollback()
            return False
        finally:
            session.close()

    def get_user_logs(self, user_id: int, limit: int = 100) -> List[Dict]:
        """Получить логи пользователя"""
        session = self.db.get_session()
        try:
            logs = session.query(UserLog).filter(UserLog.user_id == user_id).order_by(UserLog.created_at.desc()).limit(limit).all()
            return [log.to_dict() for log in logs]
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return []
        finally:
            session.close()

    def get_all_logs(self, limit: int = 200) -> List[Dict]:
        """Получить все логи (для админа)"""
        session = self.db.get_session()
        try:
            logs = session.query(UserLog).order_by(UserLog.created_at.desc()).limit(limit).all()
            return [log.to_dict() for log in logs]
        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return []
        finally:
            session.close()