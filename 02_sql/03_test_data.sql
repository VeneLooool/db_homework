\set ON_ERROR_STOP on

SET ROLE variant_01_writer;
SET search_path TO variant_01, public;
SET TIME ZONE 'Europe/Moscow';

BEGIN;

INSERT INTO publishers (name, country, website) VALUES
    ('Азбука',         'Россия', 'https://azbooka.ru'),
    ('АСТ',            'Россия', 'https://ast.ru'),
    ('Эксмо',          'Россия', 'https://eksmo.ru'),
    ('Питер',          'Россия', 'https://www.piter.com'),
    ('Манн, Иванов и Фербер', 'Россия', NULL);

INSERT INTO authors (full_name, country, birth_year) VALUES
    ('Михаил Булгаков',    'Россия',         1891),
    ('Фёдор Достоевский',  'Россия',         1821),
    ('Аркадий Стругацкий', 'Россия',         1925),
    ('Борис Стругацкий',   'Россия',         1933),
    ('Илья Ильф',          'Россия',         1897),
    ('Евгений Петров',     'Россия',         1902),
    ('Терри Пратчетт',     'Великобритания', 1948),
    ('Нил Гейман',         'Великобритания', 1960),
    ('Мартин Клеппман',    'Германия',       NULL),
    ('Стив Макконнелл',    'США',            NULL);

INSERT INTO genres (name) VALUES
    ('Художественная литература'),
    ('Нехудожественная литература');

INSERT INTO genres (name, parent_genre_id)
SELECT v.name, p.genre_id
FROM (VALUES
        ('Классика',       'Художественная литература'),
        ('Фантастика',     'Художественная литература'),
        ('Юмор',           'Художественная литература'),
        ('Программирование', 'Нехудожественная литература')
     ) AS v (name, parent_name)
JOIN genres AS p ON p.name = v.parent_name;

INSERT INTO genres (name, parent_genre_id)
SELECT 'Базы данных', genre_id FROM genres WHERE name = 'Программирование';

INSERT INTO books (isbn, title, publisher_id, published_year, page_count, list_price, stock_qty, is_active)
SELECT v.isbn, v.title, p.publisher_id, v.published_year, v.page_count, v.list_price, v.stock_qty, v.is_active
FROM (VALUES
        (1, '9785389000011', 'Мастер и Маргарита',            'Азбука', 2023, 512,  650.00, 25, true),
        (2, '9785041000022', 'Преступление и наказание',      'Эксмо',  2022, 608,  520.00, 18, true),
        (3, '9785171000033', 'Пикник на обочине',             'АСТ',    2021, 256,  480.00, 12, true),
        (4, '9785171000044', 'Трудно быть богом',             'АСТ',    2020, 288,  450.00,  9, true),
        (5, '9785389000055', 'Двенадцать стульев',            'Азбука', 2022, 448,  590.00, 14, true),
        (6, '9785041000066', 'Благие знамения',               'Эксмо',  2019, 416,  790.00,  6, true),
        (7, '9785446100077', 'Высоконагруженные приложения',  'Питер',  2022, 640, 2890.00,  7, true),
        (8, '9785446100088', 'Совершенный код',               'Питер',  2021, 896, 2490.00,  4, true),
        (9, '9785389000099', 'Собачье сердце',                'Азбука', 2023, 192,  350.00,  0, true),
        (10, '9785041000105', 'Идиот',                         'Эксмо',  2020, 640,  560.00,  0, false)
     ) AS v (n, isbn, title, publisher_name, published_year, page_count, list_price, stock_qty, is_active)
JOIN publishers AS p ON p.name = v.publisher_name
ORDER BY v.n;

INSERT INTO book_authors (book_id, author_id, author_order)
SELECT b.book_id, a.author_id, v.author_order
FROM (VALUES
        ('9785389000011', 'Михаил Булгаков',    1),
        ('9785041000022', 'Фёдор Достоевский',  1),
        ('9785171000033', 'Аркадий Стругацкий', 1),
        ('9785171000033', 'Борис Стругацкий',   2),
        ('9785171000044', 'Аркадий Стругацкий', 1),
        ('9785171000044', 'Борис Стругацкий',   2),
        ('9785389000055', 'Илья Ильф',          1),
        ('9785389000055', 'Евгений Петров',     2),
        ('9785041000066', 'Терри Пратчетт',     1),
        ('9785041000066', 'Нил Гейман',         2),
        ('9785446100077', 'Мартин Клеппман',    1),
        ('9785446100088', 'Стив Макконнелл',    1),
        ('9785389000099', 'Михаил Булгаков',    1),
        ('9785041000105', 'Фёдор Достоевский',  1)
     ) AS v (isbn, author_name, author_order)
JOIN books AS b ON b.isbn = v.isbn
JOIN authors AS a ON a.full_name = v.author_name;

INSERT INTO book_genres (book_id, genre_id)
SELECT b.book_id, g.genre_id
FROM (VALUES
        ('9785389000011', 'Классика'),
        ('9785041000022', 'Классика'),
        ('9785171000033', 'Фантастика'),
        ('9785171000044', 'Фантастика'),
        ('9785389000055', 'Классика'),
        ('9785389000055', 'Юмор'),
        ('9785041000066', 'Фантастика'),
        ('9785041000066', 'Юмор'),
        ('9785446100077', 'Программирование'),
        ('9785446100077', 'Базы данных'),
        ('9785446100088', 'Программирование'),
        ('9785389000099', 'Классика'),
        ('9785041000105', 'Классика')
     ) AS v (isbn, genre_name)
JOIN books AS b ON b.isbn = v.isbn
JOIN genres AS g ON g.name = v.genre_name;

INSERT INTO customers (email, full_name, phone, registered_at) VALUES
    ('anna.smirnova@example.com',   'Анна Смирнова',   '+79161234567', '2025-11-02 09:12+03'),
    ('boris.ivanov@example.com',    'Борис Иванов',    '+79262345678', '2025-11-20 18:40+03'),
    ('vera.petrova@example.com',    'Вера Петрова',    NULL,           '2025-12-05 12:05+03'),
    ('gleb.orlov@example.com',      'Глеб Орлов',      '+79033456789', '2026-01-08 21:30+03'),
    ('dina.kuznetsova@example.com', 'Дина Кузнецова',  '+79854567890', '2026-01-25 10:00+03'),
    ('egor.sokolov@example.com',    'Егор Соколов',    NULL,           '2026-02-14 15:45+03');

INSERT INTO orders (customer_id, ordered_at, status, shipping_address, shipped_at)
SELECT c.customer_id, v.ordered_at::timestamptz, v.status, v.address, v.shipped_at::timestamptz
FROM (VALUES
        ('anna.smirnova@example.com',   '2026-01-10 10:15+03', 'delivered', 'Москва, ул. Тверская, д. 7, кв. 12',       '2026-01-11 12:00+03'),
        ('boris.ivanov@example.com',    '2026-01-12 19:30+03', 'delivered', 'Москва, Ленинский пр-т, д. 30, кв. 5',     '2026-01-13 10:20+03'),
        ('vera.petrova@example.com',    '2026-01-15 08:45+03', 'shipped',   'Казань, ул. Баумана, д. 15, кв. 3',        '2026-01-16 14:00+03'),
        ('anna.smirnova@example.com',   '2026-02-01 13:00+03', 'paid',      'Москва, ул. Тверская, д. 7, кв. 12',       NULL),
        ('gleb.orlov@example.com',      '2026-02-03 22:10+03', 'cancelled', 'Санкт-Петербург, Невский пр-т, д. 50, кв. 8', NULL),
        ('dina.kuznetsova@example.com', '2026-02-10 11:25+03', 'new',       'Екатеринбург, ул. Ленина, д. 21, кв. 40',  NULL),
        ('boris.ivanov@example.com',    '2026-02-12 17:05+03', 'paid',      'Москва, Ленинский пр-т, д. 30, кв. 5',     NULL)
     ) AS v (email, ordered_at, status, address, shipped_at)
JOIN customers AS c ON c.email = v.email
ORDER BY v.ordered_at::timestamptz;

INSERT INTO order_items (order_id, book_id, quantity, unit_price)
SELECT o.order_id, b.book_id, v.quantity, v.unit_price
FROM (VALUES
        ('anna.smirnova@example.com',   '2026-01-10 10:15+03', '9785389000011', 1, 600.00::numeric),
        ('anna.smirnova@example.com',   '2026-01-10 10:15+03', '9785389000055', 1, NULL),
        ('boris.ivanov@example.com',    '2026-01-12 19:30+03', '9785446100077', 1, NULL),
        ('boris.ivanov@example.com',    '2026-01-12 19:30+03', '9785446100088', 1, NULL),
        ('vera.petrova@example.com',    '2026-01-15 08:45+03', '9785171000033', 2, NULL),
        ('anna.smirnova@example.com',   '2026-02-01 13:00+03', '9785041000066', 1, NULL),
        ('anna.smirnova@example.com',   '2026-02-01 13:00+03', '9785171000044', 1, NULL),
        ('gleb.orlov@example.com',      '2026-02-03 22:10+03', '9785041000022', 1, NULL),
        ('dina.kuznetsova@example.com', '2026-02-10 11:25+03', '9785041000022', 1, NULL),
        ('boris.ivanov@example.com',    '2026-02-12 17:05+03', '9785389000011', 1, NULL)
     ) AS v (email, ordered_at, isbn, quantity, unit_price)
JOIN customers AS c ON c.email = v.email
JOIN orders AS o ON o.customer_id = c.customer_id AND o.ordered_at = v.ordered_at::timestamptz
JOIN books AS b ON b.isbn = v.isbn;

INSERT INTO payments (order_id, amount, method, status, paid_at)
SELECT o.order_id, v.amount, v.method, v.status, v.paid_at::timestamptz
FROM (VALUES
        ('anna.smirnova@example.com', '2026-01-10 10:15+03', 1190.00, 'card',      'succeeded', '2026-01-10 10:17+03'),
        ('boris.ivanov@example.com',  '2026-01-12 19:30+03', 5380.00, 'sbp',       'failed',    '2026-01-12 19:31+03'),
        ('boris.ivanov@example.com',  '2026-01-12 19:30+03', 5380.00, 'sbp',       'succeeded', '2026-01-12 19:34+03'),
        ('vera.petrova@example.com',  '2026-01-15 08:45+03',  960.00, 'card',      'succeeded', '2026-01-15 08:46+03'),
        ('anna.smirnova@example.com', '2026-02-01 13:00+03',  500.00, 'gift_card', 'succeeded', '2026-02-01 13:02+03'),
        ('anna.smirnova@example.com', '2026-02-01 13:00+03',  740.00, 'card',      'succeeded', '2026-02-01 13:02+03'),
        ('gleb.orlov@example.com',    '2026-02-03 22:10+03',  520.00, 'card',      'refunded',  '2026-02-03 22:12+03'),
        ('boris.ivanov@example.com',  '2026-02-12 17:05+03',  650.00, 'sbp',       'succeeded', '2026-02-12 17:06+03')
     ) AS v (email, ordered_at, amount, method, status, paid_at)
JOIN customers AS c ON c.email = v.email
JOIN orders AS o ON o.customer_id = c.customer_id AND o.ordered_at = v.ordered_at::timestamptz
ORDER BY v.paid_at::timestamptz, v.status;

INSERT INTO reviews (book_id, customer_id, rating, review_text, created_at)
SELECT b.book_id, c.customer_id, v.rating, v.review_text, v.created_at::timestamptz
FROM (VALUES
        ('9785389000011', 'anna.smirnova@example.com', 5, 'Перечитала в третий раз, издание хорошее.',          '2026-01-20 20:00+03'),
        ('9785389000055', 'anna.smirnova@example.com', 4, 'Смешно, но местами затянуто.',                      '2026-01-22 21:15+03'),
        ('9785446100077', 'boris.ivanov@example.com',  5, 'Лучшая книга про устройство систем хранения.',      '2026-01-25 09:40+03'),
        ('9785446100088', 'boris.ivanov@example.com',  4, NULL,                                                '2026-01-26 10:05+03'),
        ('9785171000033', 'vera.petrova@example.com',  5, 'Короткая и очень сильная повесть.',                 '2026-01-28 18:30+03')
     ) AS v (isbn, email, rating, review_text, created_at)
JOIN books AS b ON b.isbn = v.isbn
JOIN customers AS c ON c.email = v.email
ORDER BY v.created_at::timestamptz;

COMMIT;

SELECT 'publishers' AS table_name, count(*) AS row_count FROM publishers
UNION ALL SELECT 'authors',      count(*) FROM authors
UNION ALL SELECT 'genres',       count(*) FROM genres
UNION ALL SELECT 'books',        count(*) FROM books
UNION ALL SELECT 'book_authors', count(*) FROM book_authors
UNION ALL SELECT 'book_genres',  count(*) FROM book_genres
UNION ALL SELECT 'customers',    count(*) FROM customers
UNION ALL SELECT 'orders',       count(*) FROM orders
UNION ALL SELECT 'order_items',  count(*) FROM order_items
UNION ALL SELECT 'payments',     count(*) FROM payments
UNION ALL SELECT 'reviews',      count(*) FROM reviews;

SELECT b.title,
       p.name AS publisher,
       string_agg(a.full_name, ', ' ORDER BY ba.author_order) AS authors
FROM books AS b
JOIN publishers AS p ON p.publisher_id = b.publisher_id
JOIN book_authors AS ba ON ba.book_id = b.book_id
JOIN authors AS a ON a.author_id = ba.author_id
GROUP BY b.book_id, b.title, p.name
HAVING count(*) > 1
ORDER BY b.title;

SELECT g.name AS genre, parent.name AS parent_genre, count(bg.book_id) AS books
FROM genres AS g
LEFT JOIN genres AS parent ON parent.genre_id = g.parent_genre_id
LEFT JOIN book_genres AS bg ON bg.genre_id = g.genre_id
GROUP BY g.genre_id, g.name, parent.name
ORDER BY parent.name NULLS FIRST, g.name;

SELECT o.order_id, b.title, oi.quantity, oi.unit_price, b.list_price
FROM order_items AS oi
JOIN orders AS o ON o.order_id = oi.order_id
JOIN books AS b ON b.book_id = oi.book_id
ORDER BY o.order_id, b.title;

SELECT order_id, status, items_total, paid_total, items_total - paid_total AS to_pay
FROM order_totals
ORDER BY order_id;

\echo
\echo '==== Проверка ограничений: каждая команда ниже должна завершиться ошибкой ===='
\set ON_ERROR_STOP off

\echo '[1] Отрицательная цена книги, ожидается chk_books_list_price_nonnegative'
INSERT INTO books (isbn, title, publisher_id, list_price)
SELECT '9785000000001', 'Книга с отрицательной ценой', publisher_id, -10.00
FROM publishers WHERE name = 'АСТ';

\echo '[2] Повтор ISBN, ожидается uq_books_isbn'
INSERT INTO books (isbn, title, publisher_id, list_price)
SELECT '9785389000011', 'Дубликат Мастера', publisher_id, 100.00
FROM publishers WHERE name = 'Азбука';

\echo '[3] ISBN не в формате ISBN-13, ожидается chk_books_isbn_format'
INSERT INTO books (isbn, title, publisher_id, list_price)
SELECT '5-389-01234', 'Старый формат ISBN', publisher_id, 100.00
FROM publishers WHERE name = 'Азбука';

\echo '[4] Нулевое количество в позиции заказа, ожидается chk_order_items_quantity_positive'
INSERT INTO order_items (order_id, book_id, quantity)
SELECT min(o.order_id), min(b.book_id), 0
FROM orders AS o, books AS b
WHERE b.isbn = '9785446100088';

\echo '[5] Оценка 6 из 5, ожидается chk_reviews_rating_range'
INSERT INTO reviews (book_id, customer_id, rating)
SELECT b.book_id, c.customer_id, 6
FROM books AS b, customers AS c
WHERE b.isbn = '9785041000022' AND c.email = 'vera.petrova@example.com';

\echo '[6] Второй отзыв того же покупателя на ту же книгу, ожидается uq_reviews_book_customer'
INSERT INTO reviews (book_id, customer_id, rating)
SELECT b.book_id, c.customer_id, 3
FROM books AS b, customers AS c
WHERE b.isbn = '9785389000011' AND c.email = 'anna.smirnova@example.com';

\echo '[7] Email, отличающийся только регистром, ожидается uq_customers_email_lower'
INSERT INTO customers (email, full_name) VALUES ('Anna.Smirnova@Example.com', 'Анна Смирнова');

\echo '[8] Отгрузка раньше оформления, ожидается chk_orders_shipped_after_ordered'
UPDATE orders SET shipped_at = ordered_at - interval '1 day'
WHERE status = 'delivered';

\echo '[9] Удаление автора, у которого есть книги, ожидается fk_book_authors_author (RESTRICT)'
DELETE FROM authors WHERE full_name = 'Михаил Булгаков';

\echo '[10] Неизвестный статус заказа, ожидается chk_orders_status'
UPDATE orders SET status = 'lost' WHERE status = 'new';

\set ON_ERROR_STOP on
SELECT count(*) AS books_after_checks FROM books;
SELECT count(*) AS reviews_after_checks FROM reviews;

RESET ROLE;
