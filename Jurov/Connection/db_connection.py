from peewee import *

# Параметры подключения к БД
DB_NAME = 'jurov'
DB_USER = 'root'
DB_PASSWORD = ''
DB_HOST = 'localhost'
DB_PORT = 3306

# Подключение
db = MySQLDatabase(
    DB_NAME,
    user=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT
)

def test_connection():
    try:
        db.connect()
        print("✅ Подключение к БД успешно")
        db.close()
        return True
    except Exception as e:
        print(f"❌ Ошибка подключения: {e}")
        return False