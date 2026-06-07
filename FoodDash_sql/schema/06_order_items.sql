-- ================================================================
-- FoodDash — TABLE: order_items
-- File    : 06_order_items.sql
-- Purpose : Individual line items inside an order
--           Resolves the M-to-M between orders and menu_items
--
-- Relationships:
--   MANY order_items → 1 order      (FK)
--   MANY order_items → 1 menu_item  (FK)
--
-- FIXES APPLIED:
--   - unit_price INT → DECIMAL(10,2) for correct money storage
--   - Added 'item_name' as a snapshot column (critical: if the
--     menu item name changes later, order history still shows
--     what the customer actually ordered — normalization is
--     intentionally relaxed here for data integrity)
--   - Added CHECK: quantity must be >= 1
--   - Added CHECK: unit_price must be > 0
-- ================================================================

USE fooddash;

CREATE TABLE order_items (
    id            INT            NOT NULL AUTO_INCREMENT           COMMENT 'Surrogate primary key',
    order_id      VARCHAR(30)    NOT NULL                          COMMENT 'Which order this line item belongs to',
    menu_item_id  INT            NOT NULL                          COMMENT 'Which menu item was ordered',
    item_name     VARCHAR(100)   NOT NULL                          COMMENT 'Snapshot of item name at time of order',
    quantity      INT            NOT NULL DEFAULT 1                COMMENT 'Number of units ordered',
    unit_price    DECIMAL(10,2)  NOT NULL                          COMMENT 'Price snapshot — locked at order time, never changes',

    -- Primary Key
    PRIMARY KEY (id),

    -- Business rules
    CONSTRAINT chk_order_items_qty   CHECK (quantity >= 1),
    CONSTRAINT chk_order_items_price CHECK (unit_price > 0),

    -- FK → orders.id  (cascade: remove line items if order deleted)
    CONSTRAINT fk_order_items_order
        FOREIGN KEY (order_id)
        REFERENCES orders (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    -- FK → menu_items.id  (RESTRICT: keep menu item if it appears in history)
    CONSTRAINT fk_order_items_menu_item
        FOREIGN KEY (menu_item_id)
        REFERENCES menu_items (id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,

    -- Fast order detail lookups (e.g. show receipt for one order)
    INDEX idx_order_items_order    (order_id),
    INDEX idx_order_items_menuitem (menu_item_id)

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci
  COMMENT='Line items (individual food products) inside each order';
