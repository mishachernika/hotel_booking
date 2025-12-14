# Звіт з лабораторної роботи №5

## Загальна інформація
## ПІБ студента: Чернік Михайло Богданович
## Група: ІПЗ-31
## Тема: Керування БД, оптимізація продуктивності та автоматизація
## Рівень виконання: Рівень 1 (35-49 балів)

## Мета роботи: 
Навчитися аналізувати та оптимізувати продуктивність баз даних через створення індексів та аналіз планів виконання запитів, опанувати механізми автоматизації за допомогою тригерів та представлень, освоїти базові операції адміністрування СУБД, включаючи керування правами доступу та резервне копіювання.

## 1. Аналіз продуктивності запитів

Для лабораторної роботи було обрано три запити для аналізу продуктивності з використанням `EXPLAIN ANALYZE`.
### Запит 1: Статистика по готелях
```sql
EXPLAIN ANALYZE
SELECT 
    h.name,
    h.city,
    COUNT(b.booking_id) as total_bookings,
    SUM(b.total_price) as total_revenue,
    AVG(b.total_price) as avg_booking_value
FROM hotels h
LEFT JOIN rooms r ON h.hotel_id = r.hotel_id
LEFT JOIN bookings b ON r.room_id = b.room_id AND b.status != 'cancelled'
GROUP BY h.hotel_id, h.name, h.city
ORDER BY total_revenue DESC NULLS LAST;
```
**Результати аналізу:**
Типи сканування: послідовне сканування (Seq Scan) таблиць hotels, rooms, bookings.
Типи джойнів: хешові об'єднання (Hash Right Join) для об'єднання таблиць rooms та hotels, bookings та rooms.
Час виконання: 0.736 ms.
Кількість оброблених рядків: bookings — 10 рядків, rooms — 20 рядків, hotels — 10 рядків.
Висновок: Запит виконується швидко, індекси на bookings.status та rooms.hotel_id можуть бути корисні при збільшенні обсягів даних.
### Запит 2: Всі бронювання з інформацією про гостей та готелі
```sql
EXPLAIN ANALYZE
SELECT 
    b.booking_id,
    g.first_name || ' ' || g.last_name AS guest_name,
    h.name AS hotel_name,
    r.room_number,
    b.check_in,
    b.check_out,
    b.total_price,
    b.status
FROM bookings b
JOIN guests g ON b.guest_id = g.guest_id
JOIN rooms r ON b.room_id = r.room_id
JOIN hotels h ON r.hotel_id = h.hotel_id
ORDER BY b.check_in DESC;
```
**Результати аналізу:**
Типи сканування: послідовне сканування (Seq Scan) таблиць bookings, guests, rooms, hotels.
Типи джойнів: хешові об'єднання (Hash Join) для bookings + guests, потім з rooms та hotels.
Час виконання: ~0.85 ms.
Кількість оброблених рядків: bookings — 12 рядків, guests — 12 рядків, rooms — 20 рядків, hotels — 10 рядків.
Висновок: Запит виконується швидко при поточному обсязі даних. Для великих обсягів таблиці bookings та rooms доцільно створити індекси на guest_id та room_id для прискорення джойнів.
### Запит 3: Вільні номери у конкретному готелі на конкретні дати###
```sql
EXPLAIN ANALYZE
SELECT 
    h.name as hotel,
    r.room_number,
    r.room_type,
    r.capacity,
    r.price_per_night
FROM rooms r
JOIN hotels h ON r.hotel_id = h.hotel_id
WHERE h.hotel_id = 1
  AND r.is_available = TRUE
  AND r.room_id NOT IN (
      SELECT room_id 
      FROM bookings 
      WHERE status IN ('confirmed', 'pending')
        AND (
            ('2024-03-14' BETWEEN check_in AND check_out - INTERVAL '1 day')
            OR
            ('2024-03-16' BETWEEN check_in AND check_out - INTERVAL '1 day')
            OR
            (check_in BETWEEN '2024-03-14' AND '2024-03-16')
        )
  )
ORDER BY r.price_per_night;
```
**Результати аналізу:**
Типи сканування: Bitmap Heap Scan по таблиці rooms з умовою на hotel_id та is_available. Використаний індекс idx_rooms_hotel_id.
Підзапит (NOT IN) перевіряє бронювання з індексом idx_bookings_status по статусу.
Джойн: Nested Loop між rooms та hotels.
Час виконання: ~0.167 ms.
Оброблені рядки: rooms — 2 рядки, підзапит на bookings повернув 0 рядків (після фільтрації статусу).
Висновок:
Запит працює ефективно завдяки використанню індексів. Для великих баз рекомендується створювати комбіновані індекси на bookings(room_id, status, check_in, check_out) та на rooms(hotel_id, is_available) для прискорення підзапиту та основного фільтру. Використання Bitmap Heap Scan та Nested Loop показує, що план виконання оптимальний для поточного обсягу даних.

## 2. Створення індексів та перевірка продуктивності 
**Індекс 1: Вільні номери за готелем та доступністю**
```sql
CREATE INDEX IF NOT EXISTS idx_rooms_hotel_available ON rooms(hotel_id, is_available);
```
Перевірка продуктивності:
```sql
EXPLAIN ANALYZE
SELECT 
    h.name as hotel,
    r.room_number,
    r.room_type,
    r.capacity,
    r.price_per_night
FROM rooms r
JOIN hotels h ON r.hotel_id = h.hotel_id
WHERE h.hotel_id = 1
  AND r.is_available = TRUE
  AND r.room_id NOT IN (
      SELECT room_id 
      FROM bookings 
      WHERE status IN ('confirmed', 'pending')
        AND (
            ('2024-03-14' BETWEEN check_in AND check_out - INTERVAL '1 day')
            OR
            ('2024-03-16' BETWEEN check_in AND check_out - INTERVAL '1 day')
            OR
            (check_in BETWEEN '2024-03-14' AND '2024-03-16')
        )
  )
ORDER BY r.price_per_night;
```
**Результати:**
Типи сканування: Seq Scan по таблиці rooms з фільтром (hotel_id = 1 AND is_available) та підзапитом по бронюваннях із Index Scan idx_bookings_status.
Тип джойну: Nested Loop між rooms та hotels.
Час виконання: ~0.146 ms.
Оброблені рядки: rooms — 2 рядки, підзапит на bookings повернув 0 рядків після фільтрації.
Висновок:
Індекс idx_rooms_hotel_available ефективно прискорює вибірку вільних номерів за готелем та доступністю. Використання Index Scan та Nested Loop показує, що запит виконується швидко навіть з підзапитом на бронювання. Для великих баз даних рекомендується створювати комбіновані індекси для ще кращої продуктивності.

**Індекс 2: Бронювання за гостем**
```sql
CREATE INDEX IF NOT EXISTS idx_bookings_guest_id ON bookings(guest_id);
```
Перевірка продуктивності:
```sql
EXPLAIN ANALYZE
SELECT 
    b.booking_id,
    g.first_name || ' ' || g.last_name AS guest_name,
    h.name AS hotel_name,
    r.room_number,
    b.check_in,
    b.check_out,
    b.total_price,
    b.status
FROM bookings b
JOIN guests g ON b.guest_id = g.guest_id
JOIN rooms r ON b.room_id = r.room_id
JOIN hotels h ON r.hotel_id = h.hotel_id
ORDER BY b.check_in DESC;
```
**Результати:**
Типи сканування: Seq Scan по таблицях guests, rooms, hotels; Index Scan використано для bookings за guest_id.
Тип джойнів: Hash Join для об’єднання bookings + guests, потім з rooms та hotels.
Час виконання: ~0.290 ms.
Оброблені рядки: bookings — 13 рядків, guests — 12 рядків, rooms — 20 рядків, hotels — 10 рядків.
Висновок:
Індекс idx_bookings_guest_id прискорює вибірку бронювань для конкретних гостей. Навіть при об’єднанні з іншими таблицями запит виконується ефективно. Це підтверджує, що індекси підвищують продуктивність при пошуку по guest_id.

**Індекс 3: Бронювання за статусом та датами**
```sql
CREATE INDEX IF NOT EXISTS idx_bookings_status_dates 
ON bookings(status, check_in, check_out);
```
Перевірка продуктивності:
```sql
EXPLAIN ANALYZE
SELECT 
    h.name as hotel,
    r.room_number,
    r.room_type,
    r.capacity,
    r.price_per_night
FROM rooms r
JOIN hotels h ON r.hotel_id = h.hotel_id
WHERE h.hotel_id = 1
  AND r.is_available = TRUE
  AND r.room_id NOT IN (
      SELECT room_id 
      FROM bookings 
      WHERE status IN ('confirmed', 'pending')
        AND (
            ('2024-03-14' BETWEEN check_in AND check_out - INTERVAL '1 day')
            OR
            ('2024-03-16' BETWEEN check_in AND check_out - INTERVAL '1 day')
            OR
            (check_in BETWEEN '2024-03-14' AND '2024-03-16')
        )
  )
ORDER BY r.price_per_night;
```
**Результати:**
Типи сканування: Seq Scan на rooms з фільтром (hotel_id = 1 та is_available), підзапит на bookings тепер ефективно використовує індекс idx_bookings_status_dates.
Тип джойну: Nested Loop між rooms та hotels.
Час виконання: ~0.122 ms.
Оброблені рядки: rooms — 2 рядки, підзапит bookings — 0 рядків після фільтрації статусу та дат.
Висновок:
Індекс idx_bookings_status_dates суттєво підвищує продуктивність запиту на пошук вільних номерів з урахуванням бронювань по статусу та датах. Комбінований індекс дозволяє уникнути повного сканування таблиці bookings і прискорює вибірку, що особливо ефективно для великих обсягів даних.

## Реалізація та представлення для спрощення складних запитів 
**Представлення 1: Детальна інформація про бронювання**
```sql
CREATE OR REPLACE VIEW view_bookings_details AS
SELECT 
    b.booking_id,
    g.first_name || ' ' || g.last_name AS guest_name,
    h.name AS hotel_name,
    r.room_number,
    r.room_type,
    b.check_in,
    b.check_out,
    b.total_price,
    b.status
FROM bookings b
JOIN guests g ON b.guest_id = g.guest_id
JOIN rooms r ON b.room_id = r.room_id
JOIN hotels h ON r.hotel_id = h.hotel_id;
```
Призначення представлення:
Представлення view_bookings_details використовується для спрощення доступу до повної інформації про бронювання, включаючи дані про гостя, готель та номер, без необхідності щоразу писати складні JOIN-запити.

**Перевірка роботи представлення:**
```sql
SELECT *
FROM view_bookings_details
WHERE status = 'confirmed'
ORDER BY check_in DESC;
```
![Результат виконання запиту до представлення view_bookings_details](1.png)
Рисунок 1 – Результат виконання запиту до представлення `view_bookings_details`

Результат:
Представлення коректно повертає список підтверджених бронювань з усією необхідною інформацією.
Висновок:
Використання представлення значно спрощує складні SQL-запити, підвищує читабельність коду та зручність роботи з базою даних.

**Представлення 2: Вільні номери у готелях**

```sql
CREATE OR REPLACE VIEW view_available_rooms AS
SELECT 
    h.hotel_id,
    h.name AS hotel_name,
    r.room_id,
    r.room_number,
    r.room_type,
    r.capacity,
    r.price_per_night
FROM rooms r
JOIN hotels h ON r.hotel_id = h.hotel_id
WHERE r.is_available = TRUE
  AND r.room_id NOT IN (
      SELECT room_id
      FROM bookings
      WHERE status IN ('confirmed', 'pending')
  );
```
Призначення представлення:
Представлення view_available_rooms використовується для отримання списку доступних номерів у готелях без активних бронювань. Воно дозволяє швидко аналізувати наявність номерів без необхідності щоразу використовувати вкладені підзапити.

**Перевірка роботи представлення:**
```sql
SELECT *
FROM view_available_rooms
ORDER BY price_per_night;
```
![Результат виконання запиту до представлення](2.png)
Рисунок 2 – Результат виконання запиту до представлення view_available_rooms

Результат:
Представлення коректно відображає список доступних номерів у готелях з інформацією про тип, місткість та вартість проживання.
Висновок:
Використання представлення view_available_rooms спрощує роботу з даними про доступні номери та зменшує складність SQL-запитів, що підвищує ефективність розробки та супроводу бази даних.

## Створення тригера для логування операцій

З метою автоматичного відстеження змін у таблиці бронювань було реалізовано функціонуючий тригер логування операцій. Тригер фіксує всі операції вставки, оновлення та видалення записів у таблиці `bookings`.

### Таблиця журналу операцій
Для зберігання інформації про виконані операції створено окрему таблицю журналу:

```sql
CREATE TABLE IF NOT EXISTS bookings_log (
    log_id SERIAL PRIMARY KEY,
    operation_type TEXT NOT NULL,
    booking_id INT,
    operation_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```
Таблиця зберігає тип виконаної операції, ідентифікатор бронювання та час її виконання.

### Функція-тригер для логування змін

Для обробки подій створено функцію-тригер мовою PL/pgSQL:
```sql
CREATE OR REPLACE FUNCTION log_bookings_changes()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        INSERT INTO bookings_log(operation_type, booking_id)
        VALUES ('INSERT', NEW.booking_id);
    ELSIF TG_OP = 'UPDATE' THEN
        INSERT INTO bookings_log(operation_type, booking_id)
        VALUES ('UPDATE', NEW.booking_id);
    ELSIF TG_OP = 'DELETE' THEN
        INSERT INTO bookings_log(operation_type, booking_id)
        VALUES ('DELETE', OLD.booking_id);
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
```
Функція автоматично визначає тип операції за допомогою змінної TG_OP та записує відповідну інформацію до таблиці журналу.

### Створення тригера

На основі створеної функції було реалізовано тригер для таблиці bookings:
```sql
CREATE TRIGGER trg_log_bookings
AFTER INSERT OR UPDATE OR DELETE
ON bookings
FOR EACH ROW
EXECUTE FUNCTION log_bookings_changes();
```
Тригер спрацьовує після кожної операції вставки, оновлення або видалення запису.

### Перевірка роботи тригера
Для перевірки роботи тригера виконано операцію оновлення запису в таблиці бронювань:
```sql
UPDATE bookings
SET status = 'cancelled'
WHERE booking_id = 1;

SELECT * FROM bookings_log
ORDER BY operation_time DESC;
```
![Результат:](3.png)
Висновок: 
Реалізований тригер коректно фіксує всі основні операції над таблицею бронювань у журналі змін. Використання механізму тригерів дозволяє автоматизувати контроль над даними, підвищує надійність бази даних та забезпечує можливість аудиту виконаних операцій.

## Налаштованя користувача з правильно обмеженими правами доступу
З метою забезпечення безпеки бази даних та розмежування прав доступу було створено окремого користувача з обмеженими привілеями. Користувач має доступ лише до перегляду необхідних даних та створення нових бронювань без можливості змінювати або видаляти існуючі записи.

### Створення користувача: 
```sql
CREATE USER limited_user WITH PASSWORD 'secure_password';
```
Після виконання цієї команди в системі з’являється новий користувач limited_user. Він ще не має жодних прав доступу до таблиць чи послідовностей у базі даних.

### Надання прав доступу
Користувачу надано такі права:
1. Читання таблиць guests та hotels;
2. Читання та вставка записів у таблицю bookings;
3. Доступ до створених представлень.
```sql
GRANT SELECT ON TABLE guests TO limited_user;
GRANT SELECT ON TABLE hotels TO limited_user;

GRANT SELECT, INSERT ON TABLE bookings TO limited_user;

GRANT SELECT ON view_available_rooms, view_bookings_details TO limited_user;
```
Ці права обмежують можливості користувача, забезпечуючи безпеку даних. Водночас користувач може працювати з базою в межах своїх задач.

### Надання прав на послідовності (для автозбільшення ID)
```sql
GRANT USAGE, SELECT ON SEQUENCE bookings_booking_id_seq TO limited_user;
GRANT USAGE, SELECT, INSERT ON SEQUENCE bookings_log_log_id_seq TO limited_user;
```
Це необхідно для того, щоб користувач міг вставляти нові записи у таблиці з автоматичним генеруванням ідентифікаторів. Без цих прав операції INSERT викликали б помилки через відсутність доступу до послідовностей.

### Перевірка доступу користувача
Підключення до бази даних під створеним користувачем:
\c hotel_booking limited_user
Після підключення можна перевіряти, які дії дозволені, а які заборонені. Це допомагає переконатися, що права обмежені правильно.

### Дозволена операція (INSERT)
```sql
INSERT INTO bookings (guest_id, room_id, check_in, check_out, total_price, status)
VALUES (1, 1, '2025-12-20', '2025-12-25', 5000, 'pending');
Результат: успішне додавання нового бронювання.
```
Операція виконалася успішно, що свідчить про правильну конфігурацію прав для вставки записів. Нове бронювання з’являється у таблиці bookings, а тригер автоматично фіксує цю зміну у журналі bookings_log.
![Результат:](4.png)

### Заборонена операція (UPDATE)
```sql
UPDATE bookings
SET status = 'confirmed'
WHERE booking_id = 2;
```
Результат: спроба оновлення не змінила жодного запису (UPDATE 0).
Це демонструє, що користувач не має прав на зміну існуючих записів, що забезпечує безпеку даних.

Висновок:
Реалізоване обмеження прав доступу забезпечує безпеку даних та контроль за внесенням змін. Користувач limited_user може лише переглядати дані та створювати нові бронювання, що дозволяє уникнути небажаних змін або видалень.

## Висновок
Проведений аналіз продуктивності запитів показав, що при поточному обсязі даних запити виконуються швидко, проте використання індексів значно підвищує ефективність вибірки та зменшує час виконання операцій. Створені індекси для таблиць rooms та bookings дозволяють швидко отримувати інформацію про доступні номери, бронювання гостей та фільтрувати записи за статусом та датами. Реалізація представлень спростила складні SQL-запити, підвищила читабельність коду та забезпечила зручний доступ до агрегованих даних. 

Функціонуючий тригер автоматично фіксує всі зміни у таблиці бронювань, що підвищує надійність бази даних та забезпечує можливість аудиту операцій. Налаштування користувача з обмеженими правами доступу дозволяє безпечно працювати з базою, запобігаючи випадковим змінам або видаленням даних. Виконані дії демонструють ефективне керування продуктивністю та безпекою бази даних, а також забезпечують основу для подальшої оптимізації при збільшенні обсягів інформації.

## Контрольні запитання

### 1. Різниця між EXPLAIN та EXPLAIN ANALYZE
- **EXPLAIN** показує план виконання запиту, тобто як PostgreSQL планує обробляти таблиці та джоїни, без фактичного виконання запиту.  
- **EXPLAIN ANALYZE** виконує запит і одночасно показує реальний час виконання та кількість оброблених рядків.  
**Коли використовувати:**  
- EXPLAIN — для швидкої перевірки плану без навантаження на базу.  
- EXPLAIN ANALYZE — для детального аналізу продуктивності та виявлення вузьких місць.

### 2. Типи індексів у PostgreSQL та їх використання
- **B-Tree** — стандартний, ефективний для порівнянь (=, <, >, <=, >=). Використовується для пошуку за ключами та сортування.  
- **Hash** — для швидкого пошуку за рівністю (=), обмежено за функціоналом.  
- **GIN (Generalized Inverted Index)** — для повнотекстового пошуку, масивів, JSONB.  
- **GiST (Generalized Search Tree)** — для геоданих, діапазонів, складних типів даних.  
- **SP-GiST** — для просторових або нестандартних структур даних.  
- **BRIN (Block Range INdex)** — для великих таблиць з послідовними значеннями, наприклад датами.

### 3. Часткові індекси
- Індекси, що охоплюють лише рядки, які задовольняють певну умову (`WHERE`).  
- **Виграш:** зменшення розміру індексу та прискорення вибірки за часто використовуваними умовами.  
- **Приклад:** індекс на бронювання лише зі статусом `confirmed` у таблиці `bookings`.

### 4. VIEW vs MATERIALIZED VIEW
- **VIEW** — логічне представлення, обчислюється під час виконання запиту. Використовується для спрощення складних JOIN-ів.  
- **MATERIALIZED VIEW** — фізично зберігає результат запиту, оновлюється за потребою (`REFRESH MATERIALIZED VIEW`).  
- **Приклад використання:**  
  - VIEW — `view_bookings_details` для швидкого доступу до інформації про бронювання.  
  - MATERIALIZED VIEW — звіт про підсумковий дохід по готелях, який оновлюється раз на день.

### 5. Життєвий цикл тригера
- **BEFORE** — спрацьовує до операції, дозволяє змінити дані або заборонити операцію.  
- **AFTER** — спрацьовує після операції, використовується для логування або зовнішніх ефектів.  
- **INSTEAD OF** — використовується на представленнях, замінює операцію INSERT/UPDATE/DELETE.  
**Життєвий цикл:** створення → спрацьовування при події → виконання дії → видалення (DROP).

### 6. Обмеження прав доступу
- Важливо для безпеки даних та запобігання випадковим або зловмисним змінам.  
- PostgreSQL підтримує гранулярність: бази даних, схеми, таблиці, стовпці, функції, послідовності.

### 7. Логічне vs фізичне резервне копіювання
- **Логічне (pg_dump)** — зберігає структуру та дані у вигляді SQL; легко переносити; повільніше для великих БД.  
- **Фізичне (pg_basebackup)** — копіює файли бази; швидко відновлюється; копія залежить від версії PostgreSQL.

### 8. Каскадні тригери
- Виконуються, якщо одна операція тригера викликає іншу (наприклад, UPDATE викликає тригер на суміжній таблиці).  
- **Приклад:** після вставки бронювання автоматично оновлюється таблиця статистики готелю.

### 9. Вплив індексів на INSERT, UPDATE, DELETE
- Індекси прискорюють SELECT, але уповільнюють вставку, оновлення та видалення, оскільки потрібно оновлювати індекси.  
- Надмірна індексація → зростає навантаження на записи та збільшується використання диску.

### 10. Стратегія Point-in-Time Recovery (PITR)
- Дозволяє відновити БД у конкретний момент часу.  
- Необхідні компоненти PostgreSQL: базова резервна копія (pg_basebackup) та журнали WAL (Write-Ahead Logging).  
- Використовується для відновлення після помилок користувача або збою системи.

