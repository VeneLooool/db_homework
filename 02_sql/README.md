# Задание 2. Схема, таблицы, роли и пользователи

Вариант 1, схема `variant_01`, база `course_db`, PostgreSQL 16.

## Порядок выполнения

| Файл | Что делает | Под какой ролью |
|------|------------|-----------------|
| `01_schema.sql` | Создаёт схему, 11 таблиц, ограничения, индексы, триггер и представление `order_totals` в одной транзакции | администратор БД (`postgres`) |
| `02_roles.sql` | Создаёт три группы и трёх пользователей, передаёт объекты владельцу, выдаёт права на текущие и будущие объекты | администратор БД |
| `03_test_data.sql` | Наполняет все таблицы в одной транзакции от имени `variant_01_writer`, затем показывает 10 срабатываний ограничений | `variant_01_writer` через `SET ROLE` |
| `04_access_checks.sql` | Проверяет разрешённые и запрещённые операции для reader, writer и admin | разные роли через `SET ROLE` |
| `99_cleanup.sql` | Удаляет схему и роли для повторного запуска. Отдельный скрипт, основной набор ничего не удаляет | администратор БД |

`01_schema.sql`, `02_roles.sql` и первая часть `03_test_data.sql` запускаются с `ON_ERROR_STOP`: при любой ошибке выполнение останавливается, а транзакция откатывается целиком. В разделе проверок ограничений и в `04_access_checks.sql` ошибки ожидаемые, поэтому там `ON_ERROR_STOP` выключен.

## Запуск на чистой базе

Из корня репозитория:

```bash
docker run -d --name variant01-pg \
  -e POSTGRES_PASSWORD=postgres_pass -e POSTGRES_DB=course_db \
  -v "$PWD/02_sql":/sql:ro postgres:16

until docker exec variant01-pg pg_isready -U postgres -d course_db -q; do sleep 1; done

for f in 01_schema 02_roles 03_test_data 04_access_checks; do
  docker exec variant01-pg sh -c "psql -U postgres -d course_db -e -f /sql/$f.sql 2>&1" > 02_sql/logs/$f.log
done
```

Повторный запуск с нуля:

```bash
docker exec variant01-pg psql -U postgres -d course_db -f /sql/99_cleanup.sql
```

после чего цикл выше выполняется заново. Остановить и удалить стенд: `docker rm -f variant01-pg`.

ER-диаграмма и словарь данных в `01_design` собираются из этой же базы: `python3 01_design/src/build_design.py`, затем рендер `erd.dot` через Graphviz (команда в корневом README).

## Результаты

Журналы выполнения лежат в `logs/`. Команды в них выведены вместе с результатом (`psql -e`).

| Журнал | Что подтверждает |
|--------|------------------|
| `logs/01_schema.log` | 11 `CREATE TABLE`, 11 `CREATE INDEX`, функция, триггер, представление, `COMMIT`, ни одной ошибки |
| `logs/02_roles.log` | 6 `CREATE ROLE`, все `GRANT` и `ALTER DEFAULT PRIVILEGES`, `COMMIT`, ни одной ошибки |
| `logs/03_test_data.log` | вставка данных во все 11 таблиц, выборки по всем связям, 10 ожидаемых ошибок ограничений |
| `logs/04_access_checks.log` | 11 ожидаемых отказов в доступе и успешные разрешённые операции |
| `logs/05_login_checks.log` | вход по паролю по сети, неверный пароль отклонён, вход под групповой ролью variant_01_owner отклонён |

Количество строк после загрузки: publishers 5, authors 10, genres 7, books 10, book_authors 14, book_genres 13, customers 6, orders 7, order_items 10, payments 8, reviews 5.

### Проверка ограничений

| № | Некорректные данные | Сработало ограничение |
|---|---------------------|-----------------------|
| 1 | цена книги −10.00 | `chk_books_list_price_nonnegative` |
| 2 | повтор ISBN | `uq_books_isbn` |
| 3 | ISBN в старом формате `5-389-01234` | `chk_books_isbn_format` |
| 4 | позиция заказа с количеством 0 | `chk_order_items_quantity_positive` |
| 5 | оценка 6 | `chk_reviews_rating_range` |
| 6 | второй отзыв того же покупателя на ту же книгу | `uq_reviews_book_customer` |
| 7 | email, отличающийся только регистром | `uq_customers_email_lower` |
| 8 | дата отгрузки раньше даты заказа | `chk_orders_shipped_after_ordered` |
| 9 | удаление автора, у которого есть книги | `fk_book_authors_author` (RESTRICT) |
| 10 | статус заказа `lost` | `chk_orders_status` |

В примере 4 в сообщении об ошибке видна строка `(1, 9, 0, 2490.00)`: цену 2490.00 подставил триггер `trg_order_items_fill_unit_price`, хотя в INSERT её не было.

### Проверка прав доступа

| Операция | reader | writer | admin (owner) |
|----------|--------|--------|---------------|
| SELECT из таблиц и представления | да | да | да |
| INSERT, UPDATE, DELETE | нет, `permission denied` | да | да |
| TRUNCATE | нет | нет, `permission denied` | да |
| CREATE TABLE в схеме | нет, `permission denied for schema` | нет, `permission denied for schema` | да |
| ALTER TABLE, DROP TABLE | нет | нет, `must be owner` | да |
| `setval` у sequence | нет | нет, `permission denied for sequence` | да |
| Права на новую таблицу, созданную owner | SELECT пришёл автоматически | DML пришёл автоматически | владелец |

Отдельно проверен случай из методички про владельца объектов. Таблица, которую `variant_01_admin` создаёт от своего имени без `SET ROLE variant_01_owner`, принадлежит admin, и `ALTER DEFAULT PRIVILEGES FOR ROLE variant_01_owner` на неё не действует: writer получает `permission denied`. Таблица, созданная после `SET ROLE variant_01_owner`, сразу доступна writer и reader. Чтобы admin не ошибался, в `02_roles.sql` задано `ALTER ROLE variant_01_admin SET role = 'variant_01_owner'`: при обычном входе по паролю `current_user` сразу равен `variant_01_owner`, это видно в `logs/05_login_checks.log`.

## Почему права минимальны

* **Только через группы.** Права выданы трём ролям `NOLOGIN`: `variant_01_owner`, `variant_01_rw`, `variant_01_ro`. Пользователи с `LOGIN` получают права только членством. Чтобы отозвать доступ у человека, достаточно убрать его из группы, права таблиц трогать не нужно.
* **Никаких прав у PUBLIC.** С базы снято `CONNECT` и `TEMPORARY` для PUBLIC, со схемы и всех её объектов сняты все права PUBLIC, для будущих функций владельца отозван `EXECUTE` у PUBLIC. Проверка в `04_access_checks.sql` возвращает 0 строк с правами PUBLIC.
* **Без суперпользователя.** Ни одна прикладная роль не имеет `SUPERUSER`, `CREATEDB`, `CREATEROLE`, `REPLICATION`, `BYPASSRLS`; это видно в первой выборке `04_access_checks.log`.
* **Писатель не меняет структуру.** У `rw` есть только `SELECT, INSERT, UPDATE, DELETE`. Нет `TRUNCATE`, потому что он обходит построчные проверки и удаляет всё сразу. Нет `CREATE` на схему.
* **Sequence без UPDATE.** В шаблоне методички `rw` получает `USAGE, SELECT, UPDATE` на последовательности. Здесь оставлены только `USAGE, SELECT`: identity-столбцам этого хватает для `nextval`, а `UPDATE` нужен только для `setval`, то есть для ручной перемотки счётчика. Writer не должен уметь сдвигать ключи, проверка `setval` в журнале завершается отказом.
* **Читатель только читает.** У `ro` есть `USAGE` на схему и `SELECT` на таблицы и последовательности, больше ничего.
* **Права на будущее.** `ALTER DEFAULT PRIVILEGES FOR ROLE variant_01_owner` выдаёт те же права на таблицы, последовательности и функции, которые владелец создаст позже. Проверено таблицей `promo_codes` в `04_access_checks.sql`.
