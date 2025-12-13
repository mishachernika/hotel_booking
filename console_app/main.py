from database import DatabaseConnection

def display_menu():
    print("\n" + "="*50)
    print("СИСТЕМА БРОНЮВАННЯ ГОСТЕЛІВ")
    print("="*50)
    print("1. Переглянути всі готелі")
    print("2. Переглянути всіх гостей")
    print("3. Переглянути всі бронювання")
    print("4. Додати нового гостя")
    print("5. Оновити дані гостя (UPDATE)")
    print("6. Створити бронювання")
    print("7. Скасувати бронювання")
    print("8. Видалити гостя (DELETE)")
    print("9. Пошук вільних номерів")
    print("10. Статистика по готелям")
    print("11. Переглянути персонал") 
    print("0. Вихід")
    print("="*50)
    return input("Оберіть опцію: ")

def display_hotels(db):
    query = "SELECT hotel_id, name, city, stars, address FROM hotels ORDER BY name"
    result = db.execute_query(query, fetch=True)
    
    if result:
        print("\n" + "-"*120)
        print(f"{'ID':<5} {'Назва':<30} {'Місто':<15} {'Зірок':<8} {'Адреса':<40}")
        print("-"*120)
        for row in result:
            print(f"{row[0]:<5} {row[1]:<30} {row[2]:<15} {row[3]:<8} {row[4]:<40}")
        print("-"*120)
    else:
        print("Готелі не знайдено")

def display_guests(db):
    query = "SELECT guest_id, first_name, last_name, email, phone FROM guests ORDER BY last_name"
    result = db.execute_query(query, fetch=True)
    
    if result:
        print("\n" + "-"*90)
        print(f"{'ID':<5} {'Ім\'я':<15} {'Прізвище':<15} {'Email':<30} {'Телефон':<15}")
        print("-"*90)
        for row in result:
            print(f"{row[0]:<5} {row[1]:<15} {row[2]:<15} {row[3]:<30} {row[4]:<15}")
        print("-"*90)
    else:
        print("Гості не знайдено")

def display_bookings(db):
    query = """
        SELECT b.booking_id, g.first_name || ' ' || g.last_name, h.name,
               b.check_in, b.check_out, b.total_price, b.status
        FROM bookings b
        JOIN guests g ON b.guest_id = g.guest_id
        JOIN rooms r ON b.room_id = r.room_id
        JOIN hotels h ON r.hotel_id = h.hotel_id
        ORDER BY b.created_at DESC
    """
    result = db.execute_query(query, fetch=True)
    
    if result:
        print("\n" + "-"*100)
        print(f"{'ID':<5} {'Гість':<20} {'Готель':<20} {'Заїзд':<12} {'Виїзд':<12} {'Сума':<12} {'Статус':<12}")
        print("-"*100)
        for row in result:
            print(f"{row[0]:<5} {row[1]:<20} {row[2]:<20} {row[3]:<12} {row[4]:<12} {row[5]:<12} {row[6]:<12}")
        print("-"*100)
    else:
        print("Бронювання не знайдено")

def add_guest(db):
    print("\n--- Додавання нового гостя ---")
    first_name = input("Ім'я: ")
    last_name = input("Прізвище: ")
    email = input("Email: ")
    phone = input("Телефон: ")
    passport = input("Номер паспорта: ")
    
    query = """
        INSERT INTO guests (first_name, last_name, email, phone, passport_number)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING guest_id
    """
    
    result = db.execute_query(query, (first_name, last_name, email, phone, passport), fetch=True)
    if result:
        print(f"✅ Гостя додано з ID: {result[0][0]}")
    else:
        print("❌ Помилка додавання гостя")

def update_guest_info(db):
    """UPDATE операція: оновлення даних гостя"""
    print("\n--- Оновлення даних гостя ---")
    
    # Спочатку покажемо всіх гостей
    display_guests(db)
    
    guest_id = input("\nВведіть ID гостя для оновлення: ")
    
    # Отримаємо поточні дані гостя
    query = "SELECT first_name, last_name, email, phone FROM guests WHERE guest_id = %s"
    result = db.execute_query(query, (guest_id,), fetch=True)
    
    if not result:
        print("❌ Гостя з таким ID не знайдено")
        return
    
    current_data = result[0]
    print(f"\nПоточні дані гостя #{guest_id}:")
    print(f"Ім'я: {current_data[0]}")
    print(f"Прізвище: {current_data[1]}")
    print(f"Email: {current_data[2]}")
    print(f"Телефон: {current_data[3]}")
    
    # Запитуємо нові дані
    print("\nВведіть нові дані (залишіть пустим, щоб не змінювати):")
    new_first = input(f"Нове ім'я [{current_data[0]}]: ") or current_data[0]
    new_last = input(f"Нове прізвище [{current_data[1]}]: ") or current_data[1]
    new_email = input(f"Новий email [{current_data[2]}]: ") or current_data[2]
    new_phone = input(f"Новий телефон [{current_data[3]}]: ") or current_data[3]
    
    # Виконуємо UPDATE
    update_query = """
        UPDATE guests 
        SET first_name = %s, last_name = %s, email = %s, phone = %s
        WHERE guest_id = %s
    """
    
    if db.execute_query(update_query, (new_first, new_last, new_email, new_phone, guest_id)):
        print("✅ Дані гостя оновлено успішно!")
    else:
        print("❌ Помилка оновлення даних")


def cancel_booking(db):
    """DELETE/UPDATE операція: скасування бронювання"""
    print("\n--- Скасування бронювання ---")
    
    # Покажемо всі активні бронювання
    query = """
        SELECT b.booking_id, g.first_name || ' ' || g.last_name, h.name,
               b.check_in, b.check_out, b.status
        FROM bookings b
        JOIN guests g ON b.guest_id = g.guest_id
        JOIN rooms r ON b.room_id = r.room_id
        JOIN hotels h ON r.hotel_id = h.hotel_id
        WHERE b.status IN ('confirmed', 'pending')
        ORDER BY b.check_in
    """
    result = db.execute_query(query, fetch=True)
    
    if result:
        print("\n" + "-"*80)
        print(f"{'ID':<5} {'Гість':<20} {'Готель':<20} {'Заїзд':<12} {'Виїзд':<12} {'Статус':<10}")
        print("-"*80)
        for row in result:
            print(f"{row[0]:<5} {row[1]:<20} {row[2]:<20} {row[3]:<12} {row[4]:<12} {row[5]:<10}")
        print("-"*80)
    else:
        print("Активних бронювань не знайдено")
        return
    
    booking_id = input("\nВведіть ID бронювання для скасування: ")
    
    # Підтвердження
    confirm = input(f"Ви впевнені, що хочете скасувати бронювання #{booking_id}? (так/ні): ")
    
    if confirm.lower() == 'так':
        # UPDATE замість DELETE (міняємо статус)
        update_query = "UPDATE bookings SET status = 'cancelled' WHERE booking_id = %s"
        
        if db.execute_query(update_query, (booking_id,)):
            print("✅ Бронювання успішно скасовано!")
        else:
            print("❌ Помилка скасування бронювання")
    else:
        print("Скасування відмінено")


def delete_guest(db):
    """DELETE операція: повне видалення гостя"""
    print("\n--- Видалення гостя ---")
    
    # Покажемо всіх гостей
    display_guests(db)
    
    guest_id = input("\nВведіть ID гостя для видалення: ")
    
    # Перевіримо, чи є у гостя активні бронювання
    check_query = """
        SELECT COUNT(*) FROM bookings 
        WHERE guest_id = %s AND status IN ('confirmed', 'pending')
    """
    result = db.execute_query(check_query, (guest_id,), fetch=True)
    
    if result and result[0][0] > 0:
        print("❌ Неможливо видалити гостя - у нього є активні бронювання!")
        print("   Спочатку скасуйте всі бронювання цього гостя")
        return
    
    # Підтвердження
    confirm = input(f"Ви впевнені, що хочете видалити гостя #{guest_id}? (так/ні): ")
    
    if confirm.lower() == 'так':
        delete_query = "DELETE FROM guests WHERE guest_id = %s"
        
        if db.execute_query(delete_query, (guest_id,)):
            print("✅ Гостя успішно видалено!")
        else:
            print("❌ Помилка видалення гостя")
    else:
        print("Видалення відмінено")

def search_available_rooms(db):
    print("\n--- Пошук вільних номерів ---")
    city = input("Місто: ")
    check_in = input("Дата заїзду (РРРР-ММ-ДД): ")
    check_out = input("Дата виїзду (РРРР-ММ-ДД): ")
    
    query = """
        SELECT h.name, r.room_number, r.room_type, r.capacity, r.price_per_night
        FROM rooms r
        JOIN hotels h ON r.hotel_id = h.hotel_id
        WHERE h.city = %s
          AND r.is_available = TRUE
          AND r.room_id NOT IN (
              SELECT room_id 
              FROM bookings 
              WHERE status IN ('confirmed', 'pending')
                AND (
                    (%s BETWEEN check_in AND check_out - INTERVAL '1 day')
                    OR
                    (%s BETWEEN check_in AND check_out - INTERVAL '1 day')
                    OR
                    (check_in BETWEEN %s AND %s)
                )
          )
        ORDER BY r.price_per_night
    """
    
    result = db.execute_query(query, (city, check_in, check_out, check_in, check_out), fetch=True)
    
    if result and len(result) > 0:
        print("\n" + "-"*80)
        print(f"{'Готель':<20} {'Номер':<10} {'Тип':<10} {'Місць':<8} {'Ціна/ніч':<12}")
        print("-"*80)
        for row in result:
            print(f"{row[0]:<20} {row[1]:<10} {row[2]:<10} {row[3]:<8} {row[4]:<12.2f}")
        print("-"*80)
    else:
        print("😞 Вільних номерів не знайдено")

def hotel_statistics(db):
    query = """
        SELECT 
            h.name,
            h.city,
            COUNT(b.booking_id) as total_bookings,
            COALESCE(SUM(b.total_price), 0) as total_revenue,
            COALESCE(AVG(b.total_price), 0) as avg_booking_value
        FROM hotels h
        LEFT JOIN rooms r ON h.hotel_id = r.hotel_id
        LEFT JOIN bookings b ON r.room_id = b.room_id AND b.status != 'cancelled'
        GROUP BY h.hotel_id, h.name, h.city
        ORDER BY total_revenue DESC
    """
    
    result = db.execute_query(query, fetch=True)
    
    if result:
        print("\n" + "="*80)
        print("СТАТИСТИКА ПО ГОСТЕЛЯМ")
        print("="*80)
        print(f"{'Готель':<20} {'Місто':<15} {'Бронювань':<12} {'Дохід':<15} {'Сер. сума':<12}")
        print("-"*80)
        for row in result:
            print(f"{row[0]:<20} {row[1]:<15} {row[2]:<12} {row[3]:<15.2f} {row[4]:<12.2f}")
        print("="*80)
    else:
        print("❌ Помилка отримання статистики")

def create_booking(db):
    """CREATE операція: створення нового бронювання"""
    print("\n--- Створення нового бронювання ---")
    
    # Показати гостей
    display_guests(db)
    guest_id = input("\nВведіть ID гостя: ")
    
    # Показати доступні номери
    city = input("Введіть місто: ")
    check_in = input("Дата заїзду (РРРР-ММ-ДД): ")
    check_out = input("Дата виїзду (РРРР-ММ-ДД): ")
    
    # Пошук вільних номерів
    query = """
        SELECT r.room_id, h.name, r.room_number, r.room_type, 
               r.capacity, r.price_per_night
        FROM rooms r
        JOIN hotels h ON r.hotel_id = h.hotel_id
        WHERE h.city = %s
          AND r.is_available = TRUE
          AND r.room_id NOT IN (
              SELECT room_id 
              FROM bookings 
              WHERE status IN ('confirmed', 'pending')
                AND (
                    (%s BETWEEN check_in AND check_out - INTERVAL '1 day')
                    OR
                    (%s BETWEEN check_in AND check_out - INTERVAL '1 day')
                    OR
                    (check_in BETWEEN %s AND %s)
                )
          )
        ORDER BY r.price_per_night
    """
    
    rooms = db.execute_query(query, (city, check_in, check_out, check_in, check_out), fetch=True)
    
    if not rooms or len(rooms) == 0:
        print("😞 Вільних номерів не знайдено")
        return
    
    print("\nДоступні номери:")
    print("-"*80)
    print(f"{'ID':<5} {'Готель':<20} {'Номер':<10} {'Тип':<10} {'Місць':<8} {'Ціна/ніч':<12}")
    print("-"*80)
    for room in rooms:
        print(f"{room[0]:<5} {room[1]:<20} {room[2]:<10} {room[3]:<10} {room[4]:<8} {room[5]:<12.2f}")
    print("-"*80)
    
    room_id = input("\nВведіть ID вибраного номеру: ")
    
    # Розрахувати кількість днів і загальну ціну
    try:
        from datetime import datetime
        check_in_date = datetime.strptime(check_in, "%Y-%m-%d")
        check_out_date = datetime.strptime(check_out, "%Y-%m-%d")
        nights = (check_out_date - check_in_date).days
        
        # Знайти ціну вибраного номеру
        room_price = None
        for room in rooms:
            if str(room[0]) == room_id:
                room_price = room[5]
                break
        
        if not room_price:
            print("❌ Номер не знайдено")
            return
        
        total_price = room_price * nights
        
        print(f"\nДеталі бронювання:")
        print(f"Гість ID: {guest_id}")
        print(f"Номер ID: {room_id}")
        print(f"Заїзд: {check_in}")
        print(f"Виїзд: {check_out}")
        print(f"Нічей: {nights}")
        print(f"Ціна за ніч: {room_price:.2f} грн")
        print(f"Загальна сума: {total_price:.2f} грн")
        
        confirm = input("\nПідтвердити бронювання? (так/ні): ")
        
        if confirm.lower() == 'так':
            insert_query = """
                INSERT INTO bookings 
                (guest_id, room_id, check_in, check_out, total_price, status)
                VALUES (%s, %s, %s, %s, %s, 'confirmed')
                RETURNING booking_id
            """
            
            result = db.execute_query(insert_query, (guest_id, room_id, check_in, check_out, total_price), fetch=True)
            if result:
                print(f"✅ Бронювання успішно створено! ID: {result[0][0]}")
            else:
                print("❌ Помилка створення бронювання")
        else:
            print("Бронювання скасовано")
            
    except ValueError as e:
        print(f"❌ Помилка дати: {e}")

def display_staff(db):
    """Перегляд персоналу готелів"""
    query = """
        SELECT s.staff_id, h.name as hotel, s.first_name, s.last_name, 
               s.position, s.email, s.hire_date
        FROM staff s
        JOIN hotels h ON s.hotel_id = h.hotel_id
        ORDER BY h.name, s.position
    """
    result = db.execute_query(query, fetch=True)
    
    if result:
        print("\n" + "-"*100)
        print(f"{'ID':<5} {'Готель':<20} {'Ім\'я':<15} {'Прізвище':<15} {'Посада':<15} {'Email':<25} {'Прийнято':<12}")
        print("-"*100)
        for row in result:
            print(f"{row[0]:<5} {row[1]:<20} {row[2]:<15} {row[3]:<15} {row[4]:<15} {row[5]:<25} {row[6]:<12}")
        print("-"*100)
    else:
        print("Персонал не знайдено")

def main():
    db = DatabaseConnection()
    
    if not db.connect():
        print("Не вдалося підключитися до бази даних")
        return
    
    while True:
        choice = display_menu()
        
        if choice == '1':
            display_hotels(db)
            
        elif choice == '2':
            display_guests(db)
            
        elif choice == '3':
            display_bookings(db)
            
        elif choice == '4':
            add_guest(db)
            
        elif choice == '5':  # НОВА ОПЦІЯ
            update_guest_info(db)
            
        elif choice == '6':
            create_booking(db)  # ВИКЛИКАЄМО ФУНКЦІЮ!
            
        elif choice == '7':  # ЗАМІНИ ЦЕ
            cancel_booking(db)  # а не print("Функціонал скасування...")
            
        elif choice == '8':  # НОВА ОПЦІЯ
            delete_guest(db)
            
        elif choice == '9':  # ОНОВЛЕНА ОПЦІЯ
            search_available_rooms(db)
            
        elif choice == '10':  # ОНОВЛЕНА ОПЦІЯ
            hotel_statistics(db)

        elif choice == '11':
            display_staff(db) 
            
        elif choice == '0':
            print("\n👋 Дякуємо за використання системи!")
            break
            
        else:
            print("\n❌ Невірна опція! Спробуйте ще раз.")
        
        if choice != '0':
            input("\nНатисніть Enter для продовження...")
    
    db.disconnect()

if __name__ == "__main__":
    main()