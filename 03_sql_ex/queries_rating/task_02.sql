WITH months AS (
    SELECT DISTINCT DATEFROMPARTS(YEAR(date), MONTH(date), 1) AS month_start
    FROM Battles
),
nums AS (
    SELECT n
    FROM (VALUES (0), (1), (2), (3), (4), (5), (6), (7), (8), (9),
                 (10), (11), (12), (13), (14), (15), (16), (17), (18), (19),
                 (20), (21), (22), (23), (24), (25), (26), (27), (28), (29), (30)) AS t (n)
),
days AS (
    SELECT m.month_start, DATEADD(day, n.n, m.month_start) AS d
    FROM months AS m
    CROSS JOIN nums AS n
    WHERE MONTH(DATEADD(day, n.n, m.month_start)) = MONTH(m.month_start)
)
SELECT CONVERT(char(7), month_start, 120) AS month,
       SUM(CASE WHEN DATEDIFF(day, '19000101', d) % 7 = 0 THEN 1 ELSE 0 END) AS mon,
       SUM(CASE WHEN DATEDIFF(day, '19000101', d) % 7 = 1 THEN 1 ELSE 0 END) AS tue,
       SUM(CASE WHEN DATEDIFF(day, '19000101', d) % 7 = 2 THEN 1 ELSE 0 END) AS wed,
       SUM(CASE WHEN DATEDIFF(day, '19000101', d) % 7 = 3 THEN 1 ELSE 0 END) AS thu,
       SUM(CASE WHEN DATEDIFF(day, '19000101', d) % 7 = 4 THEN 1 ELSE 0 END) AS fri,
       SUM(CASE WHEN DATEDIFF(day, '19000101', d) % 7 = 5 THEN 1 ELSE 0 END) AS sat,
       SUM(CASE WHEN DATEDIFF(day, '19000101', d) % 7 = 6 THEN 1 ELSE 0 END) AS sun
FROM days
GROUP BY month_start;
