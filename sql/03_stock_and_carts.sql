-- Question: do shoppers add a product to the cart less often when it is out of stock?
-- One row is one visitor and one product. Stock is the status when they first viewed it.
SELECT
    CASE in_stock WHEN 1 THEN 'In stock' WHEN 0 THEN 'Out of stock' ELSE 'Not known' END  AS stock,
    COUNT(*)                                                         AS products_viewed,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)               AS share_of_views_pct,
    SUM(carted_at >= viewed_at)                                      AS added_to_cart,
    ROUND(100.0 * SUM(carted_at >= viewed_at) / COUNT(*), 2)         AS cart_rate_pct
FROM visitor_items
WHERE viewed_at IS NOT NULL
GROUP BY stock
ORDER BY products_viewed DESC;
