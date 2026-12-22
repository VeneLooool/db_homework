#!/usr/bin/env python3
import html
import os
import subprocess
import sys

CONTAINER = os.environ.get("PG_CONTAINER", "variant01-pg")
DB = os.environ.get("PG_DB", "course_db")
SCHEMA = "variant_01"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
SEP = "\x1f"

GROUPS = [
    ("Справочники", "#dbeafe", ["publishers", "authors", "genres"]),
    ("Каталог", "#dcfce7", ["books", "book_authors", "book_genres"]),
    ("Продажи", "#fef3c7", ["customers", "orders", "order_items", "payments", "reviews"]),
]

TABLES = {
    "publishers": "Справочник издательств. Одно издательство выпускает много книг.",
    "authors": "Справочник авторов. Автор может написать много книг, у книги может быть несколько авторов.",
    "genres": "Справочник жанров с иерархией: жанр может быть вложен в родительский жанр.",
    "books": "Каталог магазина. Одна строка соответствует одному изданию с конкретным ISBN, текущей ценой и остатком на складе.",
    "book_authors": "Ассоциативная таблица связи «многие ко многим» между книгами и авторами. Хранит порядок авторов на обложке.",
    "book_genres": "Ассоциативная таблица связи «многие ко многим» между книгами и жанрами.",
    "customers": "Покупатели магазина, зарегистрированные учётные записи.",
    "orders": "Заказ покупателя: кто заказал, когда, куда доставить и в каком статусе заказ сейчас.",
    "order_items": "Позиции заказа. Цена фиксируется в позиции в момент покупки и не зависит от последующих изменений каталога.",
    "payments": "Платежи по заказу. У заказа может быть несколько платежей: неудачные попытки, частичная оплата сертификатом, возврат.",
    "reviews": "Отзывы покупателей о книгах. Один покупатель оставляет не больше одного отзыва на книгу.",
}

COLS = {
    "publishers.publisher_id": ("Суррогатный идентификатор издательства", "1 .. 2^31-1, выдаёт identity"),
    "publishers.name": ("Название издательства", "Непустая строка до 200 символов, уникальна"),
    "publishers.country": ("Страна регистрации издательства", "До 80 символов, может отсутствовать"),
    "publishers.website": ("Адрес сайта издательства", "Начинается с http:// или https://, может отсутствовать"),
    "authors.author_id": ("Суррогатный идентификатор автора", "1 .. 2^31-1, выдаёт identity"),
    "authors.full_name": ("Имя и фамилия автора так, как они печатаются на обложке", "Непустая строка до 150 символов"),
    "authors.country": ("Страна автора, используется для различения однофамильцев", "До 80 символов, может отсутствовать"),
    "authors.birth_year": ("Год рождения автора", "1000 .. 2026, может отсутствовать"),
    "genres.genre_id": ("Суррогатный идентификатор жанра", "1 .. 2^31-1, выдаёт identity"),
    "genres.name": ("Название жанра", "Непустая строка до 80 символов, уникальна"),
    "genres.parent_genre_id": ("Родительский жанр, NULL для жанра верхнего уровня", "Существующий genre_id, не равен собственному"),
    "books.book_id": ("Суррогатный идентификатор книги", "1 .. 2^31-1, выдаёт identity"),
    "books.isbn": ("Международный номер издания ISBN-13 без дефисов", "13 цифр, начинается с 978 или 979, уникален"),
    "books.title": ("Название книги", "Непустая строка до 250 символов"),
    "books.publisher_id": ("Издательство, выпустившее книгу", "Существующий publisher_id"),
    "books.published_year": ("Год выпуска издания", "1450 .. 2100, может отсутствовать"),
    "books.page_count": ("Количество страниц", "Больше 0, может отсутствовать"),
    "books.list_price": ("Текущая цена в каталоге, руб.", "Не меньше 0, две цифры после запятой"),
    "books.stock_qty": ("Остаток на складе, шт.", "Не меньше 0, по умолчанию 0"),
    "books.is_active": ("Признак того, что книга продаётся", "true или false, по умолчанию true"),
    "book_authors.book_id": ("Книга", "Существующий book_id"),
    "book_authors.author_id": ("Автор книги", "Существующий author_id"),
    "book_authors.author_order": ("Порядковый номер автора на обложке", "Больше 0, уникален в пределах книги"),
    "book_genres.book_id": ("Книга", "Существующий book_id"),
    "book_genres.genre_id": ("Жанр, к которому относится книга", "Существующий genre_id"),
    "customers.customer_id": ("Суррогатный идентификатор покупателя", "1 .. 2^31-1, выдаёт identity"),
    "customers.email": ("Адрес электронной почты, используется как логин", "Формат имя@домен.зона, уникален без учёта регистра"),
    "customers.full_name": ("Имя и фамилия покупателя", "Непустая строка до 150 символов"),
    "customers.phone": ("Телефон в международном формате", "+ и от 10 до 15 цифр, может отсутствовать"),
    "customers.registered_at": ("Момент регистрации покупателя", "Дата и время с часовым поясом, по умолчанию now()"),
    "orders.order_id": ("Суррогатный номер заказа", "1 .. 2^31-1, выдаёт identity"),
    "orders.customer_id": ("Покупатель, оформивший заказ", "Существующий customer_id"),
    "orders.ordered_at": ("Момент оформления заказа", "Дата и время с часовым поясом, по умолчанию now()"),
    "orders.status": ("Текущий статус заказа", "new, paid, shipped, delivered, cancelled"),
    "orders.shipping_address": ("Адрес доставки на момент заказа", "Непустая строка до 500 символов"),
    "orders.shipped_at": ("Момент передачи заказа в доставку", "Не раньше ordered_at; обязателен для shipped и delivered"),
    "order_items.order_id": ("Заказ, к которому относится позиция", "Существующий order_id"),
    "order_items.book_id": ("Заказанная книга", "Существующий book_id"),
    "order_items.quantity": ("Количество экземпляров", "Больше 0"),
    "order_items.unit_price": ("Цена одного экземпляра на момент покупки, руб.", "Не меньше 0; если не указана, триггер берёт list_price"),
    "payments.payment_id": ("Суррогатный идентификатор платежа", "1 .. 2^31-1, выдаёт identity"),
    "payments.order_id": ("Оплачиваемый заказ", "Существующий order_id"),
    "payments.amount": ("Сумма платежа, руб.", "Больше 0, две цифры после запятой"),
    "payments.method": ("Способ оплаты", "card, sbp, cash, gift_card"),
    "payments.status": ("Состояние платежа", "pending, succeeded, failed, refunded"),
    "payments.paid_at": ("Момент проведения платежа", "Дата и время с часовым поясом, по умолчанию now()"),
    "reviews.review_id": ("Суррогатный идентификатор отзыва", "1 .. 2^31-1, выдаёт identity"),
    "reviews.book_id": ("Книга, о которой отзыв", "Существующий book_id"),
    "reviews.customer_id": ("Автор отзыва", "Существующий customer_id"),
    "reviews.rating": ("Оценка книги", "Целое от 1 до 5"),
    "reviews.review_text": ("Текст отзыва", "Произвольный текст, может отсутствовать"),
    "reviews.created_at": ("Момент публикации отзыва", "Дата и время с часовым поясом, по умолчанию now()"),
}

FK_ACTION = {"a": "NO ACTION", "r": "RESTRICT", "c": "CASCADE", "n": "SET NULL", "d": "SET DEFAULT"}

TYPE_SHORT = [
    ("character varying", "varchar"),
    ("timestamp with time zone", "timestamptz"),
    ("timestamp without time zone", "timestamp"),
]


def psql(sql):
    res = subprocess.run(
        ["docker", "exec", CONTAINER, "psql", "-U", "postgres", "-d", DB, "-At", "-F", SEP, "-c", sql],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    if res.returncode != 0:
        sys.exit(res.stderr)
    return [line.split(SEP) for line in res.stdout.splitlines() if line]


def short_type(t):
    for a, b in TYPE_SHORT:
        t = t.replace(a, b)
    return t


def load():
    cols = {}
    for t, num, name, typ, notnull, default, ident in psql(
        "SELECT c.relname, a.attnum, a.attname, format_type(a.atttypid, a.atttypmod), a.attnotnull, "
        "coalesce(pg_get_expr(d.adbin, d.adrelid), ''), a.attidentity "
        "FROM pg_attribute a JOIN pg_class c ON c.oid = a.attrelid "
        "JOIN pg_namespace n ON n.oid = c.relnamespace "
        "LEFT JOIN pg_attrdef d ON d.adrelid = a.attrelid AND d.adnum = a.attnum "
        "WHERE n.nspname = '%s' AND c.relkind = 'r' AND a.attnum > 0 AND NOT a.attisdropped "
        "ORDER BY c.relname, a.attnum" % SCHEMA
    ):
        if ident == "a":
            default = "GENERATED ALWAYS AS IDENTITY"
        cols.setdefault(t, []).append({
            "name": name, "type": short_type(typ), "notnull": notnull == "t",
            "default": default, "keys": [], "checks": [],
        })
    cons = psql(
        "SELECT c.relname, k.conname, k.contype, "
        "array_to_string(ARRAY(SELECT a.attname FROM unnest(k.conkey) WITH ORDINALITY u(n, o) "
        "JOIN pg_attribute a ON a.attrelid = k.conrelid AND a.attnum = u.n ORDER BY u.o), ','), "
        "coalesce(f.relname, ''), "
        "array_to_string(ARRAY(SELECT a.attname FROM unnest(k.confkey) WITH ORDINALITY u(n, o) "
        "JOIN pg_attribute a ON a.attrelid = k.confrelid AND a.attnum = u.n ORDER BY u.o), ','), "
        "k.confdeltype, k.confupdtype, pg_get_constraintdef(k.oid) "
        "FROM pg_constraint k JOIN pg_class c ON c.oid = k.conrelid "
        "JOIN pg_namespace n ON n.oid = c.relnamespace "
        "LEFT JOIN pg_class f ON f.oid = k.confrelid "
        "WHERE n.nspname = '%s' ORDER BY c.relname, k.contype, k.conname" % SCHEMA
    )
    idx = psql(
        "SELECT t.relname, i.relname, ix.indisunique, pg_get_indexdef(ix.indexrelid), "
        "EXISTS (SELECT 1 FROM pg_constraint k WHERE k.conindid = ix.indexrelid) "
        "FROM pg_index ix JOIN pg_class i ON i.oid = ix.indexrelid "
        "JOIN pg_class t ON t.oid = ix.indrelid JOIN pg_namespace n ON n.oid = t.relnamespace "
        "WHERE n.nspname = '%s' ORDER BY t.relname, i.relname" % SCHEMA
    )
    return cols, cons, idx


def example(table, col):
    rows = psql(
        "SELECT %s::text FROM %s.%s WHERE %s IS NOT NULL ORDER BY 1 LIMIT 1"
        % (col, SCHEMA, table, col)
    )
    return rows[0][0] if rows else ""


def annotate(cols, cons, idx):
    fks = []
    for t, name, typ, keys, ftab, fkeys, dele, upd, definition in cons:
        keys = keys.split(",") if keys else []
        bycol = {c["name"]: c for c in cols[t]}
        for k in keys:
            c = bycol[k]
            if typ == "p":
                c["keys"].append("PK")
                c["pk"] = True
            elif typ == "f":
                c["keys"].append("FK → %s.%s (ON DELETE %s, ON UPDATE %s), %s" % (
                    ftab, fkeys, FK_ACTION[dele], FK_ACTION[upd], name))
                c["fk"] = True
            elif typ == "u":
                c["keys"].append("UQ %s%s" % (name, "" if len(keys) == 1 else " (" + ", ".join(keys) + ")"))
            elif typ == "c":
                c["checks"].append("%s: %s" % (name, definition))
        if typ == "f":
            fks.append((t, keys, ftab, dele))
    for t, iname, unique, definition, from_con in idx:
        if unique == "t" and from_con == "f" and "lower(email" in definition:
            for c in cols[t]:
                if c["name"] == "email":
                    c["keys"].append("UQ %s: уникальный индекс по lower(email)" % iname)
    return fks


def build_dot(cols, fks):
    out = ['digraph erd {',
           'graph [rankdir=LR, splines=spline, nodesep=0.35, ranksep=1.4, fontname="DejaVu Sans", '
           'label="Вариант 1. Интернет-магазин книг, схема variant_01. Нотация Crow\'s Foot", labelloc=t, fontsize=20, pad=0.4];',
           'node [shape=plain, fontname="DejaVu Sans", fontsize=11];',
           'edge [dir=both, color="#444444", penwidth=1.2, arrowsize=0.9];']
    for gname, color, tables in GROUPS:
        for t in tables:
            rows = ['<tr><td colspan="3" bgcolor="%s"><b>%s</b></td></tr>' % (color, t)]
            for c in cols[t]:
                mark = []
                if c.get("pk"):
                    mark.append("PK")
                if c.get("fk"):
                    mark.append("FK")
                if not mark and any(k.startswith("UQ") for k in c["keys"]):
                    mark.append("UQ")
                name = html.escape(c["name"])
                if c["notnull"]:
                    name = "<b>%s</b>" % name
                rows.append('<tr><td align="left" port="%s_l"><font color="#555555">%s</font></td>'
                            '<td align="left">%s</td><td align="left" port="%s_r"><font color="#555555">%s%s</font></td></tr>' % (
                                c["name"], ",".join(mark) or " ", name, c["name"], html.escape(c["type"]),
                                "" if c["notnull"] else " NULL"))
            out.append('%s [label=<<table border="1" cellborder="0" cellspacing="0" cellpadding="4" color="#666666">%s</table>>];'
                       % (t, "".join(rows)))
    mandatory_children = {("book_authors", "books"), ("order_items", "orders")}
    for child, keys, parent, dele in fks:
        nullable = any(not c["notnull"] for c in cols[child] if c["name"] in keys)
        head = "teeodot" if nullable else "teetee"
        tail = "crowtee" if (child, parent) in mandatory_children else "crowodot"
        pk = [c["name"] for c in cols[parent] if c.get("pk")][0]
        out.append('%s:%s_r:e -> %s:%s_l:w [arrowtail=%s, arrowhead=%s];' % (child, keys[0], parent, pk, tail, head))
    out.append('legend [label=<<table border="1" cellborder="0" cellspacing="0" cellpadding="3" color="#999999">'
               '<tr><td align="left"><b>Обозначения</b></td></tr>'
               '<tr><td align="left">PK первичный ключ, FK внешний ключ, UQ уникальность</td></tr>'
               '<tr><td align="left">жирное имя: NOT NULL, пометка NULL: необязательный атрибут</td></tr>'
               '<tr><td align="left">||  ровно один,  o|  ноль или один</td></tr>'
               '<tr><td align="left">o&lt;  ноль или много,  |&lt;  один или много</td></tr>'
               '<tr><td align="left" bgcolor="#dbeafe">справочники</td></tr>'
               '<tr><td align="left" bgcolor="#dcfce7">каталог и связи многие ко многим</td></tr>'
               '<tr><td align="left" bgcolor="#fef3c7">продажи</td></tr>'
               '</table>>];')
    out.append('}')
    return "\n".join(out) + "\n"


def build_dictionary(cols, idx):
    parts = ['<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Словарь данных, вариант 1</title>',
             '<link rel="stylesheet" href="../tools/report.css">',
             '<style>@page{size:A4 landscape;margin:12mm}table{font-size:9pt}td,th{padding:2pt 4pt}'
             'td.k{font-size:8pt}td code{font-size:8pt;background:none;padding:0}p{text-align:left}h2{margin-top:12pt}.purpose{margin-bottom:5pt}</style></head><body>',
             '<h1>Словарь данных. Вариант 1, интернет-магазин книг</h1>',
             '<p>Схема <code>variant_01</code>, PostgreSQL 16. Типы, обязательность, ключи, ограничения и значения по умолчанию '
             'выгружены из системного каталога базы после выполнения <code>02_sql/01_schema.sql</code>, поэтому словарь совпадает '
             'с DDL. Примеры значений взяты из тестовых данных <code>02_sql/03_test_data.sql</code>.</p>']
    for _, _, tables in GROUPS:
        for t in tables:
            parts.append('<h2>%s</h2><p class="purpose">%s</p>' % (t, html.escape(TABLES[t])))
            parts.append('<table class="long"><tr><th style="width:13%">Таблица.атрибут</th><th style="width:16%">Описание</th>'
                         '<th style="width:9%">Тип</th><th style="width:6%">Обяз.</th><th style="width:27%">Ключ, ограничение, умолчание</th>'
                         '<th style="width:17%">Допустимые значения</th><th style="width:12%">Пример</th></tr>')
            for c in cols[t]:
                key = "%s.%s" % (t, c["name"])
                desc, rng = COLS[key]
                extra = list(c["keys"]) + c["checks"]
                if c["default"]:
                    extra.append("DEFAULT " + c["default"])
                ex = example(t, c["name"])
                if len(ex) > 40:
                    ex = ex[:40] + "..."
                parts.append('<tr><td><code>%s</code></td><td>%s</td><td><code>%s</code></td><td>%s</td>'
                             '<td class="k">%s</td><td>%s</td><td>%s</td></tr>' % (
                                 html.escape(key), html.escape(desc), html.escape(c["type"]),
                                 "NOT NULL" if c["notnull"] else "NULL",
                                 "<br>".join(html.escape(e) for e in extra) or "нет",
                                 html.escape(rng), html.escape(ex)))
            parts.append('</table>')
    parts.append('<h2>Индексы</h2><table><tr><th>Таблица</th><th>Индекс</th><th>Определение</th></tr>')
    for t, iname, unique, definition, from_con in idx:
        parts.append('<tr><td>%s</td><td><code>%s</code></td><td><code>%s</code></td></tr>' % (
            t, iname, html.escape(definition.replace("variant_01.", ""))))
    parts.append('</table></body></html>')
    return "\n".join(parts)


def main():
    cols, cons, idx = load()
    missing = [t + "." + c["name"] for t in cols for c in cols[t] if t + "." + c["name"] not in COLS]
    if missing:
        sys.exit("Нет описания: " + ", ".join(missing))
    fks = annotate(cols, cons, idx)
    with open(os.path.join(OUT, "erd.dot"), "w", encoding="utf-8") as f:
        f.write(build_dot(cols, fks))
    with open(os.path.join(OUT, "data_dictionary.html"), "w", encoding="utf-8") as f:
        f.write(build_dictionary(cols, idx))
    print("ok: %d tables, %d columns, %d foreign keys" % (len(cols), sum(len(v) for v in cols.values()), len(fks)))


if __name__ == "__main__":
    main()
