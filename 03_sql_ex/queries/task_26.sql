SELECT AVG(t.price) AS avg_price
FROM (
    SELECT pc.price
    FROM PC AS pc
    JOIN Product AS p ON p.model = pc.model
    WHERE p.maker = 'A'
    UNION ALL
    SELECT l.price
    FROM Laptop AS l
    JOIN Product AS p ON p.model = l.model
    WHERE p.maker = 'A'
) AS t;
