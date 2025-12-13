-- 1. Простий запит: всі готелі у Києві
SELECT name, address, stars, description
FROM hotels
WHERE city = 'Київ'
ORDER BY stars DESC;

-- 2. Запит з JOIN: бронювання з іменами гостей та назвами готелів
SELECT 
    b.booking_id,
    g.first_name || ' ' || g.last_name as guest_name,
    h.name as hotel_name,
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

-- 3. Агрегатний запит: статистика по готелям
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

-- 4. Запит з підзапитом: гості, які робили бронювання дорожче за середнє
SELECT 
    g.first_name,
    g.last_name,
    g.email,
    b.total_price
FROM guests g
JOIN bookings b ON g.guest_id = b.guest_id
WHERE b.total_price > (
    SELECT AVG(total_price) 
    FROM bookings 
    WHERE status != 'cancelled'
)
ORDER BY b.total_price DESC;

-- 5. Запит з кількома JOIN: вільні номери у конкретному готелі на конкретні дати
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