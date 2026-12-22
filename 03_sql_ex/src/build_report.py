#!/usr/bin/env python3
import glob
import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

PC = "Компьютерная фирма"
SHIPS = "Корабли"
RECYCLE = "Фирма вторсырья"

TASKS = {
    1: (PC, "SELECT, WHERE, сравнение"),
    2: (PC, "SELECT DISTINCT, WHERE"),
    3: (PC, "SELECT, WHERE"),
    4: (PC, "SELECT *, WHERE"),
    5: (PC, "WHERE, IN, AND"),
    6: (PC, "INNER JOIN, DISTINCT"),
    7: (PC, "INNER JOIN, UNION"),
    8: (PC, "EXCEPT"),
    9: (PC, "INNER JOIN, DISTINCT, псевдоним столбца"),
    10: (PC, "скалярный подзапрос, MAX"),
    11: (PC, "AVG"),
    12: (PC, "AVG, WHERE"),
    13: (PC, "INNER JOIN, AVG"),
    14: (SHIPS, "INNER JOIN"),
    15: (PC, "GROUP BY, HAVING, COUNT"),
    16: (PC, "самосоединение, DISTINCT, неравенство в условии соединения"),
    17: (PC, "INNER JOIN, скалярный подзапрос, MIN"),
    18: (PC, "INNER JOIN, скалярный подзапрос с условием, MIN"),
    19: (PC, "INNER JOIN, GROUP BY, AVG"),
    20: (PC, "GROUP BY, HAVING, COUNT"),
    21: (PC, "INNER JOIN, GROUP BY, MAX"),
    22: (PC, "WHERE, GROUP BY, AVG"),
    23: (PC, "INNER JOIN, INTERSECT"),
    24: (PC, "CTE, UNION, скалярный подзапрос, MAX"),
    25: (PC, "подзапрос в IN, вложенные скалярные подзапросы"),
    26: (PC, "подзапрос в FROM, UNION ALL, AVG"),
    27: (PC, "INNER JOIN, подзапрос в IN, GROUP BY, AVG"),
    28: (PC, "подзапрос в FROM, GROUP BY, HAVING, COUNT"),
    29: (RECYCLE, "FULL JOIN, COALESCE, обработка NULL"),
    30: (RECYCLE, "подзапрос в FROM, UNION ALL, CASE, SUM, GROUP BY"),
}

TOPICS = [
    ("Базовая выборка", "SELECT, DISTINCT, WHERE, IN, сравнение, NULL", [1, 2, 3, 4, 5, 9, 11, 12, 22]),
    ("Соединения", "INNER JOIN, FULL JOIN, самосоединение", [6, 7, 9, 13, 14, 16, 17, 18, 19, 21, 27, 29]),
    ("Агрегирование", "GROUP BY, HAVING, AVG, MAX, MIN, COUNT, SUM, условный агрегат", [11, 12, 13, 15, 19, 20, 21, 22, 26, 27, 28, 30]),
    ("Подзапросы", "скалярные, в IN, вложенные, в FROM, CTE", [10, 17, 18, 24, 25, 26, 27, 28, 30]),
    ("Объединения и сложная логика", "UNION, UNION ALL, EXCEPT, INTERSECT, CASE", [7, 8, 23, 24, 26, 30]),
]

HARD = {
    16: (
        "Нужны пары разных моделей ПК с одинаковыми speed и ram, каждая пара один раз. "
        "Таблица PC соединяется сама с собой по равенству speed и ram. Условие a.model > b.model "
        "одновременно убирает пары модели с самой собой и зеркальные пары (j, i), а в первом столбце "
        "оказывается модель с большим номером, как требует условие. DISTINCT нужен потому, что у одной "
        "модели в PC может быть несколько строк с разными code.",
        "Если написать a.model <> b.model, каждая пара выводится дважды, в прямом и обратном порядке, "
        "и проверка не проходит. Если забыть DISTINCT, одна пара повторяется по числу совпавших строк code.",
    ),
    24: (
        "Цены лежат в трёх таблицах с одинаковыми столбцами model и price. В CTE они объединяются "
        "через UNION в один набор, затем скалярный подзапрос находит максимум по этому же набору, "
        "и выбираются модели с этой ценой. CTE позволяет не повторять объединение трёх таблиц дважды.",
        "Максимум, посчитанный отдельно для каждой таблицы, не годится: нужен максимум по всем продуктам "
        "сразу. Поиск MAX внутри каждой из трёх частей UNION даёт лишние модели.",
    ),
    25: (
        "Условие состоит из двух шагов. Сначала среди всех ПК находится минимальный объём памяти, "
        "затем среди ПК именно с таким объёмом памяти находится максимальная скорость. Производители "
        "ПК, у которых совпали оба значения, проверяются на то, выпускают ли они принтеры. Для этого "
        "используются вложенные скалярные подзапросы и подзапрос в IN.",
        "Легко взять максимальную скорость по всем ПК, а не только по ПК с минимальной памятью. "
        "Тогда подходящих строк часто не оказывается вовсе, и результат получается пустым.",
    ),
    29: (
        "В Income_o и Outcome_o на пункт и дату приходится не больше одной записи, поэтому таблицы "
        "можно соединять напрямую по паре (point, date). FULL JOIN сохраняет дни, когда были только "
        "приход или только расход. COALESCE берёт point и date из той таблицы, где строка есть, а "
        "отсутствующая сумма остаётся NULL, как требует условие.",
        "При LEFT JOIN пропадают дни, когда был только расход. Если выводить i.point и i.date без "
        "COALESCE, в таких строках пункт и дата становятся NULL.",
    ),
    30: (
        "В Income и Outcome операций за день может быть несколько, поэтому прямое соединение "
        "перемножило бы строки и завысило суммы. Обе таблицы складываются через UNION ALL в общий "
        "список операций с признаком kind, затем группировка по (point, date) и условный агрегат "
        "SUM(CASE ...) раскладывают суммы по столбцам расхода и прихода. Если операций одного вида в "
        "этот день не было, SUM по одним NULL даёт NULL.",
        "Соединение Income и Outcome по пункту и дате до агрегации даёт декартово произведение строк "
        "одного дня: два прихода и два расхода превращаются в четыре строки, и обе суммы удваиваются.",
    ),
}

EXTRA = [
    ("Диапазон, шаблон и сортировка: BETWEEN, LIKE, ORDER BY",
     "SELECT model, speed, cd, price\nFROM PC\nWHERE price BETWEEN 400 AND 900\n  AND cd LIKE '%4%'\nORDER BY price DESC, model;"),
    ("Проверка на NULL и LEFT JOIN: модели из Product, для которых нет строки в PC",
     "SELECT p.maker, p.model\nFROM Product AS p\nLEFT JOIN PC AS pc ON pc.model = p.model\nWHERE p.type = 'PC'\n  AND pc.model IS NULL\nORDER BY p.maker, p.model;"),
    ("Оконная функция: место ПК по цене внутри производителя",
     "SELECT p.maker,\n       pc.model,\n       pc.price,\n       RANK() OVER (PARTITION BY p.maker ORDER BY pc.price DESC) AS price_rank\nFROM PC AS pc\nJOIN Product AS p ON p.model = pc.model\nORDER BY p.maker, price_rank;"),
    ("Соединение трёх таблиц: корабли, классы и сражения",
     "SELECT s.name, c.country, o.battle, o.result\nFROM Ships AS s\nJOIN Classes AS c ON c.class = s.class\nJOIN Outcomes AS o ON o.ship = s.name\nORDER BY s.name, o.battle;"),
]


def load_status():
    path = os.path.join(ROOT, "status.tsv")
    status = {}
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            parts = line.rstrip("\n").split("\t")
            if len(parts) >= 2 and parts[0].isdigit():
                status[int(parts[0])] = (parts[1], parts[2] if len(parts) > 2 else "")
    return status


def load_meta():
    path = os.path.join(ROOT, "account.tsv")
    meta = {"login": "________", "dbms": "MS SQL Server"}
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            if "\t" in line:
                k, v = line.rstrip("\n").split("\t", 1)
                meta[k] = v
    return meta


def caption(name, login):
    if name.startswith("task_") and name.endswith("_accepted"):
        return "Задача %s: решение принято проверяющей системой sql-ex" % name[5:7]
    if name.startswith("00_profile_rating"):
        return "Личная статистика учётной записи %s со списком решённых задач" % login
    if name.startswith("00_solutions_dates"):
        return "Список решений учётной записи %s с датами принятия" % login
    return name.replace("_", " ")


def query(n):
    with open(os.path.join(ROOT, "queries", "task_%02d.sql" % n), encoding="utf-8") as f:
        return f.read().strip()


def main():
    status = load_status()
    meta = load_meta()
    accepted = sum(1 for n in TASKS if status.get(n, ("",))[0] == "Accepted")
    shots = sorted(glob.glob(os.path.join(ROOT, "screenshots", "*.png")))

    h = ['<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Отчёт sql-ex</title>',
         '<link rel="stylesheet" href="../tools/report.css"></head><body>',
         '<div class="title-page"><div class="top"><p style="text-align:center">Курс «Базы данных и SQL»</p>'
         '<p style="text-align:center">Комплексное домашнее задание</p></div>',
         '<div class="mid"><h1>Практическое задание 3</h1><p>Решение 30 задач на sql-ex.ru</p></div>',
         '<div class="who"><p>Выполнил: Громов Тимофей</p><p>Группа: М8О-104СВ-26</p><p>Вариант: 1</p>'
         '<p>Учётная запись sql-ex: %s</p></div>' % html.escape(meta["login"]),
         '<div class="bottom"><p style="text-align:center">22.12.2026</p></div></div>']

    h.append('<h2>1. Условия выполнения</h2>')
    h.append('<p>Решались рейтинговые задачи этапа SELECT с № 1 по № 30 под учётной записью <b>%s</b>. '
             'Запросы отправлялись в режиме %s. Задачи используют три учебные базы sql-ex: «Компьютерная фирма» '
             '(Product, PC, Laptop, Printer), «Корабли» (Classes, Ships, Battles, Outcomes) и «Фирма вторсырья» '
             '(Income_o, Outcome_o, Income, Outcome).</p>' % (html.escape(meta["login"]), html.escape(meta["dbms"])))
    h.append('<p>Перед отправкой каждый запрос проверялся на локальной копии учебных схем в PostgreSQL 16 с небольшим '
             'набором данных, чтобы отловить синтаксические ошибки и проверить результат вручную. Тексты запросов лежат '
             'в каталоге <code>03_sql_ex/queries</code>.</p>')

    h.append('<h2>2. Журнал задач</h2>')
    h.append('<table class="long"><tr><th>Номер задачи</th><th>Учебная база</th><th>Основные конструкции</th>'
             '<th>Статус</th><th>Дата</th></tr>')
    for n, (db, cons) in TASKS.items():
        st, dt = status.get(n, ("не отправлено", ""))
        h.append('<tr><td>%02d</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
            n, db, html.escape(cons), html.escape(st), html.escape(dt)))
    h.append('</table>')

    h.append('<h2>3. Охват тем</h2>')
    h.append('<table><tr><th>Тема</th><th>Конструкции</th><th>Задачи</th><th>Количество</th><th>Минимум</th></tr>')
    for name, cons, tasks in TOPICS:
        h.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%d</td><td>6</td></tr>' % (
            name, cons, ", ".join("%02d" % t for t in tasks), len(tasks)))
    h.append('</table>')
    h.append('<p>BETWEEN, LIKE, сортировка ORDER BY, LEFT JOIN с IS NULL, соединение трёх таблиц и оконная функция '
             'в задачах 1 .. 30 не требуются. Они показаны в разделе 6 отдельными запросами, которые не входят в 30 зачётных.</p>')

    h.append('<h2 class="pb">4. Тексты запросов</h2>')
    for n in TASKS:
        h.append('<h3>Задача %02d</h3><pre>%s</pre>' % (n, html.escape(query(n))))

    h.append('<h2 class="pb">5. Разбор пяти наиболее сложных задач</h2>')
    for n, (algo, mistake) in HARD.items():
        h.append('<h3>Задача %02d</h3><p><b>Алгоритм.</b> %s</p><p><b>Ошибка, которую пришлось обойти.</b> %s</p>' % (
            n, html.escape(algo), html.escape(mistake)))

    h.append('<h2>6. Дополнительные запросы</h2>')
    h.append('<p>Запросы показывают конструкции из минимального охвата тем, которые не встретились в задачах 1 .. 30. '
             'Они выполняются на тех же учебных базах и в зачётные 30 задач не входят.</p>')
    for title, sql in EXTRA:
        h.append('<h3>%s</h3><pre>%s</pre>' % (html.escape(title), html.escape(sql)))

    h.append('<h2 class="pb">7. Подтверждение</h2>')
    if shots:
        for i, p in enumerate(shots, 1):
            name = os.path.splitext(os.path.basename(p))[0]
            h.append('<figure><img src="screenshots/%s"><figcaption>Рисунок %d. %s</figcaption></figure>' % (
                os.path.basename(p), i, html.escape(caption(name, meta["login"]))))
    else:
        h.append('<p class="note">Скриншоты будут добавлены после отправки решений: общий рейтинг или список решённых '
                 'задач с видимой учётной записью и страницы принятия не менее пяти задач, включая задачи 28, 29 и 30.</p>')

    h.append('<h2>8. Итоговая сводка</h2>')
    h.append('<p>Принято проверяющей системой: <b>%d из 30</b>.</p>' % accepted)
    h.append('</body></html>')

    with open(os.path.join(ROOT, "sql_ex_report.html"), "w", encoding="utf-8") as f:
        f.write("\n".join(h))
    print("accepted=%d screenshots=%d" % (accepted, len(shots)))


if __name__ == "__main__":
    main()
