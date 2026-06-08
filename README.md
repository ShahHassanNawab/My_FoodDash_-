# 🍔 FoodDash - Full Stack Food Delivery Platform

FoodDash is a complete full-stack food delivery web application built using **HTML, CSS, JavaScript, Python Flask, and MySQL**.

The project simulates a modern food ordering platform where users can browse restaurants, view menus, manage carts, place orders, make payments, and track deliveries in real time.


FoodDash is a full-stack food delivery web application developed as a **Database Management Systems (DBMS) Semester Project**. The system is designed to demonstrate the practical implementation of database concepts, including relational database design, normalization, stored procedures, views, foreign key constraints, and CRUD operations.

The project is built using **HTML, CSS, JavaScript, Python Flask, and MySQL**, providing a complete food ordering experience where users can browse restaurants, view menus, manage shopping carts, place orders, process payments, and track deliveries in real time.

The primary objective of this project is to integrate a modern web application with a well-structured MySQL database while applying core DBMS principles and full-stack development practices.

---

## 🚀 Features

### 👤 User Management

* User Registration
* User Login Authentication
* User Profile Management

### 🍽 Restaurant Management

* Browse Restaurants
* View Active Restaurants
* Restaurant Details

### 📋 Menu System

* View Restaurant Menus
* Menu Categories
* Food Item Details

### 🛒 Shopping Cart

* Add Items to Cart
* Update Quantity
* Remove Items
* Clear Cart
* Persistent Cart Support

### 📦 Order Management

* Place Orders
* Order History
* Order Status Updates
* Order Tracking Timeline

### 💳 Payment System

* Multiple Payment Methods
* Payment Records
* Payment Status Tracking

### 🚚 Delivery Tracking

* Delivery Information
* Order Progress Tracking
* Status Updates

### 🎨 Frontend Features

* Responsive Design
* Mobile Friendly Navigation
* Search Functionality
* Category Filtering
* Toast Notifications
* Smooth Scrolling
* Checkout Page
* Order Tracking UI

---

## 🛠 Technology Stack

### Frontend

* HTML5
* CSS3
* JavaScript (ES6)

### Backend

* Python
* Flask
* Flask-CORS
* python-dotenv

### Database

* MySQL

### Tools

* Git
* GitHub
* Postman
* VS Code

---

## 📂 Project Structure

```text
FoodDash/
│
├── frontend/
│   ├── index.html
│   ├── menu.html
│   ├── cart.html
│   ├── payment.html
│   ├── login.html
│   ├── register.html
│   ├── restaurants.html
│   ├── tracking.html
│   ├── style.css
│   └── script.js
│
├── backend/
│   ├── app.py
│   ├── controllers/
│   ├── routes/
│   ├── config/
│   ├── utils/
│   ├── requirements.txt
│   └── .env
│
└── FoodDash_sql/
    ├── schema/
    ├── views/
    ├── procedures/
    └── seed/
```

---

## ⚙️ Installation

### 1. Clone Repository

```bash
git clone https://github.com/your-username/FoodDash.git
cd FoodDash
```

---

### 2. Setup Database

Run SQL files in the following order:

```text
01_create_database.sql
02_users.sql
03_restaurants.sql
04_menu_items.sql
05_orders.sql
06_order_items.sql
07_delivery_details.sql
08_cart_items.sql
09_payments.sql
10_order_tracking.sql

01_views.sql
01_stored_procedures.sql

01_seed_users_restaurants.sql
02_seed_menu_items.sql
03_seed_payments_demo_order.sql
```

---

### 3. Configure Environment Variables

Create a `.env` file inside the backend folder:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=fooddash
PORT=5000
```

---

### 4. Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

---

### 5. Run Backend Server

```bash
python app.py
```

Backend API:

```text
http://127.0.0.1:5000
```

---

### 6. Run Frontend

Open:

```text
frontend/index.html
```

or use VS Code Live Server.

---

## 🔌 API Endpoints

| Module           | Endpoint                |
| ---------------- | ----------------------- |
| Users            | `/api/users`            |
| Restaurants      | `/api/restaurants`      |
| Menu Items       | `/api/menu-items`       |
| Cart             | `/api/cart`             |
| Orders           | `/api/orders`           |
| Order Items      | `/api/order-items`      |
| Payments         | `/api/payments`         |
| Payment Methods  | `/api/payment-methods`  |
| Delivery Details | `/api/delivery-details` |
| Order Tracking   | `/api/order-tracking`   |

---

## 📸 Screenshots

<h2 align="center">📸 FoodDash Application Screenshots</h2>

### 🏠 Home Page
Main landing page with featured restaurants, categories, and search functionality.

<p align="center">
  <img width="972" alt="Home Page" src="https://github.com/user-attachments/assets/2c66a51d-046b-4758-bb1d-3bd5de41a2c9">
</p>

### 🍔 Menu Page
Browse food items, categories, and add products to the cart.

<p align="center">
  <img width="1592" alt="Menu Page" src="https://github.com/user-attachments/assets/54ea2a74-c10a-48ec-bd36-b4ab17a8560f">
  <img width="1585" height="944" alt="image" src="https://github.com/user-attachments/assets/f21ce78b-12bd-435e-a999-08c9ab13083d" />

</p>

### 🛒 Shopping Cart
Manage cart items, quantities, and checkout details.

<p align="center">
  <img width="1608" alt="Cart Page" src="https://github.com/user-attachments/assets/89526669-e23b-4c00-b1b3-25d1e2a7f56b">
</p>

### 📦 Order Tracking
Track order progress from confirmation to delivery.

<p align="center">
  <img width="1556" alt="Order Tracking" src="https://github.com/user-attachments/assets/93dfcbe7-cf65-4656-a342-54311f9de706">
</p>

---

## 🧪 Testing

The API can be tested using:

* Postman
* Thunder Client
* Browser Requests
* Frontend Integration

---

## 🔒 Future Improvements

* JWT Authentication
* Admin Dashboard
* Real Payment Gateway Integration
* Google Maps Tracking
* Push Notifications
* Docker Deployment
* Cloud Hosting

---

## 👨‍💻 Author

**Shah Hassan Nawab**

BS Artificial Intelligence
Institute of Space Technology (IST), Islamabad

GitHub:
https://github.com/ShahHassanNawab

---

## 📄 License

This project is developed for educational and portfolio purposes.
