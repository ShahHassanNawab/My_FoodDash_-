-- ================================================================
-- FoodDash — TABLE: menu_items
-- File    : 04_menu_items.sql
-- Purpose : Food items available in each restaurant's menu
--
-- Relationships:
--   MANY menu_items → 1 restaurant   (FK)
--   1 menu_item    → MANY order_items
--   1 menu_item    → MANY cart_items
--
-- FIXES APPLIED:
--   - price changed INT → DECIMAL(10,2) so fractional prices
--     are supported correctly (e.g. 549.50 PKR)
--   - Added 'is_available' flag (referenced in views/indexes
--     but was missing from the original table definition)
--   - Added CHECK constraint: price must be > 0
--   - Added 'created_at' for menu change tracking
-- ================================================================

USE fooddash;

CREATE TABLE menu_items (
    id             INT            NOT NULL AUTO_INCREMENT           COMMENT 'Surrogate primary key',
    restaurant_id  INT            NOT NULL                          COMMENT 'Which restaurant this item belongs to',
    name           VARCHAR(100)   NOT NULL                          COMMENT 'Item name e.g. Zinger Burger',
    description    TEXT           DEFAULT NULL                      COMMENT 'Short description shown on the menu card',
    price          DECIMAL(10,2)  NOT NULL                          COMMENT 'Price in PKR e.g. 550.00',
    image_url      TEXT           DEFAULT NULL                      COMMENT 'Item photo URL',
    is_available   TINYINT(1)     NOT NULL DEFAULT 1                COMMENT '1 = on menu, 0 = temporarily unavailable',
    created_at     TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Row creation time',

    -- Primary Key
    PRIMARY KEY (id),

    -- Price must be a positive value
    CONSTRAINT chk_menu_items_price CHECK (price > 0),

    -- FK → restaurants.id  (cascade: if restaurant deleted, remove its menu)
    CONSTRAINT fk_menu_items_restaurant
        FOREIGN KEY (restaurant_id)
        REFERENCES restaurants (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    -- Fast menu queries per restaurant (e.g. load KFC menu)
    INDEX idx_menu_items_restaurant  (restaurant_id),

    -- Fast filtering for available items only
    INDEX idx_menu_items_available   (is_available)

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci
  COMMENT='Food items available in each restaurant menu';
