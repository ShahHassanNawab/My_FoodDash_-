-- ================================================================
-- FoodDash — TABLE: users
-- File    : 02_users.sql
-- Purpose : Stores registered customer accounts
--
-- FIXES APPLIED:
--   - Renamed column 'password' → 'password_hash' (more accurate
--     name; also avoids conflict with the MySQL reserved keyword)
--   - Added 'updated_at' timestamp for audit tracking
--   - Duplicate index removed (email already covered by UNIQUE KEY)
-- ================================================================

USE fooddash;

CREATE TABLE users (
    id            INT           NOT NULL AUTO_INCREMENT           COMMENT 'Surrogate primary key',
    name          VARCHAR(60)   NOT NULL                          COMMENT 'Full name of the customer',
    email         VARCHAR(100)  NOT NULL                          COMMENT 'Login identifier — must be unique',
    password_hash VARCHAR(255)  NOT NULL                          COMMENT 'bcrypt hash — NEVER store plain text passwords',
    created_at    TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Account creation time',
    updated_at    TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP
                                ON UPDATE CURRENT_TIMESTAMP       COMMENT 'Last profile update time',

    -- Primary Key
    PRIMARY KEY (id),

    -- No two accounts can share the same email address
    UNIQUE KEY uq_users_email (email)

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci
  COMMENT='Registered customer accounts';
