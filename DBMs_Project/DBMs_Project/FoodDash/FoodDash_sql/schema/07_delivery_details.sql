-- ================================================================
-- FoodDash — TABLE: delivery_details
-- File    : 07_delivery_details.sql
-- Purpose : Checkout form data — one record per order (1-to-1)
--
-- Relationships:
--   1 delivery_details ↔ 1 order  (FK + UNIQUE enforces 1-to-1)
--
-- FIXES APPLIED:
--   - DUPLICATE FILE REMOVED: original project had two files
--     (06_Delivery Detail.sql AND 08_Delivery_Detail.sql) both
--     creating the same table. Only one correct version kept.
--   - Column 'full_name' renamed → 'recipient_name' (consistent
--     with seed data and stored procedures)
--   - phone VARCHAR(15) → VARCHAR(20) to handle international
--     formats and country codes
--   - address VARCHAR(120) → TEXT (addresses can be long)
--   - city VARCHAR(50) → VARCHAR(80) for longer city names
--   - postal_code VARCHAR(10) → VARCHAR(15) for international codes
--   - Added ENGINE, CHARSET, COLLATE, and COMMENT (were missing
--     in file 08 — always set these explicitly)
--   - Added FK constraint (was missing in file 08)
-- ================================================================

USE fooddash;

CREATE TABLE delivery_details (
    id             INT          NOT NULL AUTO_INCREMENT           COMMENT 'Surrogate primary key',
    order_id       VARCHAR(30)  NOT NULL                          COMMENT 'Linked order — UNIQUE enforces strict 1-to-1',
    recipient_name VARCHAR(100) NOT NULL                          COMMENT 'Name of the person receiving the delivery',
    phone          VARCHAR(20)  NOT NULL                          COMMENT 'Contact phone number',
    email          VARCHAR(150) DEFAULT NULL                      COMMENT 'Optional contact email',
    address        TEXT         NOT NULL                          COMMENT 'Full street address',
    city           VARCHAR(80)  NOT NULL                          COMMENT 'Delivery city',
    postal_code    VARCHAR(15)  NOT NULL                          COMMENT 'Postal / ZIP code',
    notes          TEXT         DEFAULT NULL                      COMMENT 'Special instructions, landmarks, or allergy notes',

    -- Primary Key
    PRIMARY KEY (id),

    -- UNIQUE on order_id enforces the strict 1-to-1 with orders
    UNIQUE KEY uq_delivery_order (order_id),

    -- FK → orders.id  (cascade: remove delivery record if order deleted)
    CONSTRAINT fk_delivery_details_order
        FOREIGN KEY (order_id)
        REFERENCES orders (id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,

    -- Index for city-based analytics / reporting
    INDEX idx_delivery_city (city)

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci
  COMMENT='Delivery address and contact info captured at checkout';
