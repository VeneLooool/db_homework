SELECT point,
       date,
       SUM(CASE WHEN kind = 'out' THEN amount END) AS Outcome,
       SUM(CASE WHEN kind = 'inc' THEN amount END) AS Income
FROM (
    SELECT point, date, inc AS amount, 'inc' AS kind FROM Income
    UNION ALL
    SELECT point, date, out AS amount, 'out' AS kind FROM Outcome
) AS t
GROUP BY point, date;
