-- Вставка готелів
INSERT INTO hotels (name, city, address, stars, description) VALUES
('Grand Hotel Kyiv', 'Київ', 'вул. Хрещатик, 1', 5, 'Розкішний готель в центрі Києва'),
('Lviv Historical Hotel', 'Львів', 'пл. Ринок, 10', 4, 'Готель у історичному центрі Львова'),
('Odessa Sea View', 'Одеса', 'вул. Дерибасівська, 25', 4, 'Готель з видом на море'),
('Karpaty Resort', 'Івано-Франківськ', 'вул. Незалежності, 15', 3, 'Гірський курорт'),
('Business Hotel Kharkiv', 'Харків', 'пр. Науки, 20', 4, 'Сучасний бізнес-готель'),
('Dnipro Riverside', 'Дніпро', 'Набережна Перемоги, 30', 3, 'Готель на березі Дніпра'),
('Chernivtsi Palace', 'Чернівці', 'вул. Українська, 5', 4, 'Колишній палац'),
('Uzhhorod Castle View', 'Ужгород', 'вул. Замкова, 8', 3, 'Вид на замок'),
('Zaporizhzhia Fortress', 'Запоріжжя', 'острів Хортиця, 1', 3, 'Готель на острові'),
('Vinnytsia Fountain', 'Вінниця', 'вул. Соборна, 12', 4, 'Біля знаменитого фонтану');

-- Вставка гостей
INSERT INTO guests (first_name, last_name, email, phone, passport_number) VALUES
('Іван', 'Петренко', 'ivan.petrenko@example.com', '+380991234567', 'КМ123456'),
('Олена', 'Шевченко', 'olena.shevchenko@example.com', '+380992345678', 'КМ234567'),
('Марія', 'Коваленко', 'maria.kovalenko@example.com', '+380993456789', 'КМ345678'),
('Андрій', 'Бондаренко', 'andriy.bondarenko@example.com', '+380994567890', 'КМ456789'),
('Наталія', 'Ткаченко', 'natali.tkachenko@example.com', '+380995678901', 'КМ567890'),
('Сергій', 'Мельник', 'serhii.melnik@example.com', '+380996789012', 'КМ678901'),
('Вікторія', 'Лисенко', 'viktoria.lysenko@example.com', '+380997890123', 'КМ789012'),
('Дмитро', 'Руденко', 'dmytro.rudenko@example.com', '+380998901234', 'КМ890123'),
('Катерина', 'Мороз', 'kateryna.moroz@example.com', '+380999012345', 'КМ901234'),
('Павло', 'Гриценко', 'pavlo.grytsenko@example.com', '+380990123456', 'КМ012345'),
('Анна', 'Савченко', 'anna.savchenko@example.com', '+380991234569', 'КМ123457'),
('Олександр', 'Кравченко', 'oleksandr.kravchenko@example.com', '+380992345679', 'КМ234568');

-- Вставка номерів (принаймні по 2 номери на готель)
INSERT INTO rooms (hotel_id, room_number, room_type, capacity, price_per_night, is_available) VALUES
(1, '101', 'standard', 2, 2500.00, true),
(1, '102', 'deluxe', 3, 4500.00, true),
(1, '201', 'suite', 4, 7000.00, false),
(2, '15', 'standard', 2, 1800.00, true),
(2, '22', 'deluxe', 2, 3200.00, true),
(3, '301', 'standard', 2, 2000.00, true),
(3, '302', 'suite', 3, 5000.00, true),
(4, '1A', 'standard', 2, 1200.00, true),
(4, '2B', 'family', 4, 2500.00, true),
(5, '501', 'deluxe', 2, 3000.00, true),
(5, '502', 'standard', 2, 2200.00, false),
(6, '101', 'standard', 2, 1500.00, true),
(6, '102', 'family', 4, 2800.00, true),
(7, '201', 'deluxe', 2, 3500.00, true),
(7, '202', 'suite', 3, 5500.00, true),
(8, '15', 'standard', 2, 1300.00, true),
(8, '16', 'standard', 2, 1300.00, true),
(9, '301', 'family', 4, 2700.00, true),
(9, '302', 'standard', 2, 1600.00, true),
(10, '401', 'deluxe', 2, 3800.00, true);

-- Вставка персоналу
INSERT INTO staff (hotel_id, first_name, last_name, position, email, hire_date, salary) VALUES
(1, 'Олександр', 'Іванов', 'manager', 'alex.ivanov@grandhotel.ua', '2020-01-15', 35000.00),
(1, 'Тетяна', 'Сидоренко', 'receptionist', 'tanya.sidorenko@grandhotel.ua', '2021-03-20', 18000.00),
(2, 'Василь', 'Петров', 'manager', 'vasyl.petrov@lvivhotel.ua', '2019-11-10', 32000.00),
(2, 'Ірина', 'Коваль', 'cleaner', 'iryna.koval@lvivhotel.ua', '2022-05-30', 12000.00),
(3, 'Максим', 'Гончаренко', 'security', 'maxym.goncharenko@odessahotel.ua', '2020-07-12', 15000.00),
(3, 'Юлія', 'Шевчук', 'receptionist', 'yulia.shevchuk@odessahotel.ua', '2021-09-01', 17000.00),
(4, 'Андрій', 'Марченко', 'manager', 'andriy.marchenko@karpaty.ua', '2018-06-15', 28000.00),
(5, 'Надія', 'Поліщук', 'receptionist', 'nadiya.polishchuk@businesshotel.ua', '2022-02-10', 16000.00),
(6, 'Володимир', 'Литвин', 'security', 'volodymyr.lytvyn@dniprohotel.ua', '2021-04-25', 14000.00),
(7, 'Ольга', 'Білик', 'manager', 'olga.bilyk@chernivtsihotel.ua', '2019-08-30', 31000.00);

-- Вставка бронювань
INSERT INTO bookings (guest_id, room_id, check_in, check_out, total_price, status, notes) VALUES
(1, 1, '2024-03-10', '2024-03-15', 12500.00, 'completed', 'Бізнес-поїздка'),
(2, 4, '2024-03-12', '2024-03-14', 3600.00, 'completed', 'Туристичний візит'),
(3, 7, '2024-03-20', '2024-03-25', 25000.00, 'confirmed', 'Сімейна відпустка'),
(4, 2, '2024-04-01', '2024-04-05', 18000.00, 'confirmed', 'День народження'),
(5, 5, '2024-04-10', '2024-04-12', 6400.00, 'cancelled', 'Зміна планів'),
(6, 3, '2024-05-01', '2024-05-07', 49000.00, 'pending', 'Корпоративна подія'),
(7, 6, '2024-05-15', '2024-05-20', 10000.00, 'confirmed', 'Романтична подорож'),
(8, 8, '2024-06-01', '2024-06-03', 2600.00, 'confirmed', 'Короткий відпочинок'),
(9, 9, '2024-06-10', '2024-06-15', 12500.00, 'pending', 'Сімейні канікули'),
(10, 10, '2024-07-01', '2024-07-05', 12000.00, 'confirmed', 'Конференція'),
(11, 11, '2024-07-10', '2024-07-12', 4400.00, 'confirmed', 'Бізнес-зустріч'),
(12, 12, '2024-08-01', '2024-08-07', 9000.00, 'pending', 'Літні канікули');