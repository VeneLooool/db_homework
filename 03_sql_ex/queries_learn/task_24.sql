WITH all_models AS (
    SELECT model, price FROM PC
    UNION
    SELECT model, price FROM Laptop
    UNION
    SELECT model, price FROM Printer
)
SELECT model
FROM all_models
WHERE price = (SELECT MAX(price) FROM all_models);
