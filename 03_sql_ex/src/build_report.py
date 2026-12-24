#!/usr/bin/env python3
import glob
import html
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TOTAL = 30

FEATURES = [
    ("DISTINCT", r"\bDISTINCT\b"),
    ("WHERE", r"\bWHERE\b"),
    ("BETWEEN", r"\bBETWEEN\b"),
    ("IN", r"\bIN\s*\("),
    ("LIKE", r"\bLIKE\b"),
    ("NULL", r"\bNULL\b|\bCOALESCE\b|\bISNULL\b"),
    ("ORDER BY", r"\bORDER\s+BY\b"),
    ("INNER JOIN", r"(?<!LEFT )(?<!RIGHT )(?<!FULL )(?<!CROSS )(?<!OUTER )\bJOIN\b"),
    ("LEFT JOIN", r"\bLEFT\s+(OUTER\s+)?JOIN\b"),
    ("FULL JOIN", r"\bFULL\s+(OUTER\s+)?JOIN\b"),
    ("CROSS JOIN", r"\bCROSS\s+JOIN\b"),
    ("GROUP BY", r"\bGROUP\s+BY\b"),
    ("HAVING", r"\bHAVING\b"),
    ("агрегаты", r"\b(COUNT|SUM|AVG|MIN|MAX)\s*\("),
    ("условный агрегат", r"\b(COUNT|SUM|AVG|MIN|MAX)\s*\(\s*CASE\b"),
    ("CASE", r"\bCASE\b"),
    ("EXISTS", r"\bEXISTS\b"),
    ("UNION", r"\bUNION\b(?!\s+ALL)"),
    ("UNION ALL", r"\bUNION\s+ALL\b"),
    ("EXCEPT", r"\bEXCEPT\b"),
    ("INTERSECT", r"\bINTERSECT\b"),
    ("CTE", r"^\s*WITH\b"),
    ("оконная функция", r"\bOVER\s*\("),
]

TOPICS = [
    ("Базовая выборка", "SELECT, DISTINCT, WHERE, BETWEEN, IN, LIKE, NULL, сортировка",
     {"DISTINCT", "WHERE", "BETWEEN", "IN", "LIKE", "NULL", "ORDER BY"}),
    ("Соединения", "INNER JOIN, LEFT JOIN, самосоединение, соединение более двух таблиц",
     {"INNER JOIN", "LEFT JOIN", "FULL JOIN", "CROSS JOIN", "самосоединение", "3+ таблиц"}),
    ("Агрегирование", "GROUP BY, HAVING, условные агрегаты",
     {"GROUP BY", "HAVING", "условный агрегат"}),
    ("Подзапросы", "скалярные, коррелированные, EXISTS, IN, подзапросы в FROM",
     {"подзапрос", "EXISTS", "CTE"}),
    ("Объединения и сложная логика", "UNION/UNION ALL, EXCEPT или эквивалент, CASE, вложенные запросы",
     {"UNION", "UNION ALL", "EXCEPT", "INTERSECT", "CASE"}),
]

EXTRA = {
    "BETWEEN": ("Диапазон значений: BETWEEN",
                "SELECT model, speed, price\nFROM PC\nWHERE price BETWEEN 400 AND 900;"),
    "LIKE": ("Поиск по шаблону: LIKE",
             "SELECT name, launched\nFROM Ships\nWHERE name LIKE 'R%';"),
    "ORDER BY": ("Сортировка: ORDER BY по нескольким столбцам",
                 "SELECT maker, model, type\nFROM Product\nORDER BY maker, type DESC, model;"),
    "LEFT JOIN": ("LEFT JOIN и проверка на NULL: модели ПК без строки в таблице PC",
                  "SELECT p.maker, p.model\nFROM Product AS p\nLEFT JOIN PC AS pc ON pc.model = p.model\n"
                  "WHERE p.type = 'PC'\n  AND pc.model IS NULL;"),
    "EXISTS": ("Коррелированный подзапрос с EXISTS: производители принтеров, которые выпускают и ПК",
               "SELECT DISTINCT p.maker\nFROM Product AS p\nWHERE p.type = 'Printer'\n  AND EXISTS (SELECT 1\n"
               "              FROM Product AS q\n              WHERE q.maker = p.maker\n                AND q.type = 'PC');"),
    "EXCEPT": ("Разность множеств: EXCEPT",
               "SELECT maker FROM Product WHERE type = 'PC'\nEXCEPT\nSELECT maker FROM Product WHERE type = 'Laptop';"),
    "3+ таблиц": ("Соединение трёх таблиц: корабли, классы и итоги сражений",
                  "SELECT s.name, c.country, o.battle, o.result\nFROM Ships AS s\nJOIN Classes AS c ON c.class = s.class\n"
                  "JOIN Outcomes AS o ON o.ship = s.name;"),
    "оконная функция": ("Оконная функция: место ПК по цене внутри производителя",
                        "SELECT p.maker,\n       pc.model,\n       pc.price,\n"
                        "       RANK() OVER (PARTITION BY p.maker ORDER BY pc.price DESC) AS price_rank\n"
                        "FROM PC AS pc\nJOIN Product AS p ON p.model = pc.model;"),
}


def read_tsv(name, ncols):
    path = os.path.join(ROOT, name)
    rows = {}
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            parts = line.rstrip("\n").split("\t")
            if parts and parts[0].isdigit():
                parts += [""] * (ncols + 1 - len(parts))
                rows[int(parts[0])] = parts[1:ncols + 1]
    return rows


def load_meta():
    meta = {"login": "________", "dbms": "MS SQL Server"}
    path = os.path.join(ROOT, "account.tsv")
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            if "\t" in line:
                k, v = line.rstrip("\n").split("\t", 1)
                meta[k] = v
    return meta


def query(n, folder="queries"):
    path = os.path.join(ROOT, folder, "task_%02d.sql" % n)
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return f.read().strip()


def features(sql):
    text = re.sub(r"'[^']*'", "''", sql).upper()
    found = [name for name, rx in FEATURES if re.search(rx, text, re.M)]
    for segment in re.split(r"\bSELECT\b", text):
        tables = re.findall(r"\b(?:FROM|JOIN)\s+([A-Z_][A-Z0-9_]*)", segment)
        if len(tables) != len(set(tables)) and "самосоединение" not in found:
            found.append("самосоединение")
        if len(set(tables)) >= 3 and "3+ таблиц" not in found:
            found.append("3+ таблиц")
    if len(re.findall(r"\bSELECT\b", text)) > 1 + len(re.findall(r"\bUNION\b|\bEXCEPT\b|\bINTERSECT\b", text)):
        found.append("подзапрос")
    return found


def caption(name, login):
    if name.startswith("task_") and name.endswith("_accepted"):
        return "Задача %s: решение принято проверяющей системой sql-ex" % name[5:7]
    if name.startswith("00_profile_rating"):
        return "Личная статистика учётной записи %s со списком решённых задач" % login
    if name.startswith("rating_") and name.endswith("_guest"):
        return ("Рейтинговая задача %s, проверка в гостевом режиме: ответ «Правильно.». "
                "В правом верхнем углу видно «гость», такое решение сайт не засчитывает" % name[7:9])
    if name.startswith("00_solutions_dates"):
        return "Список решений учётной записи %s с датами принятия" % login
    return name.replace("_", " ")


def main():
    status = read_tsv("status.tsv", 2)
    tasks = read_tsv("tasks.tsv", 3)
    analysis = read_tsv("analysis.tsv", 2)
    meta = load_meta()
    guest = meta.get("mode") == "not_registered"
    rating = read_tsv("tasks_rating.tsv", 3)
    rating_status = read_tsv("status_rating.tsv", 2)
    accepted = sum(1 for n in range(1, TOTAL + 1) if status.get(n, [""])[0] == "Accepted")
    shots = sorted(glob.glob(os.path.join(ROOT, "screenshots", "*.png")))
    feats = {n: features(query(n)) for n in range(1, TOTAL + 1) if query(n)}

    h = ['<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Отчёт sql-ex</title>',
         '<link rel="stylesheet" href="../tools/report.css"><style>p{text-align:left}</style></head><body>',
         '<div class="title-page"><div class="top"><p style="text-align:center">Курс «Базы данных и SQL»</p>'
         '<p style="text-align:center">Комплексное домашнее задание</p></div>',
         '<div class="mid"><h1>Практическое задание 3</h1><p>Решение 30 задач на sql-ex.ru</p></div>',
         '<div class="who"><p>Выполнил: Громов Тимофей</p><p>Группа: М8О-104СВ-26</p><p>Вариант: 1</p>'
         '<p>Учётная запись sql-ex: %s</p></div>' % html.escape(meta["login"]),
         '<div class="bottom"><p style="text-align:center">%s</p></div></div>' % html.escape(meta.get("date", "23.12.2026"))]

    h.append('<h2>1. Условия выполнения</h2>')
    if guest:
        h.append('<div class="note"><p><b>Задание выполнено не полностью.</b> При регистрации на sql-ex.ru код '
                 'подтверждения на указанную почту не пришёл, и учётную запись активировать не удалось. В гостевом '
                 'режиме сайт проверяет запросы, но не сохраняет и не засчитывает решения, а по методичке '
                 'засчитываются только задачи, принятые под учётной записью студента. Поэтому принятых задач в '
                 'этом отчёте нет.</p></div>')
        h.append('<p>Что сделано: подготовлены решения задач SELECT № 1 .. 30 на учебных базах «Компьютерная фирма», '
                 '«Корабли» и «Фирма вторсырья». Каждый запрос выполнен на локальной копии этих схем в PostgreSQL 16 '
                 'с небольшим набором тестовых данных, результат проверен. На сайте эти запросы не отправлялись. '
                 'Кроме того, рейтинговая задача № 1 проверена на сайте в гостевом режиме и получила ответ '
                 '«Правильно.» (раздел 7). Тексты запросов лежат в каталоге <code>03_sql_ex/queries</code>, '
                 'рейтинговые задачи в <code>03_sql_ex/queries_rating</code>.</p>')
        h.append('<p>После активации учётной записи решения будут отправлены на проверку, а журнал дополнен '
                 'статусами, датами и скриншотами принятия.</p>')
    else:
        h.append('<p>Решались рейтинговые задачи этапа SELECT с № 1 по № 30 под учётной записью <b>%s</b>, '
             'последовательно, в том порядке, в котором их открывает сайт. СУБД проверяющей системы: %s. '
             'Тексты принятых запросов лежат в каталоге <code>03_sql_ex/queries</code>, по одному файлу на задачу.</p>'
             % (html.escape(meta["login"]), html.escape(meta["dbms"])))

    h.append('<h2>2. Журнал задач</h2>')
    h.append('<table class="long"><tr><th>Номер задачи</th><th>Учебная база</th><th>Основные конструкции</th>'
             '<th>Статус</th><th>Дата</th></tr>')
    for n in range(1, TOTAL + 1):
        db, cons, _ = tasks.get(n, ["", "", ""])
        cons = cons or ", ".join(feats.get(n, []))
        st, dt = status.get(n, ["не отправлено" if guest else "не решена", ""])
        h.append('<tr><td>%02d</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
            n, html.escape(db), html.escape(cons), html.escape(st), html.escape(dt)))
    h.append('</table>')

    h.append('<h2>3. Охват тем</h2>')
    h.append('<table><tr><th>Тема</th><th>Что требуется</th><th>Задачи</th><th>Количество</th><th>Минимум</th></tr>')
    covered = set()
    for f in feats.values():
        covered |= set(f)
    for name, need, keys in TOPICS:
        nums = [n for n, f in sorted(feats.items()) if keys & set(f)]
        h.append('<tr><td>%s</td><td>%s</td><td>%s</td><td>%d</td><td>6</td></tr>' % (
            name, need, ", ".join("%02d" % n for n in nums) or "нет", len(nums)))
    h.append('</table>')
    missing = [k for k in EXTRA if k not in covered]

    h.append('<h2 class="pb">4. Тексты %s</h2>' % ("подготовленных запросов" if guest else "принятых запросов"))
    for n in range(1, TOTAL + 1):
        q = query(n)
        if q is None:
            continue
        stmt = tasks.get(n, ["", "", ""])[2]
        h.append('<h3>Задача %02d</h3>' % n)
        if stmt:
            h.append('<p><i>%s</i></p>' % html.escape(stmt))
        h.append('<pre>%s</pre>' % html.escape(q))

    if analysis:
        h.append('<h2 class="pb">5. Разбор наиболее сложных задач</h2>')
        for n, (algo, mistake) in sorted(analysis.items()):
            h.append('<h3>Задача %02d</h3><p><b>Алгоритм.</b> %s</p><p><b>%s</b> %s</p>' % (
                n, html.escape(algo), "Типичная ошибка." if guest else "Ошибка, найденная при решении.",
                html.escape(mistake)))

    if missing:
        h.append('<h2>6. Дополнительные запросы</h2>')
        h.append('<p>Конструкции из минимального охвата тем, которые не встретились в зачётных задачах. '
                 'Запросы выполняются на учебных базах sql-ex и в 30 зачётных задач не входят.</p>')
        for k in missing:
            title, sql = EXTRA[k]
            h.append('<h3>%s</h3><pre>%s</pre>' % (html.escape(title), html.escape(sql)))

    if rating:
        h.append('<h2 class="pb">7. Рейтинговые задачи, проверенные в гостевом режиме</h2>')
        h.append('<p>Рейтинговый этап открывает задачи последовательно. Без учётной записи решения не сохраняются, '
                 'поэтому эти задачи тоже не засчитаны и приведены только как подтверждение, что запросы работают '
                 'на сайте.</p>')
        for n in sorted(rating):
            q = query(n, "queries_rating")
            if q is None:
                continue
            db, _, stmt = rating[n]
            st, dt = rating_status.get(n, ["не проверено", ""])
            h.append('<h3>Рейтинговая задача %02d, база «%s»</h3>' % (n, html.escape(db)))
            if stmt:
                h.append('<p><i>%s</i></p>' % html.escape(stmt))
            h.append('<p>Результат: %s%s.</p>' % (html.escape(st), (", " + html.escape(dt)) if dt else ""))
            h.append('<pre>%s</pre>' % html.escape(q))

    h.append('<h2 class="pb">8. Подтверждение</h2>')
    if shots:
        for i, p in enumerate(shots, 1):
            name = os.path.splitext(os.path.basename(p))[0]
            h.append('<figure><img src="screenshots/%s"><figcaption>Рисунок %d. %s</figcaption></figure>' % (
                os.path.basename(p), i, html.escape(caption(name, meta["login"]))))
    else:
        h.append('<p class="note">Скриншоты будут добавлены после отправки решений.</p>')

    h.append('<h2>9. Итоговая сводка</h2>')
    h.append('<p>Принято проверяющей системой под учётной записью: <b>%d из %d</b>.</p>' % (accepted, TOTAL))
    if guest:
        h.append('<p>Подготовлено и проверено локально: %d из %d. Рейтинговых задач, проверенных на сайте в гостевом '
                 'режиме с ответом «Правильно.»: %d. Причина отсутствия засчитанных задач: не удалось '
                 'активировать учётную запись sql-ex, код подтверждения не пришёл на почту.</p>' % (
                     len(feats), TOTAL,
                     sum(1 for v in rating_status.values() if v[0].startswith("Правильно"))))
    h.append('</body></html>')

    with open(os.path.join(ROOT, "sql_ex_report.html"), "w", encoding="utf-8") as f:
        f.write("\n".join(h))
    print("accepted=%d solved_files=%d screenshots=%d missing_topics=%s" % (
        accepted, len(feats), len(shots), ",".join(missing) or "none"))


if __name__ == "__main__":
    main()
