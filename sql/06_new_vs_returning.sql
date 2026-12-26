-- Question: do visitors who come back on another day buy more often?
-- This compares groups. It does not prove that coming back makes people buy.
WITH visitor AS (
    SELECT visitor_id,
           COUNT(DISTINCT DATE(event_time))  AS days,
           COUNT(*)                          AS events,
           MAX(event = 'addtocart')          AS carted,
           MAX(event = 'transaction')        AS bought
    FROM events
    GROUP BY visitor_id
)
SELECT
    CASE WHEN days = 1 THEN 'One day only' ELSE 'Came back another day' END  AS visitor_type,
    COUNT(*)                                                       AS visitors,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)             AS pct_of_visitors,
    ROUND(100.0 * AVG(carted), 2)                                  AS added_to_cart_pct,
    ROUND(100.0 * AVG(bought), 2)                                  AS bought_pct,
    ROUND(100.0 * SUM(bought) / SUM(SUM(bought)) OVER (), 1)       AS share_of_buyers_pct,
    ROUND(100.0 * AVG(events = 1), 1)                              AS left_after_one_event_pct
FROM visitor
GROUP BY visitor_type
ORDER BY visitors DESC;
