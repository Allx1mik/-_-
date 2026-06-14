"""
Админ-панель для управления пользователями и просмотра логов
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading


class AdminPanel:
    def __init__(self, parent, client):
        self.parent = parent
        self.client = client
        self.parent.title("👑 Админ-панель")
        self.parent.geometry("1000x700")
        self.parent.minsize(800, 600)

        self.center_window()
        self.setup_ui()
        self.load_users()
        self.load_logs()

    def center_window(self):
        """Центрирование окна"""
        self.parent.update_idletasks()
        width = 1000
        height = 700
        x = (self.parent.winfo_screenwidth() // 2) - (width // 2)
        y = (self.parent.winfo_screenheight() // 2) - (height // 2)
        self.parent.geometry(f'{width}x{height}+{x}+{y}')

    def setup_ui(self):
        # Заголовок
        title_frame = tk.Frame(self.parent, bg="#2196F3", height=50)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)

        tk.Label(title_frame, text="👑 Панель администратора",
                 font=("Arial", 16, "bold"), bg="#2196F3", fg="white").pack(pady=10)

        # Основной контейнер
        main_frame = tk.Frame(self.parent)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Левая панель - пользователи
        left_frame = tk.LabelFrame(main_frame, text="👥 Пользователи", font=("Arial", 12, "bold"))
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        self.setup_user_table(left_frame)

        # Кнопки управления пользователями
        btn_frame = tk.Frame(left_frame)
        btn_frame.pack(fill=tk.X, pady=10)

        tk.Button(btn_frame, text="🔄 Обновить", command=self.load_users, bg="#2196F3", fg="white", padx=10).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="👑 Сделать админом", command=self.make_admin, bg="#FF9800", fg="white", padx=10).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="👤 Сделать пользователем", command=self.make_user, bg="#9E9E9E", fg="white", padx=10).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="🔒 Заблокировать", command=self.block_user, bg="#f44336", fg="white", padx=10).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="🔓 Разблокировать", command=self.unblock_user, bg="#4CAF50", fg="white", padx=10).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="🗑️ Удалить", command=self.delete_user, bg="#9E9E9E", fg="white", padx=10).pack(side=tk.LEFT, padx=2)

        # Правая панель - логи
        right_frame = tk.LabelFrame(main_frame, text="📋 История действий", font=("Arial", 12, "bold"))
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)

        self.setup_log_table(right_frame)

        log_btn_frame = tk.Frame(right_frame)
        log_btn_frame.pack(fill=tk.X, pady=5)
        tk.Button(log_btn_frame, text="🔄 Обновить логи", command=self.load_logs, bg="#2196F3", fg="white", padx=10).pack(side=tk.LEFT)

        # Статус бар
        self.status_var = tk.StringVar()
        self.status_var.set("Готов к работе")
        status_bar = tk.Label(self.parent, textvariable=self.status_var, bd=1, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def setup_user_table(self, parent):
        """Таблица пользователей"""
        scroll_y = tk.Scrollbar(parent)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

        columns = ('ID', 'Логин', 'Роль', 'Статус', 'Дата регистрации', 'Последний вход')
        self.user_tree = ttk.Treeview(parent, columns=columns, show='headings',
                                       yscrollcommand=scroll_y.set, height=15)

        self.user_tree.column('ID', width=50, anchor='center')
        self.user_tree.column('Логин', width=120)
        self.user_tree.column('Роль', width=100, anchor='center')
        self.user_tree.column('Статус', width=100, anchor='center')
        self.user_tree.column('Дата регистрации', width=130)
        self.user_tree.column('Последний вход', width=130)

        for col in columns:
            self.user_tree.heading(col, text=col)

        self.user_tree.pack(fill=tk.BOTH, expand=True)
        scroll_y.config(command=self.user_tree.yview)

    def setup_log_table(self, parent):
        """Таблица логов"""
        scroll_y = tk.Scrollbar(parent)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

        columns = ('ID', 'Пользователь', 'Действие', 'Детали', 'Время')
        self.log_tree = ttk.Treeview(parent, columns=columns, show='headings',
                                      yscrollcommand=scroll_y.set, height=20)

        self.log_tree.column('ID', width=40, anchor='center')
        self.log_tree.column('Пользователь', width=100)
        self.log_tree.column('Действие', width=120)
        self.log_tree.column('Детали', width=250)
        self.log_tree.column('Время', width=140)

        for col in columns:
            self.log_tree.heading(col, text=col)

        self.log_tree.pack(fill=tk.BOTH, expand=True)
        scroll_y.config(command=self.log_tree.yview)

    def load_users(self):
        """Загрузка пользователей"""
        self.status_var.set("⏳ Загрузка пользователей...")

        def do_load():
            response = self.client.admin_get_users()
            self.parent.after(0, lambda: self.display_users(response))

        threading.Thread(target=do_load, daemon=True).start()

    def display_users(self, response):
        """Отображение пользователей"""
        for item in self.user_tree.get_children():
            self.user_tree.delete(item)

        if response.status == "SUCCESS" and response.data:
            users = response.data.get('users', [])
            for user in users:
                status = "🔴 Заблокирован" if user.get('is_blocked') else "🟢 Активен"
                role = "👑 Админ" if user.get('role') == 'admin' else "👤 Пользователь"

                self.user_tree.insert('', 'end', values=(
                    user['id'],
                    user['username'],
                    role,
                    status,
                    user['created_at'][:16] if user.get('created_at') else '-',
                    user['last_login'][:16] if user.get('last_login') else '-'
                ))

            self.status_var.set(f"📊 Загружено пользователей: {len(users)}")
        else:
            self.status_var.set(f"❌ Ошибка: {response.message}")

    def load_logs(self):
        """Загрузка логов"""
        self.status_var.set("⏳ Загрузка истории...")

        def do_load():
            response = self.client.admin_get_all_logs()
            self.parent.after(0, lambda: self.display_logs(response))

        threading.Thread(target=do_load, daemon=True).start()

    def display_logs(self, response):
        """Отображение логов"""
        for item in self.log_tree.get_children():
            self.log_tree.delete(item)

        if response.status == "SUCCESS" and response.data:
            logs = response.data.get('logs', [])
            for log in logs:
                self.log_tree.insert('', 0, values=(
                    log['id'],
                    f"ID:{log['user_id']}",
                    log['action'],
                    log.get('details', '')[:50],
                    log['created_at'][:16] if log.get('created_at') else '-'
                ))

            self.status_var.set(f"📋 Загружено записей: {len(logs)}")
        else:
            self.status_var.set(f"❌ Ошибка: {response.message}")

    def get_selected_user(self):
        """Получить выбранного пользователя"""
        selected = self.user_tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите пользователя")
            return None

        values = self.user_tree.item(selected[0])['values']
        return {
            'id': values[0],
            'username': values[1],
            'role': 'admin' if 'Админ' in values[2] else 'user',
            'is_blocked': 'Заблокирован' in values[3]
        }

    def make_admin(self):
        user = self.get_selected_user()
        if user:
            response = self.client.admin_update_role(user['id'], 'admin')
            if response.status == "SUCCESS":
                messagebox.showinfo("Успех", f"Пользователь {user['username']} теперь администратор")
                self.load_users()
                self.load_logs()
            else:
                messagebox.showerror("Ошибка", response.message)

    def make_user(self):
        user = self.get_selected_user()
        if user:
            response = self.client.admin_update_role(user['id'], 'user')
            if response.status == "SUCCESS":
                messagebox.showinfo("Успех", f"Пользователь {user['username']} теперь обычный пользователь")
                self.load_users()
                self.load_logs()
            else:
                messagebox.showerror("Ошибка", response.message)

    def block_user(self):
        user = self.get_selected_user()
        if user and not user['is_blocked']:
            response = self.client.admin_block_user(user['id'])
            if response.status == "SUCCESS":
                messagebox.showinfo("Успех", f"Пользователь {user['username']} заблокирован")
                self.load_users()
                self.load_logs()
            else:
                messagebox.showerror("Ошибка", response.message)

    def unblock_user(self):
        user = self.get_selected_user()
        if user and user['is_blocked']:
            response = self.client.admin_unblock_user(user['id'])
            if response.status == "SUCCESS":
                messagebox.showinfo("Успех", f"Пользователь {user['username']} разблокирован")
                self.load_users()
                self.load_logs()
            else:
                messagebox.showerror("Ошибка", response.message)

    def delete_user(self):
        user = self.get_selected_user()
        if user:
            if messagebox.askyesno("Подтверждение", f"Удалить пользователя '{user['username']}'? Все его книги тоже будут удалены!"):
                response = self.client.admin_delete_user(user['id'])
                if response.status == "SUCCESS":
                    messagebox.showinfo("Успех", f"Пользователь {user['username']} удалён")
                    self.load_users()
                    self.load_logs()
                else:
                    messagebox.showerror("Ошибка", response.message)