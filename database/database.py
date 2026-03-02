import mysql.connector
from mysql.connector import Error

class Database:
    """Класс для работы с БД"""

    def __init__(self):
        self.config = {
            'host': '10.11.13.118',
            'database': 'YUrM1234_Logins1',
            'user': 'YUrM1234_Logins1',
            'password': 'Logins1'
        }

    def get_user(self, login):
        """Получить пользователя по логину"""
        try:
            conn = mysql.connector.connect(**self.config)
            cursor = conn.cursor(dictionary=True)

            cursor.execute("SELECT * FROM logiin WHERE Login = %s", (login,))
            user = cursor.fetchone()

            cursor.close()
            conn.close()

            return user

        except Error as e:
            print(f"Ошибка БД: {e}")
            return None