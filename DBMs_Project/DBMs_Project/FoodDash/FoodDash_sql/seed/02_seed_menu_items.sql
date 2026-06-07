-- ================================================================
-- FoodDash — Seed Data: Menu Items (29 items across 6 restaurants)
-- File    : 02_seed_menu_items.sql
--
-- FIXES APPLIED:
--   - price values all use DECIMAL format (e.g. 550.00 not 550)
--   - IDs 101-605 match the JavaScript frontend file exactly
-- ================================================================

USE fooddash;

INSERT INTO menu_items
    (id, restaurant_id, name, price, description, image_url)
VALUES

-- -------------------------------------------------------
-- Restaurant 1: Green Burger (4 items)
-- -------------------------------------------------------
(101, 1, 'Organic Beef Burger', 550.00,
 '100% organic beef patty with fresh greens',
 'https://images.unsplash.com/photo-1550317138-10000687a72b?q=80&w=800'),

(102, 1, 'Double Cheese Burger', 750.00,
 'Two beef patties with melted cheddar',
 'https://images.unsplash.com/photo-1586190848861-99aa4a171e90?q=80&w=800'),

(103, 1, 'Crispy French Fries', 250.00,
 'Golden crispy fries with seasoning',
 'https://images.unsplash.com/photo-1541592106381-b31e9677c0e5?q=80&w=800'),

(104, 1, 'Mushroom Swiss Burger', 699.00,
 'Beef burger with sautéed mushrooms & Swiss cheese',
 'https://images.unsplash.com/photo-1596956470007-2bf6095e7e16?q=80&w=800'),

-- -------------------------------------------------------
-- Restaurant 2: Pizza Garden (4 items)
-- -------------------------------------------------------
(201, 2, 'Pepperoni Pizza', 1299.00,
 'Classic pepperoni with mozzarella',
 'https://images.unsplash.com/photo-1628840042765-356cda07504e?q=80&w=800'),

(202, 2, 'Cheese Blast Pizza', 1099.00,
 'Four cheese blend on a golden crust',
 'https://images.unsplash.com/photo-1574071318508-1cdbab80d002?q=80&w=800'),

(203, 2, 'Garlic Bread', 350.00,
 'Toasted garlic bread with herb butter',
 'https://images.unsplash.com/photo-1573140401552-3fab0b24306f?q=80&w=800'),

(204, 2, 'BBQ Chicken Pizza', 1399.00,
 'Grilled chicken, BBQ sauce & red onions',
 'https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?q=80&w=800'),

-- -------------------------------------------------------
-- Restaurant 3: Healthy Bowl (4 items)
-- -------------------------------------------------------
(301, 3, 'Garden Salad Bowl', 499.00,
 'Fresh greens, cherry tomatoes & vinaigrette',
 'https://images.unsplash.com/photo-1512621776951-a57141f2eefd?q=80&w=800'),

(302, 3, 'Grilled Chicken Bowl', 850.00,
 'Grilled chicken over quinoa with avocado',
 'https://images.unsplash.com/photo-1546069901-ba9599a7e63c?q=80&w=800'),

(303, 3, 'Tropical Fruit Bowl', 550.00,
 'Seasonal fruits with honey drizzle',
 'https://images.unsplash.com/photo-1490474418585-ba9bad8fd0ea?q=80&w=800'),

(304, 3, 'Protein Power Bowl', 950.00,
 'Eggs, chickpeas, spinach & tahini',
 'https://images.unsplash.com/photo-1476224203421-9ac39bcb3327?q=80&w=800'),

-- -------------------------------------------------------
-- Restaurant 4: KFC (5 items)
-- -------------------------------------------------------
(401, 4, 'Zinger Burger', 650.00,
 'Crispy spicy chicken fillet in a sesame bun',
 'https://images.unsplash.com/photo-1562967914-608f82629710?q=80&w=800'),

(402, 4, 'Hot Wings (6pc)', 799.00,
 'Signature spicy crispy chicken wings',
 'https://images.unsplash.com/photo-1527477396000-e27163b481c2?q=80&w=800'),

(403, 4, 'Bucket Fried Chicken (8pc)', 1899.00,
 'Original recipe fried chicken pieces',
 'https://images.unsplash.com/photo-1626645738196-c2a7c87a8f58?q=80&w=800'),

(404, 4, 'Coleslaw + Fries Combo', 450.00,
 'Creamy coleslaw with crispy fries',
 'https://images.unsplash.com/photo-1541592106381-b31e9677c0e5?q=80&w=800'),

(405, 4, 'Pepsi 500ml', 150.00,
 'Ice cold Pepsi',
 'https://images.unsplash.com/photo-1553456558-aff63285bdd1?q=80&w=800'),

-- -------------------------------------------------------
-- Restaurant 5: McDonald's (6 items)
-- -------------------------------------------------------
(501, 5, 'Big Mac', 799.00,
 'Double beef, special sauce, lettuce & cheese',
 'https://images.unsplash.com/photo-1606755456951-e4f50aedfba4?q=80&w=800'),

(502, 5, 'McSpicy Burger', 699.00,
 'Spicy crispy chicken in a toasted bun',
 'https://images.unsplash.com/photo-1550317138-10000687a72b?q=80&w=800'),

(503, 5, 'Chicken McNuggets (9pc)', 849.00,
 'Golden nuggets with dipping sauce',
 'https://images.unsplash.com/photo-1569050467447-ce54b3bbc37d?q=80&w=800'),

(504, 5, 'Large Fries', 299.00,
 'World-famous crispy golden fries',
 'https://images.unsplash.com/photo-1576107232684-1279f390859f?q=80&w=800'),

(505, 5, 'McFlurry Oreo', 399.00,
 'Creamy soft serve with Oreo cookie pieces',
 'https://images.unsplash.com/photo-1563805042-7684c019e1cb?q=80&w=800'),

(506, 5, 'Coke Medium', 149.00,
 'Chilled Coca-Cola',
 'https://images.unsplash.com/photo-1581636625402-29b2a704ef13?q=80&w=800'),

-- -------------------------------------------------------
-- Restaurant 6: Cheezious (5 items)
-- -------------------------------------------------------
(601, 6, 'Cheezious Smash Burger', 699.00,
 'Smashed beef patty with special Cheezious sauce',
 'https://images.unsplash.com/photo-1630384060421-cb20d0e0649d?q=80&w=800'),

(602, 6, 'Crispy Chicken Burger', 599.00,
 'Juicy crispy fried chicken fillet',
 'https://images.unsplash.com/photo-1562967914-608f82629710?q=80&w=800'),

(603, 6, 'Loaded Fries', 499.00,
 'Fries topped with cheese sauce & jalapeños',
 'https://images.unsplash.com/photo-1576107232684-1279f390859f?q=80&w=800'),

(604, 6, 'Fried Chicken Strips (4pc)', 749.00,
 'Marinated crispy chicken tenders',
 'https://images.unsplash.com/photo-1527477396000-e27163b481c2?q=80&w=800'),

(605, 6, 'Chicken Shawarma', 449.00,
 'Spiced chicken wrap with garlic mayo',
 'https://images.unsplash.com/photo-1529006557810-274b9b2fc783?q=80&w=800');
