-- ================================================================
-- FoodDash — TABLE: order_tracking
-- File    : 10_order_tracking.sql
-- Purpose : Timeline log — one row inserted per status change
--           Gives full history: Confirmed → Preparing → Delivered
--
-- Relationships:
--   MANY order_tracking → 1 order  (FK)
--
-- FIXES APPLIED:
--   - Missing ENGINE, CHARSET, COLLATE, COMMENT — added
--   - Missing FK constraint — added
--   - step CHECK constraint added (must be 1 to 4)
--   - status_label CHECK constraint added for valid label values
--   - Index on order_id added for fast timeline queries
-- ================================================================

USE fooddash;

CREATE TABLE order_tracking (
    id           INT          NOT NULL AUTO_INCREMENT            COMMENT 'Surrogate primary key',
    order_id     VARCHAR(30)  NOT NULL                           COMMENT 'Which order this log entry belongs to',
    step         TINYINT      NOT NULL                           COMMENT '1=Confirmed 2=Preparing 3=Out for Delivery 4=Delivered',
    status_label VARCHAR(60)  NOT NULL                           COMMENT 'Human-readable step description',
    updated_at   TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'When this tracking step was recorded',

    PRIMARY KEY (id),

    -- Only steps 1 through 4 are valid
    CONSTRAINT chk_tracking_step CHECK (step BETWEEN 1 AND 4),

    -- Only the four defined status labels are allowed
    CONSTRAINT chk_tracking_label CHECK (
        status_label IN ('Order Confirmed', 'Preparing Food', 'Out for Delivery', 'Delivered')
    ),

    -- FK → orders.id  (cascade: remove tracking log if order deleted)
    CONSTRAINT fk_tracking_order
        FOREIGN KEY (order_id)
        REFERENCES orders (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    -- Fast timeline query: get all steps for one order, ordered by step
    INDEX idx_tracking_order (order_id)

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci
  COMMENT='Step-by-step delivery timeline for each order';
