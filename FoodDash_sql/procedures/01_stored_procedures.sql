-- ================================================================
-- FoodDash — Stored Procedures
-- File    : 01_stored_procedures.sql
--
-- FIXES APPLIED:
--   - add_to_cart: parameters now include restaurant_name
--     (required by cart_items table schema)
--   - add_to_cart: INSERT now includes unit_price and
--     restaurant_name columns (were missing — would have failed)
--   - place_order: INSERT into orders uses 'total_amount'
--     (was 'total' — column was renamed in corrected schema)
--   - place_order: INSERT into orders now includes 'restaurant_name'
--   - place_order: INSERT into order_items now includes 'item_name'
--   - get_user_orders: SELECT uses 'total_amount' and 'placed_at'
--   - advance_order: logic is correct, no changes needed
--   - All procedures wrapped in DROP IF EXISTS for safe re-running
-- ================================================================

USE fooddash;

DELIMITER $$

-- ----------------------------------------------------------------
-- SP1: add_to_cart
--
-- Called when the user clicks "Add to Cart" on any menu item.
-- Logic: if the item already exists in the cart for that user,
-- increase its quantity. Otherwise, insert a new row.
--
-- Usage:
--   CALL add_to_cart(1, 401, 4, 'KFC', 1, 650.00);
-- ----------------------------------------------------------------
DROP PROCEDURE IF EXISTS add_to_cart$$

CREATE PROCEDURE add_to_cart(
    IN p_user_id         INT,
    IN p_menu_item_id    INT,
    IN p_restaurant_id   INT,
    IN p_restaurant_name VARCHAR(100),
    IN p_quantity        INT,
    IN p_unit_price      DECIMAL(10,2)
)
BEGIN
    DECLARE v_existing_id INT DEFAULT NULL;

    -- Check if this item is already in the cart for this user
    SELECT id INTO v_existing_id
    FROM cart_items
    WHERE user_id = p_user_id
      AND menu_item_id = p_menu_item_id
    LIMIT 1;

    IF v_existing_id IS NOT NULL THEN
        -- Item already exists: add to the current quantity
        UPDATE cart_items
        SET quantity = quantity + p_quantity
        WHERE id = v_existing_id;
    ELSE
        -- New item: insert a fresh row
        INSERT INTO cart_items
            (user_id, menu_item_id, restaurant_id, restaurant_name, quantity, unit_price)
        VALUES
            (p_user_id, p_menu_item_id, p_restaurant_id, p_restaurant_name, p_quantity, p_unit_price);
    END IF;
END$$


-- ----------------------------------------------------------------
-- SP2: place_order
--
-- Called when customer clicks "Confirm Order" at checkout.
-- Steps performed inside one transaction:
--   1. Generate a unique order ID
--   2. Create the order row
--   3. Copy cart items → order_items (with item name snapshot)
--   4. Save delivery details
--   5. Create payment record (pending)
--   6. Write first tracking log entry (Order Confirmed)
--   7. Clear the user's cart for this restaurant
--
-- Usage:
--   CALL place_order(
--       1, 4, 'KFC', 1449.00, 1,
--       'Alex Demo', '03001234567', 'alex@food.com',
--       'House 12, St 5', 'Rawalpindi', '46000', 'Ring bell',
--       @order_id
--   );
--   SELECT @order_id;
-- ----------------------------------------------------------------
DROP PROCEDURE IF EXISTS place_order$$

CREATE PROCEDURE place_order(
    IN  p_user_id            INT,
    IN  p_restaurant_id      INT,
    IN  p_restaurant_name    VARCHAR(100),
    IN  p_total_amount       DECIMAL(10,2),
    IN  p_payment_method_id  INT,
    IN  p_recipient_name     VARCHAR(100),
    IN  p_phone              VARCHAR(20),
    IN  p_email              VARCHAR(150),
    IN  p_address            TEXT,
    IN  p_city               VARCHAR(80),
    IN  p_postal_code        VARCHAR(15),
    IN  p_notes              TEXT,
    OUT p_order_id           VARCHAR(30)
)
BEGIN
    DECLARE v_order_id VARCHAR(30);

    -- Generate a unique order code based on current millisecond timestamp
    -- Format: FD-<unix_milliseconds>  e.g. FD-1746000000001
    SET v_order_id = CONCAT('FD-', FLOOR(UNIX_TIMESTAMP(NOW(3)) * 1000));

    -- Save the generated ID to the OUT parameter so the caller can use it
    SET p_order_id = v_order_id;

    -- Step 1: Create the order record
    INSERT INTO orders
        (id, user_id, restaurant_id, restaurant_name, total_amount, status, tracking_step)
    VALUES
        (v_order_id, p_user_id, p_restaurant_id, p_restaurant_name,
         p_total_amount, 'confirmed', 1);

    -- Step 2: Copy cart items into order_items
    -- item_name is snapshotted so the receipt is always accurate
    INSERT INTO order_items
        (order_id, menu_item_id, item_name, unit_price, quantity)
    SELECT
        v_order_id,
        c.menu_item_id,
        m.name,         -- snapshot of item name at order time
        c.unit_price,   -- snapshot of price at order time
        c.quantity
    FROM cart_items c
    JOIN menu_items m ON c.menu_item_id = m.id
    WHERE c.user_id = p_user_id
      AND c.restaurant_id = p_restaurant_id;

    -- Step 3: Save delivery details from the checkout form
    INSERT INTO delivery_details
        (order_id, recipient_name, phone, email, address, city, postal_code, notes)
    VALUES
        (v_order_id, p_recipient_name, p_phone, p_email,
         p_address, p_city, p_postal_code, p_notes);

    -- Step 4: Create a pending payment record
    INSERT INTO payments
        (order_id, payment_method_id, amount, status)
    VALUES
        (v_order_id, p_payment_method_id, p_total_amount, 'pending');

    -- Step 5: Write the first tracking log entry
    INSERT INTO order_tracking (order_id, step, status_label)
    VALUES (v_order_id, 1, 'Order Confirmed');

    -- Step 6: Clear the user's cart for this restaurant after checkout
    DELETE FROM cart_items
    WHERE user_id = p_user_id
      AND restaurant_id = p_restaurant_id;

END$$


-- ----------------------------------------------------------------
-- SP3: advance_order
--
-- Called by the restaurant dashboard or admin panel to move the
-- order to the next step.
-- Steps: Confirmed(1) → Preparing(2) → Out for Delivery(3) → Delivered(4)
-- When delivered, the payment is also marked as 'completed'.
--
-- Usage:
--   CALL advance_order('FD-1746000000001');
-- ----------------------------------------------------------------
DROP PROCEDURE IF EXISTS advance_order$$

CREATE PROCEDURE advance_order(IN p_order_id VARCHAR(30))
BEGIN
    DECLARE v_step       TINYINT;
    DECLARE v_new_step   TINYINT;
    DECLARE v_new_status VARCHAR(30);
    DECLARE v_new_label  VARCHAR(60);

    -- Get the current tracking step for this order
    SELECT tracking_step INTO v_step
    FROM orders
    WHERE id = p_order_id;

    -- Only advance if not already at the final step (4 = Delivered)
    IF v_step IS NOT NULL AND v_step < 4 THEN

        SET v_new_step = v_step + 1;

        -- Map step number → status column value
        SET v_new_status = CASE v_new_step
            WHEN 2 THEN 'preparing'
            WHEN 3 THEN 'out_for_delivery'
            WHEN 4 THEN 'delivered'
            ELSE         'confirmed'
        END;

        -- Map step number → human-readable tracking label
        SET v_new_label = CASE v_new_step
            WHEN 1 THEN 'Order Confirmed'
            WHEN 2 THEN 'Preparing Food'
            WHEN 3 THEN 'Out for Delivery'
            WHEN 4 THEN 'Delivered'
        END;

        -- Update the order row
        UPDATE orders
        SET status        = v_new_status,
            tracking_step = v_new_step
        WHERE id = p_order_id;

        -- Append a new tracking log entry
        INSERT INTO order_tracking (order_id, step, status_label)
        VALUES (p_order_id, v_new_step, v_new_label);

        -- When order reaches 'Delivered', mark payment as completed
        IF v_new_step = 4 THEN
            UPDATE payments
            SET status  = 'completed',
                paid_at = NOW()
            WHERE order_id = p_order_id;
        END IF;

    END IF;
END$$


-- ----------------------------------------------------------------
-- SP4: get_user_orders
--
-- Returns the full order history for a user, including delivery
-- address and payment method — used on the Order History page.
--
-- Usage:
--   CALL get_user_orders(1);
-- ----------------------------------------------------------------
DROP PROCEDURE IF EXISTS get_user_orders$$

CREATE PROCEDURE get_user_orders(IN p_user_id INT)
BEGIN
    SELECT
        o.id                AS order_code,
        o.restaurant_name,
        o.total_amount,
        o.status,
        o.tracking_step,
        o.placed_at,
        d.recipient_name,
        d.phone,
        d.city,
        pm.label            AS payment_method
    FROM orders o
    LEFT JOIN delivery_details  d  ON d.order_id           = o.id
    LEFT JOIN payments          p  ON p.order_id           = o.id
    LEFT JOIN payment_methods   pm ON pm.id                = p.payment_method_id
    WHERE o.user_id = p_user_id
    ORDER BY o.placed_at DESC;
END$$

DELIMITER ;
