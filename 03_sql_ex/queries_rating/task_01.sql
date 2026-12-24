SELECT DISTINCT k.model
FROM PC AS k
JOIN PC AS m ON m.speed = k.speed
JOIN Laptop AS d ON d.hd = k.hd
JOIN Laptop AS o ON o.ram = k.ram AND d.screen = o.screen + 3
JOIN Printer AS v ON v.price = k.price
JOIN Printer AS t ON t.color = v.color AND t.type <> v.type AND m.price = 4 * t.price
JOIN Product AS pd ON pd.model = d.model
JOIN Product AS pm ON pm.model = m.model AND pm.maker = pd.maker
WHERE LEN(v.model) = LEN(o.model)
  AND LEN(v.model) >= 3
  AND LEFT(v.model, 2) = LEFT(o.model, 2)
  AND SUBSTRING(v.model, 3, 1) <> SUBSTRING(o.model, 3, 1)
  AND SUBSTRING(v.model, 4, LEN(v.model)) = SUBSTRING(o.model, 4, LEN(o.model));
