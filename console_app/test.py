import sys
sys.path.append('..')

from console_app.database import DatabaseConnection

db = DatabaseConnection()
if db.connect():
    print("✅ Успішно!")
    db.disconnect()
