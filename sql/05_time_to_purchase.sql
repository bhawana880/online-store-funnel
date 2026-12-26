-- Question: how long after adding a product to the cart do people buy it?
WITH gaps AS (
    SELECT (JULIANDAY(bought_at) - JULIANDAY(carted_at)) * 24 * 60 AS minutes
    FROM visitor_items
    WHERE bought_at IS NOT NULL
),
groups AS (
    SELECT CASE WHEN minutes <= 15 THEN '1. Within 15 minutes'
                WHEN minutes <= 60 THEN '2. 15 to 60 minutes'
                WHEN minutes <= 1440 THEN '3. 1 to 24 hours'
                ELSE '4. More than a day' END AS time_to_buy
    FROM gaps
)
SELECT time_to_buy,
       COUNT(*)                                                                AS purchases,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)                      AS pct,
       ROUND(100.0 * SUM(COUNT(*)) OVER (ORDER BY time_to_buy) / SUM(COUNT(*)) OVER (), 1) AS running_pct
FROM groups
GROUP BY time_to_buy
ORDER BY time_to_buy;
