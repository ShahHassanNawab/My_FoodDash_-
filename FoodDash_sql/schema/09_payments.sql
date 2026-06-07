-- ================================================================
-- FoodDash — TABLES: payment_methods, payments
-- File    : 09_payments.sql
-- Purpose : Lookup table for payment options + payment records
--
-- Relationships:
--   payments → orders          (FK)
--   payments → payment_methods (FK)
--
-- FIXES APPLIED:
--   - Both tables were missing ENGINE, CHARSET, COLLATE, COMMENT
--     (always set these explicitly for InnoDB / utf8mb4)
--   - payments: amount INT → DECIMAL(10,2) for correct money math
--   - payments: added CHECK for valid status values
--   - payments: added INDEX on order_id for fast lookups
--   - payments: added INDEX on payment_method_id
--   - Both tables now have FK constraints (were missing in original)
--   - payment_methods: added UNIQUE KEY on label to prevent
--     duplicate payment method names
-- ================================================================

USE fooddash;

-- ----------------------------------------------------------------
-- TABLE: payment_methods
-- Lookup table — the four payment options shown at checkout
-- ----------------------------------------------------------------
CREATE TABLE payment_methods (
    id    INT         NOT NULL AUTO_INCREMENT  COMMENT 'Surrogate primary key',
    label VARCHAR(80) NOT NULL                 COMMENT 'Human-readable name e.g. Cash on Delivery',
    type  VARCHAR(40) NOT NULL                 COMMENT 'Category: cash | card | mobile_wallet',

    PRIMARY KEY (id),

    -- Prevent duplicate method names
    UNIQUE KEY uq_payment_methods_label (label),

    -- Fast filtering by payment category
    INDEX idx_payment_methods_type (type)

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci
  COMMENT='Available payment options (lookup table)';


-- ----------------------------------------------------------------
-- TABLE: payments
-- One payment record per order
-- ----------------------------------------------------------------
CREATE TABLE payments (
    id                INT            NOT NULL AUTO_INCREMENT           COMMENT 'Surrogate primary key',
    order_id          VARCHAR(30)    NOT NULL                          COMMENT 'Which order this payment is for',
    payment_method_id INT            NOT NULL                          COMMENT 'Payment type used',
    amount            DECIMAL(10,2)  NOT NULL                          COMMENT 'Amount paid in PKR',
    status            VARCHAR(20)    NOT NULL DEFAULT 'pending'        COMMENT 'pending | completed | failed | refunded',
    paid_at           TIMESTAMP      NULL                              COMMENT 'NULL until payment is confirmed/completed',

    PRIMARY KEY (id),

    -- One payment record per order (enforces 1-to-1)
    UNIQUE KEY uq_payments_order (order_id),

    -- Only valid status values allowed
    CONSTRAINT chk_payments_status CHECK (
        status IN ('pending', 'completed', 'failed', 'refunded')
    ),

    -- Amount must be positive
    CONSTRAINT chk_payments_amount CHECK (amount > 0),

    -- FK → orders.id  (cascade: remove payment if order deleted)
    CONSTRAINT fk_payments_order
        FOREIGN KEY (order_id)
        REFERENCES orders (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    -- FK → payment_methods.id  (RESTRICT: keep method rows)
    CONSTRAINT fk_payments_method
        FOREIGN KEY (payment_method_id)
        REFERENCES payment_methods (id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,

    -- Fast payment lookup per order
    INDEX idx_payments_order  (order_id),
    INDEX idx_payments_method (payment_method_id)

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci
  COMMENT='Payment record for each order';
