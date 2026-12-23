SELECT p.maker, MAX(pc.price) AS max_price
FROM PC AS pc
JOIN Product AS p ON p.model = pc.model
GROUP BY p.maker;
