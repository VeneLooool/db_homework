SELECT DISTINCT p.maker AS Maker
FROM Product AS p
JOIN PC AS pc ON pc.model = p.model
WHERE pc.speed >= 450;
