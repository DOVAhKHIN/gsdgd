# views/admin_dashboard.py
import tkinter as tk
from tkinter import ttk, messagebox
import hashlib
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.database import Database


class AdminDashboard:
    def __init__(self, parent, admin_user):
        self.parent = parent
        self.admin_user = admin_user
        self.db = Database()

        # Создаем новое окно
        self.window = tk.Toplevel(parent)
        self.window.title('ООО "ЮРЧЕНКО" - Панель администратора')
        self.window.geometry('900x600')
        self.window.resizable(True, True)

        # Центрируем окно
        self.center_window()

        # Делаем окно модальным
        self.window.transient(parent)
        self.window.grab_set()

        # Создаем интерфейс
        self.create_widgets()

        # Загружаем список пользователей
        self.load_users()

    def center_window(self):
        """Центрирование окна"""
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')

    def create_widgets(self):
        """Создание элементов интерфейса"""

        # Верхняя панель с приветствием
        top_frame = tk.Frame(self.window, bg='#2c3e50', height=50)
        top_frame.pack(fill='x')
        top_frame.pack_propagate(False)

        tk.Label(
            top_frame,
            text=f'Администратор: {self.admin_user["Login"]}',
            fg='white',
            bg='#2c3e50',
            font=('Arial', 12, 'bold')
        ).pack(side='left', padx=20, pady=10)

        # Кнопка выхода
        tk.Button(
            top_frame,
            text='Выйти',
            bg='#e74c3c',
            fg='white',
            command=self.logout
        ).pack(side='right', padx=20, pady=10)

        # Основной контейнер
        main_container = tk.Frame(self.window)
        main_container.pack(fill='both', expand=True, padx=10, pady=10)

        # Левая панель - форма для добавления/редактирования
        left_frame = tk.LabelFrame(main_container, text='Управление пользователем', font=('Arial', 10, 'bold'))
        left_frame.pack(side='left', fill='y', padx=5, pady=5)

        # Форма
        form_frame = tk.Frame(left_frame)
        form_frame.pack(padx=10, pady=10)

        # Поля формы
        tk.Label(form_frame, text='Логин:').grid(row=0, column=0, sticky='w', pady=5)
        self.login_entry = tk.Entry(form_frame, width=25)
        self.login_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form_frame, text='Пароль:').grid(row=1, column=0, sticky='w', pady=5)
        self.password_entry = tk.Entry(form_frame, width=25, show='*')
        self.password_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(form_frame, text='Подтверждение пароля:').grid(row=2, column=0, sticky='w', pady=5)
        self.confirm_password_entry = tk.Entry(form_frame, width=25, show='*')
        self.confirm_password_entry.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(form_frame, text='Роль:').grid(row=3, column=0, sticky='w', pady=5)
        self.role_var = tk.StringVar(value='1')
        role_frame = tk.Frame(form_frame)
        role_frame.grid(row=3, column=1, sticky='w', padx=5)

        tk.Radiobutton(
            role_frame,
            text='Пользователь',
            variable=self.role_var,
            value='1'
        ).pack(side='left')

        tk.Radiobutton(
            role_frame,
            text='Администратор',
            variable=self.role_var,
            value='2'
        ).pack(side='left', padx=10)

        # ID пользователя (скрытое поле для редактирования)
        self.user_id_var = tk.StringVar()

        # Кнопки действий
        button_frame = tk.Frame(left_frame)
        button_frame.pack(pady=10)

        self.add_btn = tk.Button(
            button_frame,
            text='➕ Добавить',
            bg='#27ae60',
            fg='white',
            width=12,
            command=self.add_user
        )
        self.add_btn.pack(side='left', padx=2)

        self.update_btn = tk.Button(
            button_frame,
            text='✏️ Обновить',
            bg='#f39c12',
            fg='white',
            width=12,
            state='disabled',
            command=self.update_user
        )
        self.update_btn.pack(side='left', padx=2)

        self.clear_btn = tk.Button(
            button_frame,
            text='🔄 Очистить',
            bg='#95a5a6',
            fg='white',
            width=12,
            command=self.clear_form
        )
        self.clear_btn.pack(side='left', padx=2)

        # Информация о блокировке
        info_frame = tk.LabelFrame(left_frame, text='Статус блокировки')
        info_frame.pack(fill='x', padx=10, pady=10)

        self.blocked_label = tk.Label(
            info_frame,
            text='Выберите пользователя',
            font=('Arial', 9)
        )
        self.blocked_label.pack(pady=5)

        self.unblock_btn = tk.Button(
            info_frame,
            text='🔓 Снять блокировку',
            bg='#3498db',
            fg='white',
            state='disabled',
            command=self.unblock_user
        )
        self.unblock_btn.pack(pady=5)

        # Правая панель - таблица пользователей
        right_frame = tk.LabelFrame(main_container, text='Список пользователей', font=('Arial', 10, 'bold'))
        right_frame.pack(side='right', fill='both', expand=True, padx=5, pady=5)

        # Панель поиска
        search_frame = tk.Frame(right_frame)
        search_frame.pack(fill='x', padx=5, pady=5)

        tk.Label(search_frame, text='Поиск:').pack(side='left')
        self.search_entry = tk.Entry(search_frame, width=30)
        self.search_entry.pack(side='left', padx=5)
        self.search_entry.bind('<KeyRelease>', self.search_users)

        # Таблица
        columns = ('id', 'login', 'role', 'blocked')
        self.tree = ttk.Treeview(right_frame, columns=columns, show='headings', height=20)

        # Заголовки
        self.tree.heading('id', text='ID')
        self.tree.heading('login', text='Логин')
        self.tree.heading('role', text='Роль')
        self.tree.heading('blocked', text='Статус')

        # Ширина колонок
        self.tree.column('id', width=50)
        self.tree.column('login', width=200)
        self.tree.column('role', width=100)
        self.tree.column('blocked', width=100)

        # Скроллбар
        scrollbar = ttk.Scrollbar(right_frame, orient='vertical', command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side='left', fill='both', expand=True, padx=5, pady=5)
        scrollbar.pack(side='right', fill='y', pady=5)

        # Привязка события выбора
        self.tree.bind('<<TreeviewSelect>>', self.on_user_select)

        # Обновить список
        refresh_btn = tk.Button(
            right_frame,
            text='🔄 Обновить список',
            command=self.load_users
        )
        refresh_btn.pack(pady=5)

    def hash_password(self, password):
        """Хеширование пароля"""
        return hashlib.sha256(password.encode()).hexdigest()

    def load_users(self):
        """Загрузка списка пользователей"""
        try:
            import mysql.connector
            conn = mysql.connector.connect(**self.db.config)
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT id, Login, role, blocked FROM logiin ORDER BY id")
            users = cursor.fetchall()

            # Очищаем таблицу
            for item in self.tree.get_children():
                self.tree.delete(item)

            # Заполняем таблицу
            for user in users:
                role_text = 'Администратор' if user['role'] == '2' else 'Пользователь'
                blocked_text = '🔒 Заблокирован' if user['blocked'] else '✅ Активен'

                # Цвет для заблокированных
                tags = ('blocked',) if user['blocked'] else ()

                self.tree.insert('', 'end', values=(
                    user['id'],
                    user['Login'],
                    role_text,
                    blocked_text
                ), tags=tags)

            # Настройка цвета для заблокированных
            self.tree.tag_configure('blocked', foreground='red')

            cursor.close()
            conn.close()

        except Exception as e:
            messagebox.showerror('Ошибка', f'Не удалось загрузить пользователей: {e}')

    def search_users(self, event=None):
        """Поиск пользователей"""
        search_text = self.search_entry.get().lower()

        for item in self.tree.get_children():
            values = self.tree.item(item)['values']
            if search_text in str(values[1]).lower():
                self.tree.selection_set(item)
                self.tree.see(item)
                break

    def on_user_select(self, event):
        """Обработка выбора пользователя"""
        selected = self.tree.selection()
        if not selected:
            return

        # Получаем данные
        item = self.tree.item(selected[0])
        user_id = item['values'][0]
        login = item['values'][1]
        role_text = item['values'][2]
        blocked_text = item['values'][3]

        # Заполняем форму
        self.user_id_var.set(user_id)
        self.login_entry.delete(0, tk.END)
        self.login_entry.insert(0, login)
        self.password_entry.delete(0, tk.END)
        self.confirm_password_entry.delete(0, tk.END)

        # Устанавливаем роль
        role_value = '2' if 'Администратор' in role_text else '1'
        self.role_var.set(role_value)

        # Обновляем кнопки
        self.add_btn.config(state='disabled')
        self.update_btn.config(state='normal')

        # Обновляем информацию о блокировке
        is_blocked = 'Заблокирован' in blocked_text
        if is_blocked:
            self.blocked_label.config(text='🔒 Пользователь заблокирован', fg='red')
            self.unblock_btn.config(state='normal')
        else:
            self.blocked_label.config(text='✅ Пользователь активен', fg='green')
            self.unblock_btn.config(state='disabled')

    def clear_form(self):
        """Очистка формы"""
        self.login_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.confirm_password_entry.delete(0, tk.END)
        self.role_var.set('1')
        self.user_id_var.set('')
        self.blocked_label.config(text='Выберите пользователя', fg='black')
        self.unblock_btn.config(state='disabled')

        # Обновляем кнопки
        self.add_btn.config(state='normal')
        self.update_btn.config(state='disabled')

        # Снимаем выделение
        for item in self.tree.selection():
            self.tree.selection_remove(item)

    def validate_form(self, is_update=False):
        """Валидация формы"""
        login = self.login_entry.get().strip()
        password = self.password_entry.get()
        confirm = self.confirm_password_entry.get()

        if not login:
            messagebox.showerror('Ошибка', 'Введите логин')
            return False

        # При добавлении проверяем пароль
        if not is_update:
            if not password:
                messagebox.showerror('Ошибка', 'Введите пароль')
                return False

            if password != confirm:
                messagebox.showerror('Ошибка', 'Пароли не совпадают')
                return False

        return True

    def check_user_exists(self, login, exclude_id=None):
        """Проверка существования пользователя"""
        try:
            import mysql.connector
            conn = mysql.connector.connect(**self.db.config)
            cursor = conn.cursor()

            if exclude_id:
                cursor.execute("SELECT id FROM logiin WHERE Login = %s AND id != %s", (login, exclude_id))
            else:
                cursor.execute("SELECT id FROM logiin WHERE Login = %s", (login,))

            exists = cursor.fetchone() is not None

            cursor.close()
            conn.close()

            return exists

        except Exception as e:
            print(f"Ошибка проверки: {e}")
            return False

    def add_user(self):
        """Добавление нового пользователя"""
        if not self.validate_form():
            return

        login = self.login_entry.get().strip()
        password = self.password_entry.get()
        role = self.role_var.get()

        # Проверяем существование пользователя
        if self.check_user_exists(login):
            messagebox.showerror('Ошибка', f'Пользователь с логином "{login}" уже существует!')
            return

        try:
            import mysql.connector
            conn = mysql.connector.connect(**self.db.config)
            cursor = conn.cursor()

            # Хешируем пароль
            hashed_password = self.hash_password(password)

            # Добавляем пользователя
            cursor.execute(
                "INSERT INTO logiin (Login, Password, role, blocked) VALUES (%s, %s, %s, %s)",
                (login, hashed_password, role, False)
            )

            conn.commit()

            messagebox.showinfo('Успех', f'Пользователь "{login}" успешно добавлен!')

            # Очищаем форму и обновляем список
            self.clear_form()
            self.load_users()

        except Exception as e:
            messagebox.showerror('Ошибка', f'Не удалось добавить пользователя: {e}')
        finally:
            if 'conn' in locals() and conn.is_connected():
                cursor.close()
                conn.close()

    def update_user(self):
        """Обновление данных пользователя"""
        user_id = self.user_id_var.get()
        if not user_id:
            return

        if not self.validate_form(is_update=True):
            return

        login = self.login_entry.get().strip()
        password = self.password_entry.get()
        role = self.role_var.get()

        # Проверяем существование пользователя с таким логином (кроме текущего)
        if self.check_user_exists(login, user_id):
            messagebox.showerror('Ошибка', f'Пользователь с логином "{login}" уже существует!')
            return

        try:
            import mysql.connector
            conn = mysql.connector.connect(**self.db.config)
            cursor = conn.cursor()

            # Обновляем данные
            if password:  # Если пароль изменен
                hashed_password = self.hash_password(password)
                cursor.execute(
                    "UPDATE logiin SET Login = %s, Password = %s, role = %s WHERE id = %s",
                    (login, hashed_password, role, user_id)
                )
            else:  # Если пароль не меняем
                cursor.execute(
                    "UPDATE logiin SET Login = %s, role = %s WHERE id = %s",
                    (login, role, user_id)
                )

            conn.commit()

            messagebox.showinfo('Успех', f'Данные пользователя обновлены!')

            # Очищаем форму и обновляем список
            self.clear_form()
            self.load_users()

        except Exception as e:
            messagebox.showerror('Ошибка', f'Не удалось обновить данные: {e}')
        finally:
            if 'conn' in locals() and conn.is_connected():
                cursor.close()
                conn.close()

    def unblock_user(self):
        """Снятие блокировки пользователя"""
        user_id = self.user_id_var.get()
        if not user_id:
            return

        # Подтверждение
        if not messagebox.askyesno('Подтверждение', 'Снять блокировку с пользователя?'):
            return

        try:
            import mysql.connector
            conn = mysql.connector.connect(**self.db.config)
            cursor = conn.cursor()

            cursor.execute("UPDATE logiin SET blocked = FALSE WHERE id = %s", (user_id,))

            conn.commit()

            messagebox.showinfo('Успех', 'Блокировка снята')

            # Очищаем форму и обновляем список
            self.clear_form()
            self.load_users()

        except Exception as e:
            messagebox.showerror('Ошибка', f'Не удалось снять блокировку: {e}')
        finally:
            if 'conn' in locals() and conn.is_connected():
                cursor.close()
                conn.close()

    def logout(self):
        """Выход из панели администратора"""
        if messagebox.askyesno('Подтверждение', 'Вы действительно хотите выйти?'):
            self.window.destroy()