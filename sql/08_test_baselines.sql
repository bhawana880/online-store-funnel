-- Question: what are the starting rates and daily traffic for the two possible A/B tests?
-- Traffic is counted by each visitor's first day in the test, so nobody is counted twice.
WITH out_page AS (
    -- Test A: visitors who land on an out-of-stock product. Do they add anything to the cart afterwards?
    SELECT visitor_id, MIN(event_time) AS start_time
    FROM events WHERE event = 'view' AND in_stock = 0
    GROUP BY visitor_id
),
test_a AS (
    SELECT o.visitor_id, o.start_time,
           EXISTS (SELECT 1 FROM visitor_items v
                   WHERE v.visitor_id = o.visitor_id AND v.carted_at >= o.start_time) AS success
    FROM out_page o
),
test_b AS (
    -- Test B: visitors who add a product to the cart. Do they buy it?
    SELECT visitor_id, MIN(carted_at) AS start_time, MAX(bought_at IS NOT NULL) AS success
    FROM visitor_items WHERE carted_at IS NOT NULL
    GROUP BY visitor_id
)
SELECT 'A. Out-of-stock page' AS test, COUNT(*) AS visitors, SUM(success) AS successes,
       ROUND(100.0 * AVG(success), 2) AS rate_pct,
       ROUND(1.0 * COUNT(*) / COUNT(DISTINCT DATE(start_time)), 1) AS new_visitors_per_day
FROM test_a
UNION ALL
SELECT 'B. Cart reminder', COUNT(*), SUM(success), ROUND(100.0 * AVG(success), 2),
       ROUND(1.0 * COUNT(*) / COUNT(DISTINCT DATE(start_time)), 1)
FROM test_b;
