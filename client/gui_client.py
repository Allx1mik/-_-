"""
Графический клиент для управления книгами
Использует Tkinter для интерфейса
"""

import sys
import os
import tkinter as tk
from tkinter import ttk, messagebox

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
        self.role = None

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
            # Убираем лишние пробелы и символы
            response_data = response_data.strip()
            return Response.from_json(response_data)
        except json.JSONDecodeError as e:
            print(f"❌ Ошибка парсинга JSON: {e}")
            print(f"   Полученные данные: {response_data[:200]}")
            return Response(status="ERROR", message=f"Ошибка парсинга ответа сервера")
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
            self.role = response.data.get('role')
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

    # ========== АДМИН МЕТОДЫ ==========

    def admin_get_users(self):
        """Получить всех пользователей"""
        request = Request(command="ADMIN_GET_USERS", token=self.token)
        return self.send_request(request)

    def admin_get_all_logs(self):
        """Получить все логи"""
        request = Request(command="ADMIN_GET_ALL_LOGS", token=self.token)
        return self.send_request(request)

    def admin_block_user(self, target_user_id):
        """Заблокировать пользователя"""
        request = Request(
            command="ADMIN_BLOCK_USER",
            token=self.token,
            data={'target_user_id': target_user_id}
        )
        return self.send_request(request)

    def admin_unblock_user(self, target_user_id):
        """Разблокировать пользователя"""
        request = Request(
            command="ADMIN_UNBLOCK_USER",
            token=self.token,
            data={'target_user_id': target_user_id}
        )
        return self.send_request(request)

    def admin_delete_user(self, target_user_id):
        """Удалить пользователя"""
        request = Request(
            command="ADMIN_DELETE_USER",
            token=self.token,
            data={'target_user_id': target_user_id}
        )
        return self.send_request(request)

    def admin_update_role(self, target_user_id, role):
        """Изменить роль пользователя"""
        request = Request(
            command="ADMIN_UPDATE_ROLE",
            token=self.token,
            data={'target_user_id': target_user_id, 'role': role}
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
        self.username = None
        self.parent.title("Авторизация - Библиотека")
        self.parent.geometry("400x350")
        self.parent.resizable(False, False)

        self.center_window()
        self.setup_ui()

    def center_window(self):
        """Центрирование окна на экране"""
        self.parent.update_idletasks()
        width = 400
        height = 350
        x = (self.parent.winfo_screenwidth() // 2) - (width // 2)
        y = (self.parent.winfo_screenheight() // 2) - (height // 2)
        self.parent.geometry(f'{width}x{height}+{x}+{y}')

    def setup_ui(self):
        """Настройка интерфейса"""
        title_label = tk.Label(
            self.parent,
            text="📚 Система управления книгами",
            font=("Arial", 16, "bold")
        )
        title_label.pack(pady=20)

        frame = tk.Frame(self.parent)
        frame.pack(pady=20)

        tk.Label(frame, text="Логин:", font=("Arial", 10)).grid(row=0, column=0, pady=5, padx=5)
        self.username_entry = tk.Entry(frame, width=25, font=("Arial", 10))
        self.username_entry.grid(row=0, column=1, pady=5, padx=5)

        tk.Label(frame, text="Пароль:", font=("Arial", 10)).grid(row=1, column=0, pady=5, padx=5)
        self.password_entry = tk.Entry(frame, width=25, font=("Arial", 10), show="*")
        self.password_entry.grid(row=1, column=1, pady=5, padx=5)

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

        self.status_label = tk.Label(self.parent, text="", font=("Arial", 9))
        self.status_label.pack(pady=10)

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

        def do_login():
            response = self.client.login(username, password)
            self.parent.after(0, lambda: self.handle_login_response(response))

        threading.Thread(target=do_login, daemon=True).start()

    def handle_login_response(self, response):
        """Обработка ответа на вход"""
        if response.status == "SUCCESS":
            self.username = self.username_entry.get()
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

        if len(password) < 4:
            self.status_label.config(text="❌ Пароль должен быть не менее 4 символов", fg="red")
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
        app = MainWindow(root, self.client, self.username, self.client.role)
        root.mainloop()


class MainWindow:
    """Главное окно приложения"""

    def __init__(self, parent, client, username, role):
        self.parent = parent
        self.client = client
        self.username = username
        self.role = role
        self.parent.title(f"Библиотека - {username}")
        self.parent.geometry("900x600")
        self.parent.minsize(800, 500)

        self.setup_ui()
        self.load_books()
        self.parent.protocol("WM_DELETE_WINDOW", self.on_closing)

    def on_closing(self):
        """Обработчик закрытия окна (крестик)"""
        if messagebox.askyesno("Выход", "Вы уверены, что хотите выйти?"):
            self.parent.destroy()
            root = tk.Tk()
            client = BookClient()
            client.connect()
            app = LoginWindow(root, client)
            root.mainloop()

    def logout(self):
        """Выход из системы"""
        if messagebox.askyesno("Выход", "Вы уверены?"):
            self.parent.destroy()
            root = tk.Tk()
            client = BookClient()
            client.connect()
            app = LoginWindow(root, client)
            root.mainloop()

    def open_admin_panel(self):
        """Открыть админ-панель"""
        try:
            from client.admin_panel import AdminPanel
            admin_window = tk.Toplevel(self.parent)
            AdminPanel(admin_window, self.client)
        except ImportError as e:
            messagebox.showerror("Ошибка", f"Файл admin_panel.py не найден: {e}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка открытия админ-панели: {e}")

    def setup_ui(self):
        """Настройка интерфейса"""
        menubar = tk.Menu(self.parent)
        self.parent.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Файл", menu=file_menu)
        file_menu.add_command(label="Выйти", command=self.logout)

        if self.role == 'admin':
            admin_menu = tk.Menu(menubar, tearoff=0)
            menubar.add_cascade(label="👑 Админ", menu=admin_menu)
            admin_menu.add_command(label="👥 Управление пользователями", command=self.open_admin_panel)

        user_panel = tk.Frame(self.parent, bg="#e0e0e0", height=40)
        user_panel.pack(fill=tk.X)
        user_panel.pack_propagate(False)

        tk.Label(user_panel, text="👤", font=("Arial", 14), bg="#e0e0e0").pack(side=tk.LEFT, padx=(15, 5), pady=8)
        tk.Label(user_panel, text=self.username, font=("Arial", 11, "bold"), fg="#2196F3", bg="#e0e0e0").pack(side=tk.LEFT, padx=5, pady=8)
        tk.Label(user_panel, text="🟢 в сети", font=("Arial", 9), fg="#4CAF50", bg="#e0e0e0").pack(side=tk.LEFT, padx=(10, 0), pady=8)

        tk.Frame(self.parent, height=2, bg="#cccccc").pack(fill=tk.X)

        toolbar = tk.Frame(self.parent, bg="#f0f0f0", height=50)
        toolbar.pack(fill=tk.X)

        btn_style = {"bg": "#2196F3", "fg": "white", "font": ("Arial", 9, "bold"), "padx": 10, "pady": 5}

        tk.Button(toolbar, text="➕ Добавить книгу", command=self.add_book_dialog, **btn_style).pack(side=tk.LEFT, padx=5, pady=5)
        tk.Button(toolbar, text="✏️ Редактировать", command=self.update_book_dialog, **btn_style).pack(side=tk.LEFT, padx=5, pady=5)
        tk.Button(toolbar, text="🗑️ Удалить", command=self.delete_book, **btn_style).pack(side=tk.LEFT, padx=5, pady=5)
        tk.Button(toolbar, text="🔄 Обновить", command=self.load_books, **btn_style).pack(side=tk.LEFT, padx=5, pady=5)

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

        tk.Button(search_frame, text="🔍 Найти", command=self.search_books).pack(side=tk.LEFT, padx=5)
        tk.Button(search_frame, text="❌ Очистить", command=self.load_books).pack(side=tk.LEFT, padx=5)

        self.setup_table()

        self.status_var = tk.StringVar()
        self.status_var.set("Готов к работе")
        tk.Label(self.parent, textvariable=self.status_var, bd=1, relief=tk.SUNKEN, anchor=tk.W).pack(side=tk.BOTTOM, fill=tk.X)

    def setup_table(self):
        """Настройка таблицы"""
        table_frame = tk.Frame(self.parent)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        scroll_y = tk.Scrollbar(table_frame)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

        scroll_x = tk.Scrollbar(table_frame, orient=tk.HORIZONTAL)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)

        columns = ('ID', 'Название', 'Автор', 'Год', 'ISBN', 'Жанр')
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show='headings',
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )

        self.tree.column('ID', width=50, anchor='center')
        self.tree.column('Название', width=200)
        self.tree.column('Автор', width=150)
        self.tree.column('Год', width=70, anchor='center')
        self.tree.column('ISBN', width=120)
        self.tree.column('Жанр', width=100)

        for col in columns:
            self.tree.heading(col, text=col)

        self.tree.pack(fill=tk.BOTH, expand=True)
        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)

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
        dialog.transient(self.parent)
        dialog.grab_set()

        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (dialog.winfo_screenheight() // 2) - (400 // 2)
        dialog.geometry(f"400x400+{x}+{y}")

        frame = tk.Frame(dialog)
        frame.pack(pady=20)

        entries = {}
        fields = ["Название:", "Автор:", "Год:", "ISBN:", "Жанр:"]

        for i, label in enumerate(fields):
            tk.Label(frame, text=label, font=("Arial", 10)).grid(row=i, column=0, pady=5, padx=5, sticky='e')
            entry = tk.Entry(frame, width=30, font=("Arial", 10))
            entry.grid(row=i, column=1, pady=5, padx=5)
            entries[label] = entry

        def save():
            data = {
                'title': entries["Название:"].get().strip(),
                'author': entries["Автор:"].get().strip(),
                'year': entries["Год:"].get().strip(),
                'isbn': entries["ISBN:"].get().strip(),
                'genre': entries["Жанр:"].get().strip()
            }

            if not data['title'] or not data['author']:
                messagebox.showerror("Ошибка", "Название и автор обязательны")
                return

            if data['year']:
                try:
                    data['year'] = int(data['year'])
                except ValueError:
                    messagebox.showerror("Ошибка", "Год должен быть числом")
                    return
            else:
                data['year'] = None

            if not data['isbn']:
                data['isbn'] = None
            if not data['genre']:
                data['genre'] = None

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

        tk.Button(btn_frame, text="💾 Сохранить", command=save, bg="#4CAF50", fg="white", font=("Arial", 10), width=10, cursor="hand2").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="❌ Отмена", command=dialog.destroy, bg="#f44336", fg="white", font=("Arial", 10), width=10, cursor="hand2").pack(side=tk.LEFT, padx=5)

    def update_book_dialog(self):
        """Диалог редактирования книги"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите книгу для редактирования")
            return

        values = self.tree.item(selected[0])['values']
        book_id = values[0]
        current_title = values[1]
        current_author = values[2]
        current_year = values[3]
        current_isbn = values[4]
        current_genre = values[5]

        dialog = tk.Toplevel(self.parent)
        dialog.title("Редактирование книги")
        dialog.geometry("400x400")
        dialog.resizable(False, False)
        dialog.transient(self.parent)
        dialog.grab_set()

        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (dialog.winfo_screenheight() // 2) - (400 // 2)
        dialog.geometry(f"400x400+{x}+{y}")

        frame = tk.Frame(dialog)
        frame.pack(pady=20)

        entries = {}
        fields = ["Название:", "Автор:", "Год:", "ISBN:", "Жанр:"]

        for i, label in enumerate(fields):
            tk.Label(frame, text=label, font=("Arial", 10)).grid(row=i, column=0, pady=5, padx=5, sticky='e')
            entry = tk.Entry(frame, width=30, font=("Arial", 10))
            entry.grid(row=i, column=1, pady=5, padx=5)

            if label == "Название:":
                entry.insert(0, current_title)
            elif label == "Автор:":
                entry.insert(0, current_author)
            elif label == "Год:":
                entry.insert(0, str(current_year) if current_year else "")
            elif label == "ISBN:":
                entry.insert(0, current_isbn if current_isbn else "")
            elif label == "Жанр:":
                entry.insert(0, current_genre if current_genre else "")

            entries[label] = entry

        def save():
            update_data = {}

            new_title = entries["Название:"].get().strip()
            new_author = entries["Автор:"].get().strip()
            new_year = entries["Год:"].get().strip()
            new_isbn = entries["ISBN:"].get().strip()
            new_genre = entries["Жанр:"].get().strip()

            if new_title and new_title != current_title:
                update_data['title'] = new_title
            if new_author and new_author != current_author:
                update_data['author'] = new_author
            if new_year:
                try:
                    year_val = int(new_year)
                    if year_val != current_year:
                        update_data['year'] = year_val
                except ValueError:
                    messagebox.showerror("Ошибка", "Год должен быть числом")
                    return
            if new_isbn and new_isbn != current_isbn:
                update_data['isbn'] = new_isbn
            if new_genre and new_genre != current_genre:
                update_data['genre'] = new_genre

            if not update_data:
                messagebox.showwarning("Внимание", "Нет изменений для сохранения")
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

        tk.Button(btn_frame, text="💾 Сохранить", command=save, bg="#4CAF50", fg="white", font=("Arial", 10), width=10, cursor="hand2").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="❌ Отмена", command=dialog.destroy, bg="#f44336", fg="white", font=("Arial", 10), width=10, cursor="hand2").pack(side=tk.LEFT, padx=5)

    def delete_book(self):
        """Удаление книги"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите книгу для удаления")
            return

        values = self.tree.item(selected[0])['values']
        book_id = values[0]
        book_title = values[1]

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


def main():
    """Запуск приложения"""
    client = BookClient()
    success, message = client.connect()

    if not success:
        print(f"❌ {message}")
        print("Убедитесь, что сервер запущен (python run_server.py)")
        input("Нажмите Enter для выхода...")
        return

    root = tk.Tk()
    app = LoginWindow(root, client)
    root.mainloop()


if __name__ == "__main__":
    main()