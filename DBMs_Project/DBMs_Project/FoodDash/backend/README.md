# FoodDash Backend API

A complete REST API backend for the FoodDash food delivery platform, built with **Python Flask** and **MySQL**.

---

## Project Structure

```
backend/
├── app.py                        ← Flask entry point
├── requirements.txt              ← Python dependencies
├── .env                          ← Your database credentials (edit this)
├── .env.example                  ← Template for .env
│
├── config/
│   └── db.py                     ← MySQL connection setup
│
├── controllers/                  ← Business logic (one file per table)
│   ├── users_controller.py
│   ├── restaurants_controller.py
│   ├── menu_items_controller.py
│   ├── orders_controller.py
│   ├── order_items_controller.py
│   ├── cart_controller.py
│   ├── delivery_controller.py
│   ├── payments_controller.py
│   └── tracking_controller.py
│
├── routes/                       ← URL endpoints (one file per table)
│   ├── users_routes.py
│   ├── restaurants_routes.py
│   ├── menu_items_routes.py
│   ├── orders_routes.py
│   ├── order_items_routes.py
│   ├── cart_routes.py
│   ├── delivery_routes.py
│   ├── payments_routes.py
│   └── tracking_routes.py
│
└── utils/
    ├── response.py               ← Standardised JSON response helpers
    └── validators.py             ← Input validation helpers
```

---

## Step 1 — Set Up the Database

1. Open **MySQL Workbench** or your MySQL client.
2. Run the SQL files **in order**:

```
FoodDash_sql/schema/01_create_database.sql
FoodDash_sql/schema/02_users.sql
FoodDash_sql/schema/03_restaurants.sql
FoodDash_sql/schema/04_menu_items.sql
FoodDash_sql/schema/05_orders.sql
FoodDash_sql/schema/06_order_items.sql
FoodDash_sql/schema/07_delivery_details.sql
FoodDash_sql/schema/08_cart_items.sql
FoodDash_sql/schema/09_payments.sql
FoodDash_sql/schema/10_order_tracking.sql
FoodDash_sql/views/01_views.sql
FoodDash_sql/procedures/01_stored_procedures.sql
FoodDash_sql/seed/01_seed_users_restaurants.sql
FoodDash_sql/seed/02_seed_menu_items.sql
FoodDash_sql/seed/03_seed_payments_demo_order.sql
```

---

## Step 2 — Configure Database Credentials

Edit the `.env` file in the `backend/` folder:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password_here
DB_NAME=fooddash
PORT=5000
```

---

## Step 3 — Install Dependencies

Open a terminal, navigate to the `backend/` folder, and run:

```bash
pip install -r requirements.txt
```

---

## Step 4 — Run the Server

```bash
python app.py
```

You should see:
```
 * Running on http://0.0.0.0:5000
 * Debug mode: on
```

Open your browser and visit: **http://127.0.0.1:5000**  
You will see a JSON response confirming the API is running.

---

## API Endpoints Reference

All responses follow this format:
```json
{ "success": true, "data": { ... } }
{ "success": false, "error": "message" }
```

### Users — `/api/users`
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/users` | Get all users |
| GET | `/api/users/<id>` | Get user by ID |
| POST | `/api/users` | Register new user |
| POST | `/api/users/login` | Login |
| PUT | `/api/users/<id>` | Update user |
| DELETE | `/api/users/<id>` | Delete user |

### Restaurants — `/api/restaurants`
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/restaurants` | Get all restaurants |
| GET | `/api/restaurants/active` | Get active restaurants only |
| GET | `/api/restaurants/<id>` | Get restaurant by ID |
| POST | `/api/restaurants` | Create restaurant |
| PUT | `/api/restaurants/<id>` | Update restaurant |
| DELETE | `/api/restaurants/<id>` | Delete restaurant |

### Menu Items — `/api/menu-items`
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/menu-items` | Get all menu items |
| GET | `/api/menu-items/<id>` | Get item by ID |
| GET | `/api/menu-items/restaurant/<id>` | Get menu for a restaurant |
| POST | `/api/menu-items` | Create menu item |
| PUT | `/api/menu-items/<id>` | Update menu item |
| DELETE | `/api/menu-items/<id>` | Delete menu item |

### Orders — `/api/orders`
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/orders` | Get all orders |
| GET | `/api/orders/<id>` | Get order by ID (e.g. FD-123) |
| GET | `/api/orders/user/<user_id>` | Get order history for a user |
| POST | `/api/orders` | Place a new order (uses stored procedure) |
| POST | `/api/orders/<id>/advance` | Advance order to next step |
| PUT | `/api/orders/<id>` | Update order status |
| DELETE | `/api/orders/<id>` | Delete order |

### Order Items — `/api/order-items`
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/order-items` | Get all order items |
| GET | `/api/order-items/<id>` | Get item by ID |
| GET | `/api/order-items/order/<order_id>` | Get items for one order |
| POST | `/api/order-items` | Create order item |
| PUT | `/api/order-items/<id>` | Update order item |
| DELETE | `/api/order-items/<id>` | Delete order item |

### Cart — `/api/cart`
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/cart` | Get all cart items (admin) |
| GET | `/api/cart/user/<user_id>` | Get cart for a user |
| GET | `/api/cart/<id>` | Get single cart item |
| POST | `/api/cart` | Add item to cart (uses stored procedure) |
| PUT | `/api/cart/<id>` | Update cart item quantity |
| DELETE | `/api/cart/<id>` | Remove item from cart |
| DELETE | `/api/cart/user/<user_id>/clear` | Clear entire cart |

### Delivery Details — `/api/delivery-details`
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/delivery-details` | Get all delivery details |
| GET | `/api/delivery-details/<id>` | Get by ID |
| GET | `/api/delivery-details/order/<order_id>` | Get by order |
| POST | `/api/delivery-details` | Create delivery details |
| PUT | `/api/delivery-details/<id>` | Update delivery details |
| DELETE | `/api/delivery-details/<id>` | Delete delivery details |

### Payment Methods — `/api/payment-methods`
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/payment-methods` | Get all payment methods |
| GET | `/api/payment-methods/<id>` | Get by ID |
| POST | `/api/payment-methods` | Create payment method |
| PUT | `/api/payment-methods/<id>` | Update payment method |
| DELETE | `/api/payment-methods/<id>` | Delete payment method |

### Payments — `/api/payments`
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/payments` | Get all payments |
| GET | `/api/payments/<id>` | Get payment by ID |
| GET | `/api/payments/order/<order_id>` | Get payment for an order |
| POST | `/api/payments` | Create payment |
| PUT | `/api/payments/<id>` | Update payment status |
| DELETE | `/api/payments/<id>` | Delete payment |

### Order Tracking — `/api/order-tracking`
| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/order-tracking` | Get all tracking entries |
| GET | `/api/order-tracking/<id>` | Get entry by ID |
| GET | `/api/order-tracking/order/<order_id>` | Get timeline for an order |
| POST | `/api/order-tracking` | Create tracking entry |
| PUT | `/api/order-tracking/<id>` | Update tracking entry |
| DELETE | `/api/order-tracking/<id>` | Delete tracking entry |

---

## Postman Testing Guide

### 1. Register a User
- **POST** `http://127.0.0.1:5000/api/users`
- Body (JSON):
```json
{
  "name": "Ali Hassan",
  "email": "ali@example.com",
  "password": "mypassword123"
}
```

### 2. Login
- **POST** `http://127.0.0.1:5000/api/users/login`
```json
{
  "email": "ali@example.com",
  "password": "mypassword123"
}
```

### 3. Get All Restaurants
- **GET** `http://127.0.0.1:5000/api/restaurants/active`

### 4. Get Menu for a Restaurant
- **GET** `http://127.0.0.1:5000/api/menu-items/restaurant/4`

### 5. Add Item to Cart
- **POST** `http://127.0.0.1:5000/api/cart`
```json
{
  "user_id": 1,
  "menu_item_id": 401,
  "restaurant_id": 4,
  "restaurant_name": "KFC",
  "quantity": 2,
  "unit_price": 650.00
}
```

### 6. Place an Order
- **POST** `http://127.0.0.1:5000/api/orders`
```json
{
  "user_id": 1,
  "restaurant_id": 4,
  "restaurant_name": "KFC",
  "total_amount": 1300.00,
  "payment_method_id": 1,
  "recipient_name": "Ali Hassan",
  "phone": "03001234567",
  "email": "ali@example.com",
  "address": "House 12, Street 5, Sector G-9",
  "city": "Islamabad",
  "postal_code": "44000",
  "notes": "Ring the bell"
}
```

### 7. Advance Order to Next Step
- **POST** `http://127.0.0.1:5000/api/orders/FD-1716900000000/advance`

### 8. Get Order Tracking Timeline
- **GET** `http://127.0.0.1:5000/api/order-tracking/order/FD-1716900000000`

---

## Common Errors

| Error | Cause | Fix |
|-------|-------|-----|
| `Database connection failed` | Wrong credentials in `.env` | Check DB_USER, DB_PASSWORD, DB_NAME |
| `1049 Unknown database` | Database not created | Run the schema SQL files first |
| `ModuleNotFoundError` | Dependencies not installed | Run `pip install -r requirements.txt` |
| `Address already in use` | Port 5000 is busy | Change PORT in `.env` to 5001 |
