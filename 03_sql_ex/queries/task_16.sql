SELECT DISTINCT a.model, b.model, a.speed, a.ram
FROM PC AS a
JOIN PC AS b
  ON a.speed = b.speed
 AND a.ram = b.ram
 AND a.model > b.model;
