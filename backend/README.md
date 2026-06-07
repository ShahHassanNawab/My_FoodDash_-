<div align="center">

# 🍔 FoodDash — Backend API

**A production-ready REST API for a full-stack food delivery platform**

Built with **Python Flask** · **MySQL 8.0** · **bcrypt** · **Stored Procedures**

---

[![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0.3-black?style=flat-square&logo=flask)](https://flask.palletsprojects.com)
[![MySQL](https://img.shields.io/badge/MySQL-8.0-orange?style=flat-square&logo=mysql)](https://mysql.com)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Database Schema](#-database-schema)
- [Quick Start](#-quick-start)
- [Environment Configuration](#-environment-configuration)
- [API Reference](#-api-reference)
- [Postman Testing Guide](#-postman-testing-guide)
- [Useful SQL Queries](#-useful-sql-queries)
- [Troubleshooting](#-troubleshooting)

---

## 🌟 Overview

FoodDash is a complete food delivery system backend that supports:

- **User authentication** with bcrypt password hashing
- **Restaurant and menu management** with full CRUD
- **Persistent shopping cart** per user
- **Order placement** via MySQL stored procedures (atomic transactions)
- **Real-time order tracking** with step-by-step status updates
- **Payment processing** with multiple payment method support
- **Delivery details** management per order

All API responses follow a consistent JSON envelope:

```json
{ "success": true,  "data": { ... } }
{ "success": false, "error": "description" }
```

---

## 🛠 Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.10+ |
| Framework | Flask 3.0.3 |
| Database | MySQL 8.0 |
| ORM / DB Driver | mysql-connector-python |
| Password Hashing | bcrypt |
| CORS | Flask-CORS |
| Config | python-dotenv |

---

## 📁 Project Structure

```
FoodDash/
│
├── START_BACKEND.bat               ← Double-click to start the API server
├── START_FRONTEND.bat              ← Double-click to open the website
│
├── backend/
│   ├── app.py                      ← Flask application entry point
│   ├── requirements.txt            ← Python package dependencies
│   ├── .env                        ← Database credentials (edit this)
│   ├── .env.example                ← Template for .env
│   │
│   ├── config/
│   │   └── db.py                   ← MySQL connection factory
│   │
│   ├── controllers/                ← Business logic layer
│   │   ├── users_controller.py
│   │   ├── restaurants_controller.py
│   │   ├── menu_items_controller.py
│   │   ├── orders_controller.py
│   │   ├── order_items_controller.py
│   │   ├── cart_controller.py
│   │   ├── delivery_controller.py
│   │   ├── payments_controller.py
│   │   └── tracking_controller.py
│   │
│   ├── routes/                     ← URL routing layer
│   │   ├── users_routes.py
│   │   ├── restaurants_routes.py
│   │   ├── menu_items_routes.py
│   │   ├── orders_routes.py
│   │   ├── order_items_routes.py
│   │   ├── cart_routes.py
│   │   ├── delivery_routes.py
│   │   ├── payments_routes.py
│   │   └── tracking_routes.py
│   │
│   └── utils/
│       ├── response.py             ← Standardised JSON response helpers
│       └── validators.py           ← Input validation helpers
│
├── Frontend/
│   └── fooddash-frontend/          ← All HTML, CSS, JavaScript files
│       ├── index.html
│       ├── menu.html
│       ├── cart.html
│       ├── payment.html
│       ├── login.html
│       ├── register.html
│       ├── restaurants.html
│       ├── tracking.html
│       ├── style.css
│       └── script.js
│
└── FoodDash_sql/
    ├── schema/                     ← Table definitions (run first)
    ├── views/                      ← Database views
    ├── procedures/                 ← Stored procedures
    ├── seed/                       ← Demo data
    └── queries/                    ← Useful SELECT queries
```

---

## 🗄 Database Schema

The database contains **11 tables** with full relational integrity:

```
users
  └─ orders ──────────────────┬─ order_items → menu_items
       │                      ├─ delivery_details
       │                      ├─ payments → payment_methods
       └─ order_tracking      └─ cart_items → restaurants
```

| Table | Purpose |
|-------|---------|
| `users` | Registered customer accounts |
| `restaurants` | Restaurant listings |
| `menu_items` | Food items per restaurant |
| `orders` | Customer order sessions |
| `order_items` | Line items inside each order |
| `delivery_details` | Delivery address per order |
| `cart_items` | Persistent shopping cart |
| `payment_methods` | Payment option lookup |
| `payments` | Payment record per order |
| `order_tracking` | Step-by-step delivery timeline |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- MySQL 8.0 running locally
- MySQL Workbench (recommended)

### 1 — Set Up the Database

Open **MySQL Workbench** and run these files **in exact order**:

```
schema/01_create_database.sql
schema/02_users.sql
schema/03_restaurants.sql
schema/04_menu_items.sql
schema/05_orders.sql
schema/06_order_items.sql
schema/07_delivery_details.sql
schema/08_cart_items.sql
schema/09_payments.sql
schema/10_order_tracking.sql
views/01_views.sql
procedures/01_stored_procedures.sql
seed/01_seed_users_restaurants.sql
seed/02_seed_menu_items.sql
seed/03_seed_payments_demo_order.sql
```

Verify setup:
```sql
USE fooddash;
SHOW TABLES;  -- Should return 11 tables
```

### 2 — Configure Environment

Edit `backend/.env`:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=fooddash
PORT=5000
```

### 3 — Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 4 — Start the Server

**Option A — Double-click (recommended):**
```
START_BACKEND.bat
```

**Option B — Command line:**
```bash
cd backend
python app.py
```

### 5 — Verify

Open your browser at:
```
http://127.0.0.1:5000/
```

Expected response:
```json
{
  "success": true,
  "message": "FoodDash API is running",
  "version": "1.0.0"
}
```

---

## ⚙️ Environment Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `DB_HOST` | `localhost` | MySQL host address |
| `DB_PORT` | `3306` | MySQL port |
| `DB_USER` | `root` | MySQL username |
| `DB_PASSWORD` | _(empty)_ | MySQL password |
| `DB_NAME` | `fooddash` | Database name |
| `PORT` | `5000` | Flask server port |

---

## 📡 API Reference

Base URL: `http://127.0.0.1:5000`

### Authentication — `/api/users`

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/users` | Register a new user |
| `POST` | `/api/users/login` | Login and get user data |
| `GET` | `/api/users` | Get all users |
| `GET` | `/api/users/:id` | Get user by ID |
| `PUT` | `/api/users/:id` | Update user profile |
| `DELETE` | `/api/users/:id` | Delete user account |

### Restaurants — `/api/restaurants`

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/restaurants` | Get all restaurants |
| `GET` | `/api/restaurants/active` | Get active restaurants only |
| `GET` | `/api/restaurants/:id` | Get restaurant by ID |
| `POST` | `/api/restaurants` | Create restaurant |
| `PUT` | `/api/restaurants/:id` | Update restaurant |
| `DELETE` | `/api/restaurants/:id` | Delete restaurant |

### Menu Items — `/api/menu-items`

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/menu-items` | Get all menu items |
| `GET` | `/api/menu-items/:id` | Get item by ID |
| `GET` | `/api/menu-items/restaurant/:id` | Get full menu for a restaurant |
| `POST` | `/api/menu-items` | Create menu item |
| `PUT` | `/api/menu-items/:id` | Update menu item |
| `DELETE` | `/api/menu-items/:id` | Delete menu item |

### Orders — `/api/orders`

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/orders` | Get all orders |
| `GET` | `/api/orders/:id` | Get order by ID (`FD-xxxxx`) |
| `GET` | `/api/orders/user/:user_id` | Get order history for a user |
| `POST` | `/api/orders` | Place a new order _(stored procedure)_ |
| `POST` | `/api/orders/:id/advance` | Advance order to next delivery step |
| `PUT` | `/api/orders/:id` | Manually update order status |
| `DELETE` | `/api/orders/:id` | Delete an order |

### Cart — `/api/cart`

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/cart/user/:user_id` | Get cart for a user |
| `POST` | `/api/cart` | Add item to cart _(stored procedure)_ |
| `PUT` | `/api/cart/:id` | Update item quantity |
| `DELETE` | `/api/cart/:id` | Remove a cart item |
| `DELETE` | `/api/cart/user/:user_id/clear` | Clear entire cart |

### Payments — `/api/payments`

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/payment-methods` | Get available payment methods |
| `GET` | `/api/payments/order/:order_id` | Get payment for an order |
| `PUT` | `/api/payments/:id` | Update payment status |

### Order Tracking — `/api/order-tracking`

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/order-tracking/order/:order_id` | Get full tracking timeline |
| `POST` | `/api/orders/:id/advance` | Advance to next step |

### Delivery Details — `/api/delivery-details`

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/delivery-details/order/:order_id` | Get delivery info for an order |
| `PUT` | `/api/delivery-details/:id` | Update delivery info |

---

## 🧪 Postman Testing Guide

### Register a User
```http
POST http://127.0.0.1:5000/api/users
Content-Type: application/json

{
  "name": "Ali Hassan",
  "email": "ali@example.com",
  "password": "mypassword123"
}
```

### Login
```http
POST http://127.0.0.1:5000/api/users/login
Content-Type: application/json

{
  "email": "ali@example.com",
  "password": "mypassword123"
}
```

### Get Restaurant Menu
```http
GET http://127.0.0.1:5000/api/menu-items/restaurant/4
```

### Add Item to Cart
```http
POST http://127.0.0.1:5000/api/cart
Content-Type: application/json

{
  "user_id": 1,
  "menu_item_id": 401,
  "restaurant_id": 4,
  "restaurant_name": "KFC",
  "quantity": 2,
  "unit_price": 650.00
}
```

### Place an Order
```http
POST http://127.0.0.1:5000/api/orders
Content-Type: application/json

{
  "user_id": 1,
  "restaurant_id": 4,
  "restaurant_name": "KFC",
  "total_amount": 1300.00,
  "payment_method_id": 1,
  "recipient_name": "Ali Hassan",
  "phone": "03001234567",
  "email": "ali@example.com",
  "address": "House 12, Street 5, G-9",
  "city": "Islamabad",
  "postal_code": "44000",
  "notes": "Ring the bell"
}
```

### Advance Order Status
```http
POST http://127.0.0.1:5000/api/orders/FD-1716900000000/advance
```

### Get Order Tracking
```http
GET http://127.0.0.1:5000/api/order-tracking/order/FD-1716900000000
```

---

## 🔍 Useful SQL Queries

### Complete Order Report
```sql
SELECT
    u.id              AS person_id,
    u.name            AS person_name,
    o.id              AS order_id,
    oi.item_name      AS order_item,
    oi.quantity       AS qty,
    oi.unit_price     AS item_price,
    o.restaurant_name AS restaurant,
    o.placed_at       AS order_time,
    pm.label          AS payment_method,
    p.amount          AS amount_paid,
    p.status          AS payment_status
FROM users u
JOIN orders          o  ON o.user_id          = u.id
JOIN order_items     oi ON oi.order_id         = o.id
JOIN payments        p  ON p.order_id          = o.id
JOIN payment_methods pm ON pm.id              = p.payment_method_id
ORDER BY o.placed_at DESC;
```

### Revenue by Restaurant
```sql
SELECT
    restaurant_name,
    COUNT(id)          AS total_orders,
    SUM(total_amount)  AS revenue_pkr
FROM orders
GROUP BY restaurant_name
ORDER BY revenue_pkr DESC;
```

### Top Selling Items
```sql
SELECT
    item_name,
    SUM(quantity)                  AS units_sold,
    SUM(unit_price * quantity)     AS revenue_pkr
FROM order_items
GROUP BY item_name
ORDER BY units_sold DESC;
```

---

## 🔧 Troubleshooting

| Error | Cause | Solution |
|-------|-------|----------|
| `Access denied for user 'root'` | Wrong password in `.env` | Update `DB_PASSWORD` in `.env` |
| `Unknown database 'fooddash'` | Schema not created | Run all SQL schema files in order |
| `ModuleNotFoundError` | Missing packages | Run `pip install -r requirements.txt` |
| `Address already in use` | Port 5000 occupied | Change `PORT=5001` in `.env` |
| `Can't connect to MySQL server` | MySQL service stopped | Start MySQL80 from Windows Services |
| `Order placement failed` | Cart is empty in DB | Ensure cart items are synced before placing order |

---

## 📊 Database Views

The system includes four pre-built views for common queries:

| View | Description |
|------|-------------|
| `v_full_menu` | Complete menu with restaurant names |
| `v_order_dashboard` | Admin dashboard — all orders with details |
| `v_cart_summary` | Cart totals per user |
| `v_restaurant_revenue` | Revenue report per restaurant |

```sql
-- Example usage
SELECT * FROM v_order_dashboard ORDER BY placed_at DESC;
SELECT * FROM v_restaurant_revenue;
SELECT * FROM v_cart_summary WHERE user_id = 1;
```

---

## ⚡ Stored Procedures

| Procedure | Description |
|-----------|-------------|
| `place_order(...)` | Atomic order creation — cart → order → delivery → payment → tracking |
| `advance_order(order_id)` | Move order to next delivery step |
| `add_to_cart(...)` | Upsert cart item (insert or update quantity) |
| `get_user_orders(user_id)` | Full order history for a user |

---

<div align="center">

**FoodDash** — University DBMS Project · 2nd Semester

Built with Python Flask + MySQL

</div>
