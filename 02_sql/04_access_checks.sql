\set ON_ERROR_STOP off
\pset null '(null)'
SET TIME ZONE 'Europe/Moscow';

\echo '==== Роли и членство ===='
SELECT rolname, rolcanlogin, rolsuper, rolcreaterole, rolcreatedb, rolreplication, rolbypassrls
FROM pg_roles
WHERE rolname LIKE 'variant_01_%'
ORDER BY rolname;

SELECT m.rolname AS member, g.rolname AS member_of
FROM pg_auth_members AS am
JOIN pg_roles AS m ON m.oid = am.member
JOIN pg_roles AS g ON g.oid = am.roleid
WHERE m.rolname LIKE 'variant_01_%'
ORDER BY member;

\echo '==== Матрица прав на таблицы через has_table_privilege ===='
SELECT r.rolname,
       has_table_privilege(r.rolname, 'variant_01.books', 'SELECT') AS can_select,
       has_table_privilege(r.rolname, 'variant_01.books', 'INSERT') AS can_insert,
       has_table_privilege(r.rolname, 'variant_01.books', 'UPDATE') AS can_update,
       has_table_privilege(r.rolname, 'variant_01.books', 'DELETE') AS can_delete,
       has_table_privilege(r.rolname, 'variant_01.books', 'TRUNCATE') AS can_truncate,
       has_schema_privilege(r.rolname, 'variant_01', 'CREATE') AS can_create_in_schema
FROM pg_roles AS r
WHERE r.rolname IN ('variant_01_admin', 'variant_01_writer', 'variant_01_reader')
ORDER BY r.rolname;

\echo '==== Прямые права PUBLIC в схеме variant_01 ===='
-- Ожидается 0 строк: PUBLIC не получает прав на объекты схемы
SELECT c.relname, a.privilege_type
FROM pg_class AS c
JOIN pg_namespace AS n ON n.oid = c.relnamespace
CROSS JOIN LATERAL aclexplode(c.relacl) AS a
WHERE n.nspname = 'variant_01' AND a.grantee = 0;

\echo '==== reader: чтение разрешено, запись запрещена ===='
SET ROLE variant_01_reader;
SELECT current_user;

-- Ожидается успех
SELECT count(*) AS books_cnt FROM variant_01.books;

-- Ожидается успех: представление тоже доступно на чтение
SELECT order_id, items_total, paid_total FROM variant_01.order_totals ORDER BY order_id LIMIT 3;

-- Ожидается ERROR: permission denied for table authors
INSERT INTO variant_01.authors (full_name) VALUES ('Недопустимая запись');

-- Ожидается ERROR: permission denied for table books
UPDATE variant_01.books SET list_price = 0 WHERE isbn = '9785389000011';

-- Ожидается ERROR: permission denied for table reviews
DELETE FROM variant_01.reviews;

-- Ожидается ERROR: permission denied for schema variant_01
CREATE TABLE variant_01.reader_table (id integer);
RESET ROLE;

\echo '==== writer: DML разрешён, DDL и TRUNCATE запрещены ===='
SET ROLE variant_01_writer;
SELECT current_user;

BEGIN;
-- Ожидается успех, identity выдаёт новый author_id
INSERT INTO variant_01.authors (full_name, country) VALUES ('Тестовый автор', 'Россия');
SELECT author_id, full_name FROM variant_01.authors ORDER BY author_id DESC LIMIT 1;

-- Ожидается успех: UPDATE 1
UPDATE variant_01.authors SET country = 'Беларусь' WHERE full_name = 'Тестовый автор';

-- Ожидается успех: DELETE 1
DELETE FROM variant_01.authors WHERE full_name = 'Тестовый автор';
ROLLBACK;

-- Ожидается ERROR: permission denied for schema variant_01
CREATE TABLE variant_01.writer_table (id integer);

-- Ожидается ERROR: permission denied for table reviews
TRUNCATE variant_01.reviews;

-- Ожидается ERROR: must be owner of table books
ALTER TABLE variant_01.books ADD COLUMN note text;

-- Ожидается ERROR: must be owner of table payments
DROP TABLE variant_01.payments;

-- Ожидается ERROR: permission denied for sequence authors_author_id_seq, setval требует UPDATE
SELECT setval('variant_01.authors_author_id_seq', 1000);
RESET ROLE;

\echo '==== admin без SET ROLE: объект принадлежит admin, default privileges не срабатывают ===='
SET SESSION AUTHORIZATION variant_01_admin;
SELECT session_user, current_user;

-- Ожидается успех: admin может создавать объекты, так как входит в группу владельца схемы
CREATE TABLE variant_01.tmp_admin_owned (id integer);
SELECT tableowner FROM pg_tables WHERE schemaname = 'variant_01' AND tablename = 'tmp_admin_owned';
RESET SESSION AUTHORIZATION;

SET ROLE variant_01_writer;
-- Ожидается ERROR: permission denied, владелец таблицы admin, а не variant_01_owner
INSERT INTO variant_01.tmp_admin_owned VALUES (1);
RESET ROLE;

SET SESSION AUTHORIZATION variant_01_admin;
DROP TABLE variant_01.tmp_admin_owned;
RESET SESSION AUTHORIZATION;

\echo '==== admin через SET ROLE variant_01_owner: default privileges раздают права ===='
SET SESSION AUTHORIZATION variant_01_admin;
SET ROLE variant_01_owner;
SELECT session_user, current_user;

-- Ожидается успех: таблицу создаёт роль-владелец
CREATE TABLE variant_01.promo_codes (
    promo_code_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code          varchar(30) NOT NULL UNIQUE,
    discount_pct  smallint NOT NULL CHECK (discount_pct BETWEEN 1 AND 90)
);
SELECT tableowner FROM pg_tables WHERE schemaname = 'variant_01' AND tablename = 'promo_codes';
RESET ROLE;
RESET SESSION AUTHORIZATION;

SET ROLE variant_01_writer;
-- Ожидается успех: права на новую таблицу и её sequence пришли из ALTER DEFAULT PRIVILEGES
INSERT INTO variant_01.promo_codes (code, discount_pct) VALUES ('WINTER10', 10);
RESET ROLE;

SET ROLE variant_01_reader;
-- Ожидается успех: чтение новой таблицы
SELECT code, discount_pct FROM variant_01.promo_codes;
-- Ожидается ERROR: permission denied for table promo_codes
DELETE FROM variant_01.promo_codes;
RESET ROLE;

SET SESSION AUTHORIZATION variant_01_admin;
SET ROLE variant_01_owner;
-- Ожидается успех: убираем демонстрационную таблицу
DROP TABLE variant_01.promo_codes;
RESET ROLE;
RESET SESSION AUTHORIZATION;

SELECT session_user, current_user;
