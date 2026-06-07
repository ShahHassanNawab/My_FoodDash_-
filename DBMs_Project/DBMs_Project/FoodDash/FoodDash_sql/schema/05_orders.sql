-- ================================================================
-- FoodDash — TABLE: orders
-- File    : 05_orders.sql
-- Purpose : One record per checkout session (one complete order)
--
-- Relationships:
--   MANY orders → 1 user          (FK)
--   MANY orders → 1 restaurant    (FK)
--   1 order     → MANY order_items
--   1 order     ↔ 1 delivery_details  (1-to-1 via UNIQUE FK)
--   1 order     ↔ 1 payment
--   1 order     → MANY order_tracking rows
--
-- FIXES APPLIED:
--   - 'total_amount' INT → DECIMAL(10,2) for correct money handling
--   - Column 'total' renamed → 'total_amount' (self-documenting)
--   - Column 'ordered_at' renamed → 'placed_at' (matches seeds/queries)
--   - Column 'payment_method' REMOVED — payment info now lives in
--     the payments table (avoids duplication / normalization fix)
--   - Added 'restaurant_name' as a denormalized snapshot column
--     so order history shows correct name even if restaurant renames
--   - status CHECK constraint added for valid values only
--   - tracking_step CHECK constraint added (1–4)
-- ================================================================

USE fooddash;

CREATE TABLE orders (
    id              VARCHAR(30)    NOT NULL                          COMMENT 'Business key: FD-<unix_ms> e.g. FD-1716900000000',
    user_id         INT            NOT NULL                          COMMENT 'Customer who placed the order',
    restaurant_id   INT            NOT NULL                          COMMENT 'Restaurant the order was placed at',
    restaurant_name VARCHAR(100)   NOT NULL                          COMMENT 'Snapshot of restaurant name at order time',
    status          VARCHAR(30)    NOT NULL DEFAULT 'confirmed'      COMMENT 'confirmed | preparing | out_for_delivery | delivered',
    tracking_step   TINYINT        NOT NULL DEFAULT 1                COMMENT '1=Confirmed 2=Preparing 3=On the Way 4=Delivered',
    total_amount    DECIMAL(10,2)  NOT NULL                          COMMENT 'Grand total in PKR (sum of unit_price × quantity)',
    placed_at       TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Date and time the order was placed',

    -- Primary Key
    PRIMARY KEY (id),

    -- Only allow valid status values
    CONSTRAINT chk_orders_status CHECK (
        status IN ('confirmed', 'preparing', 'out_for_delivery', 'delivered', 'cancelled')
    ),

    -- Tracking step must be 1 through 4
    CONSTRAINT chk_orders_tracking_step CHECK (tracking_step BETWEEN 1 AND 4),

    -- Grand total must be positive
    CONSTRAINT chk_orders_total CHECK (total_amount > 0),

    -- FK → users.id  (RESTRICT: keep user rows while order history exists)
    CONSTRAINT fk_orders_user
        FOREIGN KEY (user_id)
        REFERENCES users (id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,

    -- FK → restaurants.id  (RESTRICT: keep restaurant rows in history)
    CONSTRAINT fk_orders_restaurant
        FOREIGN KEY (restaurant_id)
        REFERENCES restaurants (id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,

    -- Indexes for the most common query patterns
    INDEX idx_orders_user        (user_id),
    INDEX idx_orders_restaurant  (restaurant_id),
    INDEX idx_orders_status      (status),
    INDEX idx_orders_placed_at   (placed_at)

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci
  COMMENT='Customer orders placed through the checkout flow';
