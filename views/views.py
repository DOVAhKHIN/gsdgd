# views/views.py (обновленная версия)
import tkinter as tk
from tkinter import messagebox
import hashlib
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))



from database.database import Database
from views.admin_dashboard import AdminDashboard  # Добавляем импорт


class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.db = Database()

        self.root.title('ООО "ЮРЧЕНКО" - Авторизация')
        self.root.geometry('400x300')
        self.root.resizable(False, False)

        self.center_window()

        self.create_widgets()

    def center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def create_widgets(self):
        """Создание элементов интерфейса"""

        # Заголовок
        tk.Label(
            self.root,
            text='ООО "ЮРЧЕНКО"',
            font=('Arial', 20)
        ).pack(pady=20)

        tk.Label(
            self.root,
            text='Вход в систему',
            font=('Arial', 12)
        ).pack()

        # Форма
        frame = tk.Frame(self.root)
        frame.pack(pady=20)

        # Логин
        tk.Label(frame, text='Логин:').grid(row=0, column=0, padx=5, pady=5)
        self.login_entry = tk.Entry(frame, width=25)
        self.login_entry.grid(row=0, column=1, padx=5, pady=5)
        self.login_entry.focus()

        # Пароль
        tk.Label(frame, text='Пароль:').grid(row=1, column=0, padx=5, pady=5)
        self.password_entry = tk.Entry(frame, width=25, show='*')
        self.password_entry.grid(row=1, column=1, padx=5, pady=5)

        # Кнопка входа
        self.password_entry.bind('<Return>', lambda e: self.login())

        self.login_btn = tk.Button(
            self.root,
            text='Войти',
            width=15,
            height=1,
            command=self.login
        )
        self.login_btn.pack(pady=10)

        # Метка для ошибок
        self.error_label = tk.Label(
            self.root,
            text='',
            fg='red',
            font=('Arial', 9)
        )
        self.error_label.pack()

    def hash_password(self, password):
        """Хеширование пароля"""
        return hashlib.sha256(password.encode()).hexdigest()

    def login(self):
        """Обработка входа"""

        # Получаем данные
        login = self.login_entry.get().strip()
        password = self.password_entry.get()

        # Проверка на пустые поля
        if not login or not password:
            self.error_label.config(text='Заполните все поля')
            return

        # Ищем пользователя
        user = self.db.get_user(login)

        if not user:
            self.error_label.config(
                text='Вы ввели неверный логин или пароль.\nПожалуйста проверьте ещё раз введенные данные'
            )
            return

        # Проверяем, не заблокирован ли пользователь
        if user.get('blocked'):
            self.error_label.config(
                text='Ваш аккаунт заблокирован.\nОбратитесь к администратору.'
            )
            return

        # Проверяем пароль
        hashed = self.hash_password(password)

        if user['Password'] != hashed and user['Password'] != password:
            self.error_label.config(
                text='Вы ввели неверный логин или пароль.\nПожалуйста проверьте ещё раз введенные данные'
            )
            return

        # Успешный вход
        self.show_success(user)

    def show_success(self, user):
        """Показ окна успеха"""

        # role = 1 - пользователь
        # role = 2 - администратор
        role_value = user.get('role')

        if role_value == '2':
            role = 'Администратор'
        else:
            role = 'Пользователь'

        # Очищаем поля
        self.login_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.error_label.config(text='')

        # Показываем сообщение
        messagebox.showinfo(
            'Успех',
            f'Добро пожаловать, {user["Login"]}!\n\n'
            f'Роль: {role}'
        )

        # Если администратор - открываем панель администратора
        if role_value == '2':
            AdminDashboard(self.root, user)
        else:
            # Для обычного пользователя показываем информацию
            self.show_info_window(user, role)

    def show_info_window(self, user, role):
        """Окно с информацией о пользователе"""

        info = tk.Toplevel(self.root)
        info.title('Информация')
        info.geometry('300x200')
        info.resizable(False, False)

        # Центрирование
        info.transient(self.root)
        info.grab_set()

        # Содержимое
        tk.Label(info, text='✅ Успешный вход!', font=('Arial', 14)).pack(pady=20)

        tk.Label(info, text=f'Логин: {user["Login"]}').pack()
        tk.Label(info, text=f'ID: {user["id"]}').pack()

        # Цвет роли (красный для админа, синий для пользователя)
        role_color = 'red' if role == 'Администратор' else 'blue'
        tk.Label(
            info,
            text=f'Роль: {role}',
            fg=role_color,
            font=('Arial', 10, 'bold')
        ).pack()

        # Показываем значение роли из БД для информации
        tk.Label(
            info,
            text=f'(код роли: {user.get("role", "не указан")})',
            fg='gray',
            font=('Arial', 8)
        ).pack()

        tk.Button(info, text='OK', width=10, command=info.destroy).pack(pady=20)