-- ================================================================
-- FoodDash — Views
-- File    : 01_views.sql
--
-- FIXES APPLIED:
--   - v_full_menu: uses 'is_available' column (now exists in
--     corrected menu_items schema)
--   - v_order_dashboard: uses 'total_amount' and 'placed_at'
--     (updated column names)
--   - v_cart_summary: uses 'restaurant_name' from cart_items
--     (now a proper column — not a JOIN)
--   - All views use CREATE OR REPLACE (safe to re-run)
-- ================================================================

USE fooddash;

-- ----------------------------------------------------------------
-- View 1: v_full_menu
-- Full menu with restaurant name — used on the menu browse page
-- Usage: SELECT * FROM v_full_menu WHERE restaurant_id = 4;
-- ----------------------------------------------------------------
CREATE OR REPLACE VIEW v_full_menu AS
SELECT
    m.id            AS item_id,
    r.id            AS restaurant_id,
    r.name          AS restaurant_name,
    r.cuisine,
    m.name          AS item_name,
    m.price,
    m.description,
    m.image_url,
    m.is_available
FROM menu_items  m
JOIN restaurants r ON m.restaurant_id = r.id
WHERE m.is_available = 1
ORDER BY r.id, m.id;


-- ----------------------------------------------------------------
-- View 2: v_order_dashboard
-- Complete order summary for admin dashboard
-- Usage: SELECT * FROM v_order_dashboard ORDER BY placed_at DESC;
-- ----------------------------------------------------------------
CREATE OR REPLACE VIEW v_order_dashboard AS
SELECT
    o.id                AS order_code,
    u.name              AS customer_name,
    u.email             AS customer_email,
    o.restaurant_name,
    o.total_amount,
    o.status,
    o.tracking_step,
    o.placed_at,
    d.recipient_name,
    d.phone,
    d.city,
    d.postal_code,
    pm.label            AS payment_method,
    p.status            AS payment_status
FROM orders o
JOIN users               u  ON o.user_id             = u.id
LEFT JOIN delivery_details d  ON d.order_id           = o.id
LEFT JOIN payments         p  ON p.order_id            = o.id
LEFT JOIN payment_methods  pm ON pm.id                 = p.payment_method_id;


-- ----------------------------------------------------------------
-- View 3: v_cart_summary
-- Cart totals per user per restaurant — for cart badge & summary
-- Usage: SELECT * FROM v_cart_summary WHERE user_id = 1;
-- ----------------------------------------------------------------
CREATE OR REPLACE VIEW v_cart_summary AS
SELECT
    c.user_id,
    u.name                          AS customer_name,
    c.restaurant_name,
    COUNT(c.id)                     AS distinct_items,
    SUM(c.quantity)                 AS total_quantity,
    SUM(c.quantity * c.unit_price)  AS cart_total_pkr
FROM cart_items c
JOIN users u ON c.user_id = u.id
GROUP BY c.user_id, u.name, c.restaurant_name;


-- ----------------------------------------------------------------
-- View 4: v_restaurant_revenue
-- Revenue and order count per restaurant — for reporting
-- Usage: SELECT * FROM v_restaurant_revenue;
-- ----------------------------------------------------------------
CREATE OR REPLACE VIEW v_restaurant_revenue AS
SELECT
    r.id                    AS restaurant_id,
    r.name                  AS restaurant_name,
    COUNT(o.id)             AS total_orders,
    SUM(o.total_amount)     AS total_revenue_pkr,
    AVG(o.total_amount)     AS avg_order_value_pkr
FROM restaurants r
LEFT JOIN orders o ON o.restaurant_id = r.id
GROUP BY r.id, r.name
ORDER BY total_revenue_pkr DESC;
