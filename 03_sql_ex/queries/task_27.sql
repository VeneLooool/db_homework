SELECT p.maker, AVG(pc.hd) AS avg_hd
FROM PC AS pc
JOIN Product AS p ON p.model = pc.model
WHERE p.maker IN (SELECT maker FROM Product WHERE type = 'Printer')
GROUP BY p.maker;
