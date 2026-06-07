-- ================================================================
-- FoodDash — TABLE: cart_items
-- File    : 08_cart_items.sql
-- Purpose : Persistent shopping cart — one row per user+item combo
--
-- Relationships:
--   MANY cart_items → 1 user         (FK)
--   MANY cart_items → 1 menu_item    (FK)
--   MANY cart_items → 1 restaurant   (FK)
--
-- FIXES APPLIED:
--   - unit_price added as DECIMAL(10,2) — was missing in original
--     but referenced in stored procedures, seed data, and views
--   - restaurant_name added as snapshot column — referenced in
--     procedures/views but was missing from original table
--   - CHECK constraint added: quantity must be >= 1
--   - CHECK constraint added: unit_price must be > 0
--   - UNIQUE KEY now correctly names both columns for clarity
-- ================================================================

USE fooddash;

CREATE TABLE cart_items (
    id              INT            NOT NULL AUTO_INCREMENT            COMMENT 'Surrogate primary key',
    user_id         INT            NOT NULL                           COMMENT 'Owner of this cart entry',
    menu_item_id    INT            NOT NULL                           COMMENT 'Item added to cart',
    restaurant_id   INT            NOT NULL                           COMMENT 'Restaurant the item belongs to',
    restaurant_name VARCHAR(100)   NOT NULL                           COMMENT 'Snapshot of restaurant name for cart display',
    quantity        INT            NOT NULL DEFAULT 1                 COMMENT 'Current quantity in cart (min 1)',
    unit_price      DECIMAL(10,2)  NOT NULL                           COMMENT 'Price at time of adding to cart',
    added_at        TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'When the item was first added to cart',

    -- Primary Key
    PRIMARY KEY (id),

    -- Prevents duplicate rows — forces a quantity update instead of a new insert
    -- (matches the addToCart() logic in the frontend)
    UNIQUE KEY uq_cart_user_item (user_id, menu_item_id),

    -- Business rules
    CONSTRAINT chk_cart_quantity   CHECK (quantity >= 1),
    CONSTRAINT chk_cart_unit_price CHECK (unit_price > 0),

    -- FK → users.id  (cascade: clear cart when account is deleted)
    CONSTRAINT fk_cart_items_user
        FOREIGN KEY (user_id)
        REFERENCES users (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    -- FK → menu_items.id  (cascade: remove cart entry if item removed from menu)
    CONSTRAINT fk_cart_items_menu_item
        FOREIGN KEY (menu_item_id)
        REFERENCES menu_items (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    -- FK → restaurants.id
    CONSTRAINT fk_cart_items_restaurant
        FOREIGN KEY (restaurant_id)
        REFERENCES restaurants (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    -- Fast cart load on login (user's full cart in one query)
    INDEX idx_cart_items_user       (user_id),
    INDEX idx_cart_items_restaurant (restaurant_id)

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci
  COMMENT='Active shopping cart items per user (persistent across sessions)';
