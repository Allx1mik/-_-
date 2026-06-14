"""
Графический клиент для управления книгами
Использует Tkinter для интерфейса
"""

import sys
import os
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

# Добавляем путь к корню проекта
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common.protocol import Request, Response, Command
import socket
import json
import threading


class BookClient:
    """TCP клиент для связи с сервером"""

    def __init__(self, host='localhost', port=8888):
        self.host = host
        self.port = port
        self.socket = None
        self.token = None

    def connect(self):
        """Подключение к серверу"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            return True, "Подключено к серверу"
        except Exception as e:
            return False, f"Ошибка подключения: {e}"

    def send_request(self, request: Request):
        """Отправка запроса и получение ответа"""
        try:
            data = request.to_json()
            self.socket.send(data.encode('utf-8'))
            response_data = self.socket.recv(4096).decode('utf-8')
            return Response.from_json(response_data)
        except Exception as e:
            return Response(status="ERROR", message=f"Ошибка: {e}")

    def register(self, username, password):
        """Регистрация"""
        request = Request(
            command=Command.REGISTER,
            data={'username': username, 'password': password}
        )
        return self.send_request(request)

    def login(self, username, password):
        """Вход"""
        request = Request(
            command=Command.LOGIN,
            data={'username': username, 'password': password}
        )
        response = self.send_request(request)
        if response.status == "SUCCESS" and response.data:
            self.token = response.data.get('token')
        return response

    def add_book(self, title, author, year, isbn, genre):
        """Добавление книги"""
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
        """Получение всех книг"""
        request = Request(
            command=Command.GET_BOOKS,
            token=self.token
        )
        return self.send_request(request)

    def update_book(self, book_id, **kwargs):
        """Обновление книги"""
        data = {'book_id': book_id, **kwargs}
        request = Request(
            command=Command.UPDATE_BOOK,
            token=self.token,
            data=data
        )
        return self.send_request(request)

    def delete_book(self, book_id):
        """Удаление книги"""
        request = Request(
            command=Command.DELETE_BOOK,
            token=self.token,
            data={'book_id': book_id}
        )
        return self.send_request(request)

    def search_books(self, filter_by, value):
        """Поиск книг"""
        request = Request(
            command=Command.SEARCH_BOOKS,
            token=self.token,
            data={'filter_by': filter_by, 'value': value}
        )
        return self.send_request(request)

    def close(self):
        """Закрытие соединения"""
        if self.socket:
            self.socket.close()


class LoginWindow:
    """Окно авторизации"""

    def __init__(self, parent, client):
        self.parent = parent
        self.client = client
        self.parent.title("Авторизация - Библиотека")
        self.parent.geometry("400x300")
        self.parent.resizable(False, False)

        # Центрируем окно
        self.center_window()

        self.setup_ui()

    def center_window(self):
        """Центрирование окна на экране"""
        self.parent.update_idletasks()
        width = 400
        height = 300
        x = (self.parent.winfo_screenwidth() // 2) - (width // 2)
        y = (self.parent.winfo_screenheight() // 2) - (height // 2)
        self.parent.geometry(f'{width}x{height}+{x}+{y}')

    def setup_ui(self):
        """Настройка интерфейса"""
        # Заголовок
        title_label = tk.Label(
            self.parent,
            text="📚 Система управления книгами",
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=20)

        # Рамка для формы
        frame = tk.Frame(self.parent)
        frame.pack(pady=20)

        # Логин
        tk.Label(frame, text="Логин:", font=("Arial", 10)).grid(row=0, column=0, pady=5, padx=5)
        self.username_entry = tk.Entry(frame, width=25, font=("Arial", 10))
        self.username_entry.grid(row=0, column=1, pady=5, padx=5)

        # Пароль
        tk.Label(frame, text="Пароль:", font=("Arial", 10)).grid(row=1, column=0, pady=5, padx=5)
        self.password_entry = tk.Entry(frame, width=25, font=("Arial", 10), show="*")
        self.password_entry.grid(row=1, column=1, pady=5, padx=5)

        # Кнопки
        button_frame = tk.Frame(self.parent)
        button_frame.pack(pady=20)

        login_btn = tk.Button(
            button_frame,
            text="Вход",
            command=self.login,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10, "bold"),
            width=10
        )
        login_btn.pack(side=tk.LEFT, padx=5)

        register_btn = tk.Button(
            button_frame,
            text="Регистрация",
            command=self.register,
            bg="#2196F3",
            fg="white",
            font=("Arial", 10, "bold"),
            width=10
        )
        register_btn.pack(side=tk.LEFT, padx=5)

        # Статус
        self.status_label = tk.Label(self.parent, text="", font=("Arial", 9))
        self.status_label.pack(pady=10)

        # Навигация по Enter
        self.username_entry.bind('<Return>', lambda e: self.password_entry.focus())
        self.password_entry.bind('<Return>', lambda e: self.login())

    def login(self):
        """Обработка входа"""
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            self.status_label.config(text="❌ Заполните все поля", fg="red")
            return

        self.status_label.config(text="⏳ Вход...", fg="blue")

        # Запускаем в отдельном потоке, чтобы не блокировать UI
        def do_login():
            response = self.client.login(username, password)
            self.parent.after(0, lambda: self.handle_login_response(response))

        threading.Thread(target=do_login, daemon=True).start()

    def handle_login_response(self, response):
        """Обработка ответа на вход"""
        if response.status == "SUCCESS":
            self.status_label.config(text="✅ Вход выполнен!", fg="green")
            self.parent.after(1000, self.open_main_window)
        else:
            self.status_label.config(text=f"❌ {response.message}", fg="red")

    def register(self):
        """Обработка регистрации"""
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            self.status_label.config(text="❌ Заполните все поля", fg="red")
            return

        self.status_label.config(text="⏳ Регистрация...", fg="blue")

        def do_register():
            response = self.client.register(username, password)
            self.parent.after(0, lambda: self.handle_register_response(response))

        threading.Thread(target=do_register, daemon=True).start()

    def handle_register_response(self, response):
        """Обработка ответа на регистрацию"""
        if response.status == "SUCCESS":
            self.status_label.config(text="✅ Регистрация успешна! Теперь войдите.", fg="green")
            self.username_entry.delete(0, tk.END)
            self.password_entry.delete(0, tk.END)
        else:
            self.status_label.config(text=f"❌ {response.message}", fg="red")

    def open_main_window(self):
        """Открытие главного окна"""
        self.parent.destroy()
        root = tk.Tk()
        app = MainWindow(root, self.client)
        root.mainloop()


class MainWindow:
    """Главное окно приложения"""

    def __init__(self, parent, client):
        self.parent = parent
        self.client = client
        self.parent.title("Библиотека - Управление книгами")
        self.parent.geometry("900x600")

        self.setup_ui()
        self.load_books()

    def setup_ui(self):
        """Настройка интерфейса"""
        # Меню
        menubar = tk.Menu(self.parent)
        self.parent.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Выйти", command=self.logout)

        # Панель инструментов
        toolbar = tk.Frame(self.parent, bg="#f0f0f0", height=50)
        toolbar.pack(fill=tk.X)

        btn_style = {"bg": "#2196F3", "fg": "white", "font": ("Arial", 9, "bold"), "padx": 10, "pady": 5}

        add_btn = tk.Button(toolbar, text="➕ Добавить книгу", command=self.add_book_dialog, **btn_style)
        add_btn.pack(side=tk.LEFT, padx=5, pady=5)

        update_btn = tk.Button(toolbar, text="✏️ Редактировать", command=self.update_book_dialog, **btn_style)
        update_btn.pack(side=tk.LEFT, padx=5, pady=5)

        delete_btn = tk.Button(toolbar, text="🗑️ Удалить", command=self.delete_book, **btn_style)
        delete_btn.pack(side=tk.LEFT, padx=5, pady=5)

        refresh_btn = tk.Button(toolbar, text="🔄 Обновить", command=self.load_books, **btn_style)
        refresh_btn.pack(side=tk.LEFT, padx=5, pady=5)

        # Поиск
        search_frame = tk.Frame(self.parent, bg="#f0f0f0")
        search_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(search_frame, text="Поиск:", bg="#f0f0f0").pack(side=tk.LEFT, padx=5)

        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(search_frame, textvariable=self.search_var, width=20)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_entry.bind('<Return>', lambda e: self.search_books())

        self.search_by = ttk.Combobox(search_frame, values=["title", "author", "genre", "year"], width=10)
        self.search_by.set("title")
        self.search_by.pack(side=tk.LEFT, padx=5)

        search_btn = tk.Button(search_frame, text="🔍 Найти", command=self.search_books)
        search_btn.pack(side=tk.LEFT, padx=5)

        clear_btn = tk.Button(search_frame, text="❌ Очистить", command=self.load_books)
        clear_btn.pack(side=tk.LEFT, padx=5)

        # Таблица книг
        self.setup_table()

        # Статус бар
        self.status_var = tk.StringVar()
        self.status_var.set("Готов к работе")
        status_bar = tk.Label(self.parent, textvariable=self.status_var, bd=1, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def setup_table(self):
        """Настройка таблицы"""
        # Рамка для таблицы
        table_frame = tk.Frame(self.parent)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Скроллбары
        scroll_y = tk.Scrollbar(table_frame)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

        scroll_x = tk.Scrollbar(table_frame, orient=tk.HORIZONTAL)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)

        # Таблица
        columns = ('ID', 'Название', 'Автор', 'Год', 'ISBN', 'Жанр')
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show='headings',
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )

        # Настройка колонок
        self.tree.column('ID', width=50, anchor='center')
        self.tree.column('Название', width=200)
        self.tree.column('Автор', width=150)
        self.tree.column('Год', width=70, anchor='center')
        self.tree.column('ISBN', width=120)
        self.tree.column('Жанр', width=100)

        # Заголовки
        for col in columns:
            self.tree.heading(col, text=col)

        self.tree.pack(fill=tk.BOTH, expand=True)

        # Настройка скролла
        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)

        # Привязываем события
        self.tree.bind('<Double-Button-1>', lambda e: self.update_book_dialog())

    def load_books(self):
        """Загрузка всех книг"""
        self.status_var.set("⏳ Загрузка книг...")

        def do_load():
            response = self.client.get_books()
            self.parent.after(0, lambda: self.display_books(response))

        threading.Thread(target=do_load, daemon=True).start()

    def display_books(self, response):
        """Отображение книг в таблице"""
        # Очищаем таблицу
        for item in self.tree.get_children():
            self.tree.delete(item)

        if response.status == "SUCCESS" and response.data:
            books = response.data.get('books', [])
            for book in books:
                self.tree.insert('', 'end', values=(
                    book['id'],
                    book['title'],
                    book['author'],
                    book['year'],
                    book['isbn'],
                    book['genre']
                ))
            self.status_var.set(f"📚 Загружено книг: {len(books)}")
        else:
            self.status_var.set(f"❌ Ошибка: {response.message}")

    def search_books(self):
        """Поиск книг"""
        search_text = self.search_var.get()
        search_by = self.search_by.get()

        if not search_text:
            self.load_books()
            return

        self.status_var.set(f"⏳ Поиск по {search_by}...")

        def do_search():
            response = self.client.search_books(search_by, search_text)
            self.parent.after(0, lambda: self.display_books(response))

        threading.Thread(target=do_search, daemon=True).start()

    def add_book_dialog(self):
        """Диалог добавления книги"""
        dialog = tk.Toplevel(self.parent)
        dialog.title("Добавление книги")
        dialog.geometry("400x400")
        dialog.resizable(False, False)

        # Центрируем
        dialog.transient(self.parent)
        dialog.grab_set()

        # Форма
        frame = tk.Frame(dialog)
        frame.pack(pady=20)

        fields = [
            ("Название:", "entry"),
            ("Автор:", "entry"),
            ("Год:", "entry"),
            ("ISBN:", "entry"),
            ("Жанр:", "entry")
        ]

        entries = {}
        for i, (label, _) in enumerate(fields):
            tk.Label(frame, text=label, font=("Arial", 10)).grid(row=i, column=0, pady=5, padx=5, sticky='e')
            entry = tk.Entry(frame, width=30)
            entry.grid(row=i, column=1, pady=5, padx=5)
            entries[label] = entry

        def save():
            data = {
                'title': entries["Название:"].get(),
                'author': entries["Автор:"].get(),
                'year': entries["Год:"].get(),
                'isbn': entries["ISBN:"].get(),
                'genre': entries["Жанр:"].get()
            }

            if not data['title'] or not data['author']:
                messagebox.showerror("Ошибка", "Название и автор обязательны")
                return

            try:
                if data['year']:
                    data['year'] = int(data['year'])
                else:
                    data['year'] = None
            except ValueError:
                messagebox.showerror("Ошибка", "Год должен быть числом")
                return

            def do_add():
                response = self.client.add_book(**data)
                self.parent.after(0, lambda: handle_add_response(response))

            def handle_add_response(response):
                if response.status == "SUCCESS":
                    messagebox.showinfo("Успех", "Книга добавлена")
                    dialog.destroy()
                    self.load_books()
                else:
                    messagebox.showerror("Ошибка", response.message)

            threading.Thread(target=do_add, daemon=True).start()

        btn_frame = tk.Frame(dialog)
        btn_frame.pack(pady=20)

        tk.Button(btn_frame, text="Сохранить", command=save, bg="#4CAF50", fg="white", width=10).pack(side=tk.LEFT,
                                                                                                      padx=5)
        tk.Button(btn_frame, text="Отмена", command=dialog.destroy, bg="#f44336", fg="white", width=10).pack(
            side=tk.LEFT, padx=5)

    def update_book_dialog(self):
        """Диалог редактирования книги"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите книгу для редактирования")
            return

        book_id = self.tree.item(selected[0])['values'][0]

        dialog = tk.Toplevel(self.parent)
        dialog.title("Редактирование книги")
        dialog.geometry("400x400")
        dialog.resizable(False, False)
        dialog.transient(self.parent)
        dialog.grab_set()

        # Форма
        frame = tk.Frame(dialog)
        frame.pack(pady=20)

        fields = ["Название:", "Автор:", "Год:", "ISBN:", "Жанр:"]
        entries = {}

        current_values = self.tree.item(selected[0])['values']

        for i, label in enumerate(fields):
            tk.Label(frame, text=label, font=("Arial", 10)).grid(row=i, column=0, pady=5, padx=5, sticky='e')
            entry = tk.Entry(frame, width=30)
            entry.grid(row=i, column=1, pady=5, padx=5)
            entry.insert(0, current_values[i + 1] if label != "Год:" else current_values[3])
            entries[label] = entry

        def save():
            update_data = {}
            if entries["Название:"].get():
                update_data['title'] = entries["Название:"].get()
            if entries["Автор:"].get():
                update_data['author'] = entries["Автор:"].get()
            if entries["Год:"].get():
                try:
                    update_data['year'] = int(entries["Год:"].get())
                except ValueError:
                    messagebox.showerror("Ошибка", "Год должен быть числом")
                    return
            if entries["ISBN:"].get():
                update_data['isbn'] = entries["ISBN:"].get()
            if entries["Жанр:"].get():
                update_data['genre'] = entries["Жанр:"].get()

            if not update_data:
                messagebox.showwarning("Внимание", "Нет данных для обновления")
                return

            def do_update():
                response = self.client.update_book(book_id, **update_data)
                self.parent.after(0, lambda: handle_update_response(response))

            def handle_update_response(response):
                if response.status == "SUCCESS":
                    messagebox.showinfo("Успех", "Книга обновлена")
                    dialog.destroy()
                    self.load_books()
                else:
                    messagebox.showerror("Ошибка", response.message)

            threading.Thread(target=do_update, daemon=True).start()

        btn_frame = tk.Frame(dialog)
        btn_frame.pack(pady=20)

        tk.Button(btn_frame, text="Сохранить", command=save, bg="#4CAF50", fg="white", width=10).pack(side=tk.LEFT,
                                                                                                      padx=5)
        tk.Button(btn_frame, text="Отмена", command=dialog.destroy, bg="#f44336", fg="white", width=10).pack(
            side=tk.LEFT, padx=5)

    def delete_book(self):
        """Удаление книги"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите книгу для удаления")
            return

        book_id = self.tree.item(selected[0])['values'][0]
        book_title = self.tree.item(selected[0])['values'][1]

        if messagebox.askyesno("Подтверждение", f"Удалить книгу '{book_title}'?"):
            def do_delete():
                response = self.client.delete_book(book_id)
                self.parent.after(0, lambda: handle_delete_response(response))

            def handle_delete_response(response):
                if response.status == "SUCCESS":
                    messagebox.showinfo("Успех", "Книга удалена")
                    self.load_books()
                else:
                    messagebox.showerror("Ошибка", response.message)

            threading.Thread(target=do_delete, daemon=True).start()

    def logout(self):
        """Выход из системы"""
        if messagebox.askyesno("Выход", "Вы уверены?"):
            self.parent.destroy()
            # Возвращаемся к окну входа
            root = tk.Tk()
            client = BookClient()
            client.connect()
            app = LoginWindow(root, client)
            root.mainloop()


def main():
    """Запуск приложения"""
    # Подключаемся к серверу
    client = BookClient()
    success, message = client.connect()

    if not success:
        print(f"❌ {message}")
        print("Убедитесь, что сервер запущен (python run_server.py)")
        return

    # Запускаем GUI
    root = tk.Tk()
    app = LoginWindow(root, client)
    root.mainloop()


if __name__ == "__main__":
    main()