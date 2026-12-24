# Базы данных и SQL: комплексное домашнее задание

Выполнил: Громов Тимофей. Вариант 1 (у меня нет номера в группе =( ), интернет-магазин книг: ((1 − 1) mod 36) + 1 = 1.

## Окружение

| Компонент | Версия |
|-----------|--------|
| ОС | macOS 26.2 |
| Архитектура процессора | arm64 (Apple Silicon), контейнеры aarch64 |
| Docker Engine | 29.2.1, через colima (2 CPU, 2 GiB RAM) |
| Docker Compose | 5.1.1, отдельный бинарник `docker-compose` |
| PostgreSQL | образ `postgres:16` (16.16) |
| ClickHouse | образ `clickhouse/clickhouse-server:24.8` |
| Graphviz | 9.0.0 в контейнере `alpine:3.20`, для ER-диаграммы |
| Google Chrome | headless, для PDF и скриншотов терминала |

## Структура

| Каталог | Задание | Главные файлы |
|---------|---------|---------------|
| `01_design/` | 1. Проектирование схемы | `erd.png`, `data_dictionary.pdf`, `design_notes.md` |
| `02_sql/` | 2. Схема, таблицы, роли | `01_schema.sql`, `02_roles.sql`, `03_test_data.sql`, `04_access_checks.sql`, `logs/`, `README.md` |
| `03_sql_ex/` | 3. 30 задач sql-ex | `sql_ex_report.pdf`, `queries/` |
| `04_replication/` | Лабораторная 4. Логическая репликация | `compose.yaml`, `publisher-init/`, `subscriber-init/`, `report.pdf`, `screenshots/` |
| `05_clickhouse/` | Лабораторная 5. Витрина в ClickHouse | `compose.yaml`, `postgres-init/`, `clickhouse/`, `report.pdf`, `screenshots/` |
| `tools/` | Общие инструменты | `term_shot.py` (скриншот команды с выводом), `html2pdf.sh`, `report.css` |

Все пути в отчётах относительные. Исходники отчётов лежат рядом с PDF в виде `report.html`, для лабораторных есть также `report.docx` (`tools/html2docx.sh`, pandoc в Docker).

Архив для сдачи со структурой из раздела 1.3 методички собирается из текущего коммита: `tools/make_archive.sh` кладёт `db_homework.zip` в `~/Downloads`.

## Порядок запуска

Все команды выполняются из корня репозитория, если не указано иное.

### Задания 1 и 2

```bash
docker run -d --name variant01-pg \
  -e POSTGRES_PASSWORD=postgres_pass -e POSTGRES_DB=course_db \
  -v "$PWD/02_sql":/sql:ro postgres:16
until docker exec variant01-pg pg_isready -U postgres -d course_db -q; do sleep 1; done

for f in 01_schema 02_roles 03_test_data 04_access_checks; do
  docker exec variant01-pg sh -c "psql -U postgres -d course_db -e -f /sql/$f.sql 2>&1" > 02_sql/logs/$f.log
done
```

Пересборка ER-диаграммы и словаря данных из этой же базы:

```bash
python3 01_design/src/build_design.py
docker run --rm -v "$PWD/01_design":/w -w /w alpine:3.20 sh -c \
  "apk add --no-cache graphviz font-dejavu >/dev/null && dot -Tpng -Gdpi=130 erd.dot -o erd.png && dot -Tsvg erd.dot -o erd.svg"
(cd 01_design && ../tools/html2pdf.sh data_dictionary.html data_dictionary.pdf)
```

Очистка: `docker exec variant01-pg psql -U postgres -d course_db -f /sql/99_cleanup.sql` удаляет схему и роли, `docker rm -f variant01-pg` удаляет стенд целиком. Подробности в `02_sql/README.md`.

### Задание 3

Учётную запись на sql-ex.ru активировать не удалось: код подтверждения на почту не пришёл, поэтому засчитанных задач нет. Подготовлены и проверены на локальной копии учебных схем решения задач SELECT № 1 .. 30 (`03_sql_ex/queries/`, метаданные в `tasks.tsv`, разбор в `analysis.tsv`). Рейтинговая задача № 1 проверена на сайте в гостевом режиме с ответом «Правильно.» (`queries_rating/`, `screenshots/rating_01_guest.png`). Отчёт пересобирается так:

```bash
(cd 03_sql_ex && python3 src/build_report.py && ../tools/html2pdf.sh sql_ex_report.html sql_ex_report.pdf)
```

После активации учётной записи в `account.tsv` указывается логин и убирается строка `mode`, статусы принятия записываются в `status.tsv`, скриншоты кладутся в `screenshots/`, и отчёт собирается заново.

### Лабораторная 4

```bash
cd 04_replication
docker-compose up -d
docker-compose ps
```

Дождаться `healthy` у обоих сервисов. Подписку init-скрипты не создают, её нужно создать вручную командой `CREATE SUBSCRIPTION products_sub` из раздела 4.3 `report.pdf`. Остановка с сохранением томов: `docker-compose down`, полная очистка: `docker-compose down -v`, после неё подписку нужно создать заново.

### Лабораторная 5

```bash
cd 05_clickhouse
docker-compose up -d
docker-compose exec -T clickhouse clickhouse-client --multiquery < clickhouse/01_engine_and_mart.sql
docker-compose exec -T clickhouse clickhouse-client --multiquery < clickhouse/02_refresh.sql
```

`02_refresh.sql` повторяется после каждого изменения данных в PostgreSQL. Остановка: `docker-compose down`, полная очистка: `docker-compose down -v`, после неё шаги выше выполняются заново.

## Известные ограничения и отступления

* **Порты.** На машине, где выполнялась работа, порты 5433 и 9000 заняты другими контейнерами. По правилу методички изменена только левая часть `ports`: издатель лабораторной 4 доступен с хоста на `15433` вместо `5433`, native-порт ClickHouse на `19000` вместо `9000`. Внутри сети Compose адреса прежние: `publisher:5432`, `postgres:5432`.
* **Compose.** Docker Compose установлен как отдельная программа, поэтому везде используется `docker-compose` вместо `docker compose`. Синтаксис файлов не меняется, на машине с плагином команды работают и в форме `docker compose`.
* **Флаг `-T`.** Команды `docker-compose exec`, которым на вход подаётся heredoc или файл, запускаются с `-T`, иначе Compose пытается выделить TTY.
* **Скриншоты.** Скриншоты лабораторных сделаны скриптом `tools/term_shot.py`: он выполняет команду, сохраняет полный вывод в `.txt` рядом с картинкой и рисует окно терминала с командой и результатом. Для заданий 1 и 2 вместо скриншотов приложены текстовые журналы psql в `02_sql/logs/`, методичка это допускает.
* **sql-ex.** Зачитываются только задачи, принятые под учётной записью студента. Активировать учётную запись не удалось, код подтверждения на почту не пришёл, поэтому задание 3 сдаётся с подготовленными, но не засчитанными решениями.
* **Пароли.** Все пароли в скриптах учебные и взяты из методички, для реальной эксплуатации они не подходят.
* **Локальные подключения.** Официальный образ PostgreSQL доверяет подключениям через сокет и 127.0.0.1 внутри контейнера без пароля. Поэтому проверка входа по паролю в `02_sql/logs/05_login_checks.log` выполнена по сетевому адресу контейнера.
