-- Question: is it really stock, or are out-of-stock products simply less popular?
-- Compare each product with itself: keep products seen at least 20 times in stock AND 20 times out.
WITH product AS (
    SELECT item_id,
           SUM(in_stock = 1)                             AS views_in,
           SUM(in_stock = 0)                             AS views_out,
           SUM(in_stock = 1 AND carted_at >= viewed_at)  AS carts_in,
           SUM(in_stock = 0 AND carted_at >= viewed_at)  AS carts_out
    FROM visitor_items
    WHERE viewed_at IS NOT NULL
    GROUP BY item_id
    HAVING views_in >= 20 AND views_out >= 20
)
SELECT
    COUNT(*)                                                                       AS products,
    ROUND(100.0 * TOTAL(carts_in) / SUM(views_in), 2)                              AS cart_rate_in_stock_pct,
    ROUND(100.0 * TOTAL(carts_out) / SUM(views_out), 2)                            AS cart_rate_out_of_stock_pct,
    -- The same out-of-stock views, at each product's own in-stock rate
    ROUND(100.0 * TOTAL(1.0 * carts_in / views_in * views_out) / SUM(views_out), 2) AS expected_if_in_stock_pct
FROM product;
