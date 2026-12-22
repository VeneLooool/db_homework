SELECT DISTINCT maker
FROM Product
WHERE type = 'Printer'
  AND maker IN (
        SELECT p.maker
        FROM PC AS pc
        JOIN Product AS p ON p.model = pc.model
        WHERE pc.ram = (SELECT MIN(ram) FROM PC)
          AND pc.speed = (SELECT MAX(speed)
                          FROM PC
                          WHERE ram = (SELECT MIN(ram) FROM PC))
      );
