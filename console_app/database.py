import psycopg2
from psycopg2 import Error

class DatabaseConnection:
    def __init__(self):
        self.conn_params = {
            'dbname': 'hotel_booking',
            'user': 'postgres',
            'password': 'password',
            'host': 'localhost',
            'port': 5433  # Зверніть увагу: порт 5433, а не 5432!
        }
        self.conn = None

    def connect(self):
        try:
            self.conn = psycopg2.connect(**self.conn_params)
            print("✅ Успішне підключення до бази даних")
            return True
        except Error as e:
            print(f"❌ Помилка підключення: {e}")
            return False

    def disconnect(self):
        if self.conn:
            self.conn.close()
            print("📴 З'єднання закрито")

    def execute_query(self, query, params=None, fetch=False):
        cursor = None
        try:
            cursor = self.conn.cursor()
            cursor.execute(query, params or ())
            
            if fetch:
                result = cursor.fetchall()
                cursor.close()
                return result
            else:
                self.conn.commit()
                cursor.close()
                return True
                
        except Error as e:
            if cursor:
                cursor.close()
            self.conn.rollback()
            print(f"❌ Помилка виконання запиту: {e}")
            return None