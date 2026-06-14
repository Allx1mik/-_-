"""
Тестовый TCP клиент для проверки сервера
Запусти: python run_client.py
"""

import socket
import json
import sys
import os

# Добавляем путь к корню проекта
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.protocol import Request, Response, Command


class TestClient:
    def __init__(self, host='localhost', port=8888):
        self.host = host
        self.port = port
        self.socket = None
        self.token = None

    def connect(self):
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.connect((self.host, self.port))
        print("✅ Подключен к серверу")

    def send_request(self, request: Request) -> Response:
        data = request.to_json()
        self.socket.send(data.encode('utf-8'))
        response_data = self.socket.recv(4096).decode('utf-8')
        return Response.from_json(response_data)

    def register(self, username, password):
        request = Request(
            command=Command.REGISTER,
            data={'username': username, 'password': password}
        )
        return self.send_request(request)

    def login(self, username, password):
        request = Request(
            command=Command.LOGIN,
            data={'username': username, 'password': password}
        )
        response = self.send_request(request)
        if response.status == "SUCCESS" and response.data:
            self.token = response.data.get('token')
        return response

    def add_book(self, title, author, year, isbn, genre):
        request = Request(
            command=Command.ADD_BOOK,
            token=self.token,
            data={
                'title': title,
                'author': author,
                'year': year,
                'isbn': isbn,
                'genre': genre
            }
        )
        return self.send_request(request)

    def get_books(self):
        request = Request(
            command=Command.GET_BOOKS,
            token=self.token
        )
        return self.send_request(request)

    def search_books(self, filter_by, value):
        request = Request(
            command=Command.SEARCH_BOOKS,
            token=self.token,
            data={'filter_by': filter_by, 'value': value}
        )
        return self.send_request(request)

    def delete_book(self, book_id):
        request = Request(
            command=Command.DELETE_BOOK,
            token=self.token,
            data={'book_id': book_id}
        )
        return self.send_request(request)

    def close(self):
        if self.socket:
            self.socket.close()


def main():
    print("=" * 50)
    print("ТЕСТ TCP КЛИЕНТА")
    print("=" * 50)

    client = TestClient()
    client.connect()

    # 1. Регистрация
    print("\n📝 1. Регистрация")
    response = client.register("testuser", "password123")
    print(f"   {response.message}")

    # 2. Вход
    print("\n🔑 2. Вход")
    response = client.login("testuser", "password123")
    print(f"   {response.message}")
    if response.data and response.data.get('token'):
        print(f"   ✅ Токен получен: {response.data['token'][:30]}...")

    # 3. Добавление книги
    print("\n📚 3. Добавление книги")
    response = client.add_book(
        title="Мастер и Маргарита",
        author="Михаил Булгаков",
        year=1967,
        isbn="978-5-17-123456-7",
        genre="Роман"
    )
    print(f"   {response.message}")
    if response.data:
        print(f"   ID книги: {response.data.get('book_id')}")

    # 4. Получение всех книг
    print("\n📖 4. Получение всех книг")
    response = client.get_books()
    if response.status == "SUCCESS" and response.data:
        books = response.data.get('books', [])
        print(f"   Найдено книг: {len(books)}")
        for book in books:
            print(f"   - {book['title']} ({book['author']}, {book['year']})")

    # 5. Поиск книг
    print("\n🔍 5. Поиск книг по автору 'Булгаков'")
    response = client.search_books('author', 'Булгаков')
    if response.status == "SUCCESS" and response.data:
        books = response.data.get('books', [])
        print(f"   Найдено: {len(books)} книг")
        for book in books:
            print(f"   - {book['title']}")

    # 6. Удаление книги (если есть)
    print("\n🗑️ 6. Удаление книги")
    if response.data and response.data.get('books'):
        books = response.data.get('books', [])
        if books:
            book_id = books[0]['id']
            response = client.delete_book(book_id)
            print(f"   {response.message}")
        else:
            print("   Нет книг для удаления")
    else:
        print("   Нет книг для удаления")

    client.close()
    print("\n✅ Тест завершен")


if __name__ == "__main__":
    main()