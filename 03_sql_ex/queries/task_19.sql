SELECT p.maker, AVG(l.screen) AS avg_screen
FROM Laptop AS l
JOIN Product AS p ON p.model = l.model
GROUP BY p.maker;
