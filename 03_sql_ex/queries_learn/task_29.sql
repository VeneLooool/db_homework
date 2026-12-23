SELECT COALESCE(i.point, o.point) AS point,
       COALESCE(i.date, o.date) AS date,
       i.inc,
       o.out
FROM Income_o AS i
FULL JOIN Outcome_o AS o
  ON o.point = i.point
 AND o.date = i.date;
