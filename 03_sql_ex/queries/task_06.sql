SELECT DISTINCT p.maker, l.speed
FROM Product AS p
JOIN Laptop AS l ON l.model = p.model
WHERE l.hd >= 10;
