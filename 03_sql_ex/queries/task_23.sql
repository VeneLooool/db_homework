SELECT p.maker
FROM PC AS pc
JOIN Product AS p ON p.model = pc.model
WHERE pc.speed >= 750
INTERSECT
SELECT p.maker
FROM Laptop AS l
JOIN Product AS p ON p.model = l.model
WHERE l.speed >= 750;
