-- ================================================================
-- FoodDash — TABLE: restaurants
-- File    : 03_restaurants.sql
-- Purpose : All restaurants listed on the FoodDash platform
--
-- Relationships:
--   1 restaurant → MANY menu_items
--   1 restaurant → MANY orders
--
-- FIXES APPLIED:
--   - Column 'delivery_time' renamed → 'delivery_time_range'
--     (matches actual data like "25-35 min"; clearer intent)
--   - Added 'is_active' flag so restaurants can be hidden
--     without deleting their order history
--   - rating DECIMAL(2,1) → added CHECK constraint (0.0 to 5.0)
--   - Added 'created_at' for admin tracking
-- ================================================================

USE fooddash;

CREATE TABLE restaurants (
    id                 INT           NOT NULL AUTO_INCREMENT        COMMENT 'Surrogate primary key',
    name               VARCHAR(100)  NOT NULL                       COMMENT 'Restaurant display name e.g. KFC, Cheezious',
    cuisine            VARCHAR(100)  DEFAULT NULL                   COMMENT 'Food type e.g. Fried Chicken & More',
    rating             DECIMAL(2,1)  DEFAULT NULL                   COMMENT 'Star rating 0.0 – 5.0',
    delivery_time_range VARCHAR(20)  DEFAULT NULL                   COMMENT 'Estimated delivery window e.g. 25-35 min',
    tag                VARCHAR(50)   DEFAULT NULL                   COMMENT 'Promo badge e.g. Best Seller, Popular',
    image_url          TEXT          DEFAULT NULL                   COMMENT 'CDN or Unsplash image URL',
    is_active          TINYINT(1)    NOT NULL DEFAULT 1             COMMENT '1 = visible on platform, 0 = hidden',
    created_at         TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Row creation time',

    -- Primary Key
    PRIMARY KEY (id),

    -- Keep rating values realistic
    CONSTRAINT chk_restaurants_rating CHECK (rating IS NULL OR (rating >= 0.0 AND rating <= 5.0)),

    -- Fast filtering by cuisine type on the browse page
    INDEX idx_restaurants_cuisine  (cuisine),

    -- Fast filtering for active restaurants
    INDEX idx_restaurants_active   (is_active)

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_unicode_ci
  COMMENT='Restaurants available on the FoodDash platform';
