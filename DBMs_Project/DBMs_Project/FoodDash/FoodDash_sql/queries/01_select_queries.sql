-- ================================================================
-- FoodDash — Useful SELECT Queries
-- File    : 01_select_queries.sql
--
-- FIXES APPLIED:
--   - All column names updated to match corrected schema:
--       'total'             → 'total_amount'
--       'placed_at'         used consistently (was 'ordered_at')
--       'password_hash'     used (was 'password')
--       'delivery_time_range' used (was 'delivery_time')
--   - Removed 'is_available' from cart query (not in cart_items)
--   - Revenue report now uses 'restaurant_name' snapshot column
-- ================================================================

USE fooddash;

-- ----------------------------------------------------------------
-- 1. See all tables in the database
-- ----------------------------------------------------------------
SHOW TABLES;


-- ----------------------------------------------------------------
-- 2. All registered users
-- ----------------------------------------------------------------
SELECT id, name, email, created_at
FROM users
ORDER BY id;


-- ----------------------------------------------------------------
-- 3. All restaurants (active only)
-- ----------------------------------------------------------------
SELECT id, name, cuisine, rating, delivery_time_range, tag
FROM restaurants
WHERE is_active = 1
ORDER BY id;


-- ----------------------------------------------------------------
-- 4. All menu items grouped by restaurant
-- ----------------------------------------------------------------
SELECT
    r.name          AS restaurant,
    m.id,
    m.name          AS item,
    m.price,
    m.is_available
FROM menu_items  m
JOIN restaurants r ON m.restaurant_id = r.id
ORDER BY r.id, m.id;


-- ----------------------------------------------------------------
-- 5. KFC menu only (restaurant_id = 4), available items
-- ----------------------------------------------------------------
SELECT id, name, price, description
FROM menu_items
WHERE restaurant_id = 4
  AND is_available = 1
ORDER BY id;


-- ----------------------------------------------------------------
-- 6. Alex's current cart (user_id = 1) with line totals
-- ----------------------------------------------------------------
SELECT
    c.id,
    c.restaurant_name,
    m.name                          AS item,
    c.quantity,
    c.unit_price,
    (c.quantity * c.unit_price)     AS line_total,
    c.added_at
FROM cart_items c
JOIN menu_items m ON c.menu_item_id = m.id
WHERE c.user_id = 1
ORDER BY c.added_at DESC;


-- ----------------------------------------------------------------
-- 7. All orders with customer and restaurant name
-- ----------------------------------------------------------------
SELECT
    o.id            AS order_code,
    u.name          AS customer,
    o.restaurant_name,
    o.total_amount,
    o.status,
    o.tracking_step,
    o.placed_at
FROM orders o
JOIN users u ON o.user_id = u.id
ORDER BY o.placed_at DESC;


-- ----------------------------------------------------------------
-- 8. Full order detail: line items + delivery info for one order
-- ----------------------------------------------------------------
SELECT
    o.id                            AS order_code,
    oi.item_name,
    oi.unit_price,
    oi.quantity,
    (oi.unit_price * oi.quantity)   AS line_total,
    d.recipient_name,
    d.phone,
    d.address,
    d.city,
    d.postal_code,
    d.notes
FROM orders o
JOIN order_items      oi ON oi.order_id = o.id
JOIN delivery_details d  ON d.order_id  = o.id
WHERE o.id = 'FD-1746000000001';


-- ----------------------------------------------------------------
-- 9. Payment info for a specific order
-- ----------------------------------------------------------------
SELECT
    p.order_id,
    pm.label        AS payment_method,
    pm.type,
    p.amount,
    p.status        AS payment_status,
    p.paid_at
FROM payments p
JOIN payment_methods pm ON p.payment_method_id = pm.id
WHERE p.order_id = 'FD-1746000000001';


-- ----------------------------------------------------------------
-- 10. Full tracking timeline for an order (ordered by step)
-- ----------------------------------------------------------------
SELECT
    ot.order_id,
    ot.step,
    ot.status_label,
    ot.updated_at
FROM order_tracking ot
WHERE ot.order_id = 'FD-1746000000001'
ORDER BY ot.step ASC;


-- ----------------------------------------------------------------
-- 11. Order history for a specific user (order history page)
-- ----------------------------------------------------------------
SELECT
    o.id            AS order_code,
    o.restaurant_name,
    o.total_amount,
    o.status,
    o.tracking_step,
    o.placed_at
FROM orders o
WHERE o.user_id = 1
ORDER BY o.placed_at DESC;


-- ----------------------------------------------------------------
-- 12. Revenue report: total sales per restaurant
-- ----------------------------------------------------------------
SELECT
    o.restaurant_name,
    COUNT(o.id)             AS total_orders,
    SUM(o.total_amount)     AS total_revenue_pkr
FROM orders o
GROUP BY o.restaurant_name
ORDER BY total_revenue_pkr DESC;


-- ----------------------------------------------------------------
-- 13. Top selling menu items by quantity across all orders
-- ----------------------------------------------------------------
SELECT
    oi.item_name,
    SUM(oi.quantity)                    AS total_units_sold,
    SUM(oi.unit_price * oi.quantity)    AS total_revenue_pkr
FROM order_items oi
GROUP BY oi.item_name
ORDER BY total_units_sold DESC;


-- ----------------------------------------------------------------
-- 14. Find a user by email (used during login flow)
-- ----------------------------------------------------------------
SELECT id, name, email, password_hash
FROM users
WHERE email = 'alex@food.com';


-- ----------------------------------------------------------------
-- 15. Cart item count for a user (drives the cart badge number)
-- ----------------------------------------------------------------
SELECT SUM(quantity) AS cart_count
FROM cart_items
WHERE user_id = 1;


-- ----------------------------------------------------------------
-- 16. All available payment methods
-- ----------------------------------------------------------------
SELECT id, label, type
FROM payment_methods
ORDER BY id;


-- ----------------------------------------------------------------
-- 17. Orders with status 'preparing' (restaurant dashboard view)
-- ----------------------------------------------------------------
SELECT
    o.id            AS order_code,
    o.restaurant_name,
    u.name          AS customer_name,
    o.total_amount,
    o.placed_at
FROM orders o
JOIN users u ON o.user_id = u.id
WHERE o.status = 'preparing'
ORDER BY o.placed_at ASC;
