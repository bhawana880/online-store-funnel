-- Question: at which hour (UTC) are carts least likely to become purchases?
SELECT
    CAST(STRFTIME('%H', carted_at) AS INT)               AS hour_utc,
    COUNT(*)                                             AS carts,
    COUNT(bought_at)                                     AS bought,
    ROUND(100.0 * COUNT(bought_at) / COUNT(*), 1)        AS bought_pct,
    RANK() OVER (ORDER BY 1.0 * COUNT(bought_at) / COUNT(*)) AS weakest_rank
FROM visitor_items
WHERE carted_at IS NOT NULL
GROUP BY hour_utc
ORDER BY hour_utc;
