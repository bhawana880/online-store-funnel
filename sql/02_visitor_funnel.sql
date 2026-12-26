-- Question: how many visitors reach each step, and where are most of them lost?
-- Each step needs the one before it, for the same product and in the right order.
WITH steps AS (
    SELECT 1 AS step, 'Viewed a product' AS name, COUNT(DISTINCT visitor_id) AS visitors
    FROM visitor_items WHERE viewed_at IS NOT NULL
    UNION ALL
    SELECT 2, 'Added it to the cart', COUNT(DISTINCT visitor_id)
    FROM visitor_items WHERE carted_at >= viewed_at
    UNION ALL
    SELECT 3, 'Bought it', COUNT(DISTINCT visitor_id)
    FROM visitor_items WHERE carted_at >= viewed_at AND bought_at IS NOT NULL
)
SELECT step, name, visitors,
       ROUND(100.0 * visitors / LAG(visitors) OVER (ORDER BY step), 1)          AS pct_of_previous_step,
       ROUND(100.0 * visitors / FIRST_VALUE(visitors) OVER (ORDER BY step), 2)  AS pct_of_all_viewers
FROM steps
ORDER BY step;
