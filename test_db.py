import psycopg2

try:
    conn = psycopg2.connect(
        dbname='hotel_booking',
        user='postgres',
        password='password',
        host='localhost',
        port=5433  # важливо: 5433, а не 5432!
    )
    print("✅ Успішне підключення до бази даних!")
    
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM hotels;")
    count = cursor.fetchone()[0]
    print(f"✅ В базі даних {count} готелів")
    
    conn.close()
    
except Exception as e:
    print(f"❌ Помилка: {e}")
