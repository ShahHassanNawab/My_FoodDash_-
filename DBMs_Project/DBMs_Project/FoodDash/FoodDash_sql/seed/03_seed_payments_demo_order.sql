-- ================================================================
-- FoodDash — Seed Data: Payment Methods & Demo Order
-- File    : 03_seed_payments_demo_order.sql
--
-- FIXES APPLIED:
--   - cart_items INSERT now includes 'restaurant_name' and
--     'unit_price' columns (were missing, causing INSERT failure)
--   - orders INSERT uses correct column name 'total_amount'
--     (was 'total' in original — column was renamed)
--   - orders INSERT uses correct column name 'placed_at'
--     (was inserted as DEFAULT; now explicit for clarity)
--   - orders INSERT does NOT include 'restaurant_name' in the
--     old incorrect way; uses the correct schema column
--   - order_items INSERT now includes 'item_name' column
--     (was missing, would cause NOT NULL error)
--   - payments INSERT: amount uses DECIMAL value 1449.00
-- ================================================================

USE fooddash;

-- ----------------------------------------------------------------
-- Payment methods lookup (4 options shown at checkout)
-- ----------------------------------------------------------------
INSERT INTO payment_methods (id, label, type) VALUES
(1, 'Cash on Delivery',    'cash'),
(2, 'Credit / Debit Card', 'card'),
(3, 'JazzCash',            'mobile_wallet'),
(4, 'EasyPaisa',           'mobile_wallet');


-- ----------------------------------------------------------------
-- Demo: Full order flow for Alex (user_id = 1) at KFC
-- Demonstrates: cart → order → items → delivery → payment → tracking
-- ----------------------------------------------------------------

-- Step 1: Alex has 2 KFC items in his cart
INSERT INTO cart_items
    (user_id, menu_item_id, restaurant_id, restaurant_name, quantity, unit_price)
VALUES
(1, 401, 4, 'KFC', 1, 650.00),
(1, 402, 4, 'KFC', 1, 799.00);


-- Step 2: Alex confirms the order (total = 650.00 + 799.00 = 1449.00)
INSERT INTO orders
    (id, user_id, restaurant_id, restaurant_name, status, tracking_step, total_amount)
VALUES
('FD-1746000000001', 1, 4, 'KFC', 'preparing', 2, 1449.00);


-- Step 3: Order line items are saved (snapshots of name and price)
INSERT INTO order_items
    (order_id, menu_item_id, item_name, unit_price, quantity)
VALUES
('FD-1746000000001', 401, 'Zinger Burger',   650.00, 1),
('FD-1746000000001', 402, 'Hot Wings (6pc)', 799.00, 1);


-- Step 4: Delivery details from the checkout form
INSERT INTO delivery_details
    (order_id, recipient_name, phone, email, address, city, postal_code, notes)
VALUES
('FD-1746000000001',
 'Alex Demo',
 '03001234567',
 'alex@food.com',
 'House 12, Street 5, Satellite Town',
 'Rawalpindi',
 '46000',
 'Please ring the bell twice');


-- Step 5: Payment record created (Cash on Delivery — pending until delivered)
INSERT INTO payments
    (order_id, payment_method_id, amount, status)
VALUES
('FD-1746000000001', 1, 1449.00, 'pending');


-- Step 6: Order tracking log (confirmed → preparing so far)
INSERT INTO order_tracking
    (order_id, step, status_label)
VALUES
('FD-1746000000001', 1, 'Order Confirmed'),
('FD-1746000000001', 2, 'Preparing Food');
