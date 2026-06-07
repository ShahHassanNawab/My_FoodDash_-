# FoodDash Frontend

A complete food delivery web app frontend — HTML, CSS, JavaScript.
Designed to connect with the FoodDash Flask backend API.

---

## Features

- Responsive navbar with mobile hamburger menu
- Hero section with live search
- Category browsing (Pizza, Burgers, Biryani, Desserts, Drinks...)
- Food cards with Add to Cart
- Persistent cart using localStorage
- Cart page with quantity controls, remove, subtotal, tax, total
- Checkout / Payment page with form validation
- Login & Register pages with password toggle
- Restaurants listing with filter chips
- Order tracking page with animated progress steps
- Newsletter subscription
- Smooth scroll, scroll-to-top button
- Fade-in animations on scroll
- Toast notifications
- Backend API service layer (ready to connect)

---

## Folder Structure

```
frontend/
├── index.html          Homepage
├── menu.html           Full menu with search & category filter
├── cart.html           Shopping cart
├── payment.html        Checkout & payment
├── login.html          Login page
├── register.html       Register page
├── restaurants.html    Restaurant listing
├── tracking.html       Order tracking
├── style.css           All styles (Poppins font, CSS variables)
└── script.js           All JavaScript (cart, API layer, UI)
```

---

## How to Run Locally

### Option 1 — VS Code Live Server (Recommended)
1. Install the **Live Server** extension in VS Code
2. Right-click `index.html` → **Open with Live Server**
3. Browser opens at `http://127.0.0.1:5500`

### Option 2 — Direct File Open
1. Open File Explorer
2. Navigate to the `frontend/` folder
3. Double-click `index.html`

---

## How to Connect Backend

1. Start the Flask backend:
```
cd backend
python app.py
```
Server runs at `http://127.0.0.1:5000`

2. The frontend `script.js` has a built-in API service layer.
   The base URL is already set:
```javascript
const API = {
  BASE_URL: 'http://127.0.0.1:5000',
  ...
}
```

3. Call API functions from anywhere in your JS:
```javascript
// Login
const user = await API.login('email@test.com', 'password');

// Get restaurants
const restaurants = await API.getRestaurants();

// Place order
const order = await API.placeOrder({ user_id: 1, ... });
```

---

## API Endpoints Supported

| Feature | Method | Endpoint |
|---------|--------|----------|
| Login | POST | `/api/users/login` |
| Register | POST | `/api/users` |
| Get Restaurants | GET | `/api/restaurants/active` |
| Get Menu | GET | `/api/menu-items/restaurant/:id` |
| Add to Cart | POST | `/api/cart` |
| Get Cart | GET | `/api/cart/user/:id` |
| Place Order | POST | `/api/orders` |
| Track Order | GET | `/api/order-tracking/order/:id` |
| Payment Methods | GET | `/api/payment-methods` |

---

## Testing Cart Functionality

1. Open `menu.html`
2. Click **+ Add** on any food item
3. Toast notification appears: "🛒 Item added to cart!"
4. Cart badge counter updates in navbar
5. Open `cart.html` to see items, change quantities, remove items
6. Click **Proceed to Checkout** → goes to `payment.html`

---

## Testing Authentication

1. Open `register.html` → fill form → submit
2. Open `login.html` → enter credentials → submit
3. Both redirect to `index.html` on success

---

## Common Issues & Fixes

| Issue | Fix |
|-------|-----|
| Cart not showing items | Make sure JavaScript is enabled in browser |
| Images not loading | Check internet connection (images are from Unsplash CDN) |
| Backend API errors | Make sure Flask server is running on port 5000 |
| CORS error | Flask-CORS is already enabled in the backend |
| Styles not loading | Make sure `style.css` is in the same folder as HTML files |

---

## Browser Support

Chrome, Firefox, Edge, Safari — all modern browsers supported.
