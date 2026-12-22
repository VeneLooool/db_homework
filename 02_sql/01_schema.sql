\set ON_ERROR_STOP on

BEGIN;

CREATE SCHEMA variant_01;

SET search_path TO variant_01, public;

CREATE TABLE publishers (
    publisher_id integer GENERATED ALWAYS AS IDENTITY,
    name         varchar(200) NOT NULL,
    country      varchar(80),
    website      varchar(255),
    CONSTRAINT pk_publishers PRIMARY KEY (publisher_id),
    CONSTRAINT uq_publishers_name UNIQUE (name),
    CONSTRAINT chk_publishers_website_http CHECK (website ~ '^https?://')
);

CREATE TABLE authors (
    author_id  integer GENERATED ALWAYS AS IDENTITY,
    full_name  varchar(150) NOT NULL,
    country    varchar(80),
    birth_year smallint,
    CONSTRAINT pk_authors PRIMARY KEY (author_id),
    CONSTRAINT uq_authors_name_country UNIQUE NULLS NOT DISTINCT (full_name, country),
    CONSTRAINT chk_authors_birth_year_range CHECK (birth_year BETWEEN 1000 AND 2026)
);

CREATE TABLE genres (
    genre_id        integer GENERATED ALWAYS AS IDENTITY,
    name            varchar(80) NOT NULL,
    parent_genre_id integer,
    CONSTRAINT pk_genres PRIMARY KEY (genre_id),
    CONSTRAINT uq_genres_name UNIQUE (name),
    CONSTRAINT fk_genres_parent
        FOREIGN KEY (parent_genre_id) REFERENCES genres (genre_id)
        ON UPDATE CASCADE ON DELETE SET NULL,
    CONSTRAINT chk_genres_not_self_parent CHECK (parent_genre_id <> genre_id)
);

CREATE TABLE books (
    book_id        integer GENERATED ALWAYS AS IDENTITY,
    isbn           varchar(13) NOT NULL,
    title          varchar(250) NOT NULL,
    publisher_id   integer NOT NULL,
    published_year smallint,
    page_count     integer,
    list_price     numeric(12,2) NOT NULL,
    stock_qty      integer NOT NULL DEFAULT 0,
    is_active      boolean NOT NULL DEFAULT true,
    CONSTRAINT pk_books PRIMARY KEY (book_id),
    CONSTRAINT uq_books_isbn UNIQUE (isbn),
    CONSTRAINT fk_books_publisher
        FOREIGN KEY (publisher_id) REFERENCES publishers (publisher_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_books_isbn_format CHECK (isbn ~ '^97[89][0-9]{10}$'),
    CONSTRAINT chk_books_published_year_range CHECK (published_year BETWEEN 1450 AND 2100),
    CONSTRAINT chk_books_page_count_positive CHECK (page_count > 0),
    CONSTRAINT chk_books_list_price_nonnegative CHECK (list_price >= 0),
    CONSTRAINT chk_books_stock_qty_nonnegative CHECK (stock_qty >= 0)
);

CREATE TABLE book_authors (
    book_id      integer NOT NULL,
    author_id    integer NOT NULL,
    author_order smallint NOT NULL DEFAULT 1,
    CONSTRAINT pk_book_authors PRIMARY KEY (book_id, author_id),
    CONSTRAINT uq_book_authors_book_order UNIQUE (book_id, author_order),
    CONSTRAINT fk_book_authors_book
        FOREIGN KEY (book_id) REFERENCES books (book_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_book_authors_author
        FOREIGN KEY (author_id) REFERENCES authors (author_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_book_authors_order_positive CHECK (author_order > 0)
);

CREATE TABLE book_genres (
    book_id  integer NOT NULL,
    genre_id integer NOT NULL,
    CONSTRAINT pk_book_genres PRIMARY KEY (book_id, genre_id),
    CONSTRAINT fk_book_genres_book
        FOREIGN KEY (book_id) REFERENCES books (book_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_book_genres_genre
        FOREIGN KEY (genre_id) REFERENCES genres (genre_id)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE customers (
    customer_id   integer GENERATED ALWAYS AS IDENTITY,
    email         varchar(254) NOT NULL,
    full_name     varchar(150) NOT NULL,
    phone         varchar(20),
    registered_at timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_customers PRIMARY KEY (customer_id),
    CONSTRAINT chk_customers_email_format CHECK (email ~ '^[^@\s]+@[^@\s]+\.[^@\s]+$'),
    CONSTRAINT chk_customers_phone_format CHECK (phone ~ '^\+[0-9]{10,15}$')
);

CREATE TABLE orders (
    order_id         integer GENERATED ALWAYS AS IDENTITY,
    customer_id      integer NOT NULL,
    ordered_at       timestamptz NOT NULL DEFAULT now(),
    status           varchar(20) NOT NULL DEFAULT 'new',
    shipping_address varchar(500) NOT NULL,
    shipped_at       timestamptz,
    CONSTRAINT pk_orders PRIMARY KEY (order_id),
    CONSTRAINT fk_orders_customer
        FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_orders_status
        CHECK (status IN ('new', 'paid', 'shipped', 'delivered', 'cancelled')),
    CONSTRAINT chk_orders_shipped_after_ordered CHECK (shipped_at >= ordered_at),
    CONSTRAINT chk_orders_shipped_at_required
        CHECK (status NOT IN ('shipped', 'delivered') OR shipped_at IS NOT NULL)
);

CREATE TABLE order_items (
    order_id   integer NOT NULL,
    book_id    integer NOT NULL,
    quantity   integer NOT NULL,
    unit_price numeric(12,2) NOT NULL,
    CONSTRAINT pk_order_items PRIMARY KEY (order_id, book_id),
    CONSTRAINT fk_order_items_order
        FOREIGN KEY (order_id) REFERENCES orders (order_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_order_items_book
        FOREIGN KEY (book_id) REFERENCES books (book_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_order_items_quantity_positive CHECK (quantity > 0),
    CONSTRAINT chk_order_items_unit_price_nonnegative CHECK (unit_price >= 0)
);

CREATE TABLE payments (
    payment_id integer GENERATED ALWAYS AS IDENTITY,
    order_id   integer NOT NULL,
    amount     numeric(12,2) NOT NULL,
    method     varchar(20) NOT NULL,
    status     varchar(20) NOT NULL DEFAULT 'pending',
    paid_at    timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_payments PRIMARY KEY (payment_id),
    CONSTRAINT fk_payments_order
        FOREIGN KEY (order_id) REFERENCES orders (order_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_payments_amount_positive CHECK (amount > 0),
    CONSTRAINT chk_payments_method CHECK (method IN ('card', 'sbp', 'cash', 'gift_card')),
    CONSTRAINT chk_payments_status CHECK (status IN ('pending', 'succeeded', 'failed', 'refunded'))
);

CREATE TABLE reviews (
    review_id   integer GENERATED ALWAYS AS IDENTITY,
    book_id     integer NOT NULL,
    customer_id integer NOT NULL,
    rating      smallint NOT NULL,
    review_text text,
    created_at  timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT pk_reviews PRIMARY KEY (review_id),
    CONSTRAINT uq_reviews_book_customer UNIQUE (book_id, customer_id),
    CONSTRAINT fk_reviews_book
        FOREIGN KEY (book_id) REFERENCES books (book_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_reviews_customer
        FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT chk_reviews_rating_range CHECK (rating BETWEEN 1 AND 5)
);

CREATE INDEX ix_genres_parent ON genres (parent_genre_id);

CREATE INDEX ix_books_publisher ON books (publisher_id);

-- Поиск по началу названия без учёта регистра: WHERE lower(title) LIKE 'мастер%'
CREATE INDEX ix_books_title_lower ON books (lower(title) text_pattern_ops);

CREATE INDEX ix_book_authors_author ON book_authors (author_id);

CREATE INDEX ix_book_genres_genre ON book_genres (genre_id);

-- Вход и поиск покупателя по email без учёта регистра, заодно запрещает дубли вида Anna@ и anna@
CREATE UNIQUE INDEX uq_customers_email_lower ON customers (lower(email));

-- История заказов покупателя, новые сверху: WHERE customer_id = ? ORDER BY ordered_at DESC
CREATE INDEX ix_orders_customer_ordered ON orders (customer_id, ordered_at DESC);

-- Очередь заказов в работе: WHERE status IN ('new', 'paid') ORDER BY ordered_at
CREATE INDEX ix_orders_open_ordered ON orders (ordered_at) WHERE status IN ('new', 'paid');

CREATE INDEX ix_order_items_book ON order_items (book_id);

CREATE INDEX ix_payments_order ON payments (order_id);

CREATE INDEX ix_reviews_customer ON reviews (customer_id);

CREATE FUNCTION order_items_fill_unit_price() RETURNS trigger
LANGUAGE plpgsql
SET search_path = variant_01, pg_catalog
AS $$
BEGIN
    IF NEW.unit_price IS NULL THEN
        SELECT b.list_price INTO NEW.unit_price
        FROM books AS b
        WHERE b.book_id = NEW.book_id;
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_order_items_fill_unit_price
    BEFORE INSERT ON order_items
    FOR EACH ROW
    EXECUTE FUNCTION order_items_fill_unit_price();

CREATE VIEW order_totals AS
SELECT o.order_id,
       o.customer_id,
       o.status,
       o.ordered_at,
       coalesce(sum(oi.quantity * oi.unit_price), 0)::numeric(12,2) AS items_total,
       coalesce((SELECT sum(p.amount)
                 FROM payments AS p
                 WHERE p.order_id = o.order_id
                   AND p.status = 'succeeded'), 0)::numeric(12,2) AS paid_total
FROM orders AS o
LEFT JOIN order_items AS oi ON oi.order_id = o.order_id
GROUP BY o.order_id;

COMMIT;
