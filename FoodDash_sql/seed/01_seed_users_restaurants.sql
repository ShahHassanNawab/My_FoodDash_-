-- ================================================================
-- FoodDash — Seed Data: Users & Restaurants
-- File    : 01_seed_users_restaurants.sql
--
-- FIXES APPLIED:
--   - INSERT into users now uses 'password_hash' (correct column name)
--   - INSERT into restaurants now uses 'delivery_time_range'
--     (correct column name — was 'delivery_time' in original)
--   - Rating values changed from string '4.7' → numeric 4.7
--     (were inserted as strings; column type is DECIMAL)
-- ================================================================

USE fooddash;

-- ----------------------------------------------------------------
-- Seed: One demo user
-- Password shown here is for demo only — in production use
-- bcrypt hashing in your PHP/Node backend before storing
-- ----------------------------------------------------------------
INSERT INTO users (id, name, email, password_hash) VALUES
(1,
 'Alex Demo',
 'alex@food.com',
 '$2b$10$demoHashForTestingOnly.ReplaceThisWithBcryptInBackend');


-- ----------------------------------------------------------------
-- Seed: 6 restaurants (IDs match the JavaScript frontend file)
-- ----------------------------------------------------------------
INSERT INTO restaurants
    (id, name, cuisine, rating, delivery_time_range, tag, image_url)
VALUES

(1,
 'Green Burger',
 'Organic Burgers',
 4.7,
 '25-35 min',
 'Best Seller',
 'https://images.unsplash.com/photo-1568901346375-23c9450c58cd?q=80&w=1000'),

(2,
 'Pizza Garden',
 'Italian Pizza',
 4.5,
 '30-45 min',
 'Top Rated',
 'https://images.unsplash.com/photo-1513104890138-7c749659a591?q=80&w=1000'),

(3,
 'Healthy Bowl',
 'Fresh Healthy Food',
 4.8,
 '20-30 min',
 'Healthy',
 'https://images.unsplash.com/photo-1512621776951-a57141f2eefd?q=80&w=1000'),

(4,
 'KFC',
 'Fried Chicken & More',
 4.6,
 '25-40 min',
 'Popular',
 'https://images.unsplash.com/photo-1562967914-608f82629710?q=80&w=1000'),

(5,
 'McDonald''s',
 'Burgers, Fries & Drinks',
 4.4,
 '20-35 min',
 'Fast Delivery',
 'https://images.unsplash.com/photo-1606755456951-e4f50aedfba4?q=80&w=1000'),

(6,
 'Cheezious',
 'Burgers & Fried Chicken',
 4.5,
 '25-40 min',
 'Local Favorite',
 'https://images.unsplash.com/photo-1630384060421-cb20d0e0649d?q=80&w=1000');
