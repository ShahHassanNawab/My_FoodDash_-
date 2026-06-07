/* =============================================
   FoodDash | Premium Food Ordering Platform
   script.js — Fully Integrated with Flask Backend
   
   Phase 1–8 Integration:
   - Real login/register via POST /api/users & /api/users/login
   - Real restaurants via GET /api/restaurants/active
   - Real menus via GET /api/menu-items/restaurant/:id
   - Real cart via POST /api/cart (add_to_cart stored procedure)
   - Real order placement via POST /api/orders (place_order SP)
   - Real order history via GET /api/orders/user/:id (get_user_orders SP)
   - Real tracking via GET /api/order-tracking/order/:id
   - Real payment methods via GET /api/payment-methods
   - Full demo/offline fallback when backend is unreachable
============================================= */

/* =========================
   BACKEND BASE URL
   Change this to your deployed Render URL in production.
   e.g. 'https://fooddash-api.onrender.com'
========================= */
const API_BASE = 'http://127.0.0.1:5000';

/* =========================
   APP STATE
========================= */
let currentUser     = null;
let cart            = [];
let currentRestaurant = null;
let activeOrder     = null;
let orderHistory    = [];
let currentView     = 'auth';

// Cached API data — avoids redundant fetches
let cachedRestaurants    = null;
let cachedMenuItems      = {};   // { restaurantId: [...items] }
let cachedPaymentMethods = null;

/* =========================
   STATIC FALLBACK DATA
   Used when backend is unreachable (GitHub Pages demo mode).
   IDs match the database seed exactly.
========================= */
const FALLBACK_RESTAURANTS = [
    { id: 1, name: "Green Burger",  cuisine: "Organic Burgers",        rating: "4.7", delivery_time_range: "25-35 min", tag: "Best Seller",    image_url: "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?q=80&w=1000" },
    { id: 2, name: "Pizza Garden",  cuisine: "Italian Pizza",           rating: "4.5", delivery_time_range: "30-45 min", tag: "Top Rated",      image_url: "https://images.unsplash.com/photo-1513104890138-7c749659a591?q=80&w=1000" },
    { id: 3, name: "Healthy Bowl",  cuisine: "Fresh Healthy Food",      rating: "4.8", delivery_time_range: "20-30 min", tag: "Healthy",        image_url: "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?q=80&w=1000" },
    { id: 4, name: "KFC",           cuisine: "Fried Chicken & More",    rating: "4.6", delivery_time_range: "25-40 min", tag: "Popular",        image_url: "https://images.unsplash.com/photo-1562967914-608f82629710?q=80&w=1000" },
    { id: 5, name: "McDonald's",    cuisine: "Burgers, Fries & Drinks", rating: "4.4", delivery_time_range: "20-35 min", tag: "Fast Delivery",  image_url: "https://images.unsplash.com/photo-1606755456951-e4f50aedfba4?q=80&w=1000" },
    { id: 6, name: "Cheezious",     cuisine: "Burgers & Fried Chicken", rating: "4.5", delivery_time_range: "25-40 min", tag: "Local Favorite", image_url: "https://images.unsplash.com/photo-1630384060421-cb20d0e0649d?q=80&w=1000" }
];

const FALLBACK_MENU = {
    1: [
        { id: 101, name: "Organic Beef Burger",   price: 550,  description: "100% organic beef patty with fresh greens",           image_url: "https://images.unsplash.com/photo-1550317138-10000687a72b?q=80&w=800" },
        { id: 102, name: "Double Cheese Burger",  price: 750,  description: "Two beef patties with melted cheddar",                image_url: "https://images.unsplash.com/photo-1586190848861-99aa4a171e90?q=80&w=800" },
        { id: 103, name: "Crispy French Fries",   price: 250,  description: "Golden crispy fries with seasoning",                  image_url: "https://images.unsplash.com/photo-1541592106381-b31e9677c0e5?q=80&w=800" },
        { id: 104, name: "Mushroom Swiss Burger",  price: 699,  description: "Beef burger with sautéed mushrooms & Swiss cheese",   image_url: "https://images.unsplash.com/photo-1596956470007-2bf6095e7e16?q=80&w=800" }
    ],
    2: [
        { id: 201, name: "Pepperoni Pizza",    price: 1299, description: "Classic pepperoni with mozzarella",            image_url: "https://images.unsplash.com/photo-1628840042765-356cda07504e?q=80&w=800" },
        { id: 202, name: "Cheese Blast Pizza", price: 1099, description: "Four cheese blend on a golden crust",          image_url: "https://images.unsplash.com/photo-1574071318508-1cdbab80d002?q=80&w=800" },
        { id: 203, name: "Garlic Bread",       price: 350,  description: "Toasted garlic bread with herb butter",        image_url: "https://images.unsplash.com/photo-1573140401552-3fab0b24306f?q=80&w=800" },
        { id: 204, name: "BBQ Chicken Pizza",  price: 1399, description: "Grilled chicken, BBQ sauce & red onions",      image_url: "https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?q=80&w=800" }
    ],
    3: [
        { id: 301, name: "Garden Salad Bowl",   price: 499,  description: "Fresh greens, cherry tomatoes & vinaigrette", image_url: "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?q=80&w=800" },
        { id: 302, name: "Grilled Chicken Bowl",price: 850,  description: "Grilled chicken over quinoa with avocado",    image_url: "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?q=80&w=800" },
        { id: 303, name: "Tropical Fruit Bowl", price: 550,  description: "Seasonal fruits with honey drizzle",          image_url: "https://images.unsplash.com/photo-1490474418585-ba9bad8fd0ea?q=80&w=800" },
        { id: 304, name: "Protein Power Bowl",  price: 950,  description: "Eggs, chickpeas, spinach & tahini",           image_url: "https://images.unsplash.com/photo-1476224203421-9ac39bcb3327?q=80&w=800" }
    ],
    4: [
        { id: 401, name: "Zinger Burger",              price: 650,  description: "Crispy spicy chicken fillet in a sesame bun", image_url: "https://images.unsplash.com/photo-1562967914-608f82629710?q=80&w=800" },
        { id: 402, name: "Hot Wings (6pc)",             price: 799,  description: "Signature spicy crispy chicken wings",        image_url: "https://images.unsplash.com/photo-1527477396000-e27163b481c2?q=80&w=800" },
        { id: 403, name: "Bucket Fried Chicken (8pc)", price: 1899, description: "Original recipe fried chicken pieces",         image_url: "https://images.unsplash.com/photo-1626645738196-c2a7c87a8f58?q=80&w=800" },
        { id: 404, name: "Coleslaw + Fries Combo",     price: 450,  description: "Creamy coleslaw with crispy fries",            image_url: "https://images.unsplash.com/photo-1541592106381-b31e9677c0e5?q=80&w=800" },
        { id: 405, name: "Pepsi 500ml",                price: 150,  description: "Ice cold Pepsi",                               image_url: "https://images.unsplash.com/photo-1553456558-aff63285bdd1?q=80&w=800" }
    ],
    5: [
        { id: 501, name: "Big Mac",                 price: 799,  description: "Double beef, special sauce, lettuce & cheese", image_url: "https://images.unsplash.com/photo-1606755456951-e4f50aedfba4?q=80&w=800" },
        { id: 502, name: "McSpicy Burger",           price: 699,  description: "Spicy crispy chicken in a toasted bun",        image_url: "https://images.unsplash.com/photo-1550317138-10000687a72b?q=80&w=800" },
        { id: 503, name: "Chicken McNuggets (9pc)", price: 849,  description: "Golden nuggets with dipping sauce",             image_url: "https://images.unsplash.com/photo-1569050467447-ce54b3bbc37d?q=80&w=800" },
        { id: 504, name: "Large Fries",              price: 299,  description: "World-famous crispy golden fries",             image_url: "https://images.unsplash.com/photo-1576107232684-1279f390859f?q=80&w=800" },
        { id: 505, name: "McFlurry Oreo",            price: 399,  description: "Creamy soft serve with Oreo cookie pieces",    image_url: "https://images.unsplash.com/photo-1563805042-7684c019e1cb?q=80&w=800" },
        { id: 506, name: "Coke Medium",              price: 149,  description: "Chilled Coca-Cola",                            image_url: "https://images.unsplash.com/photo-1581636625402-29b2a704ef13?q=80&w=800" }
    ],
    6: [
        { id: 601, name: "Cheezious Smash Burger",    price: 699, description: "Smashed beef patty with special Cheezious sauce", image_url: "https://images.unsplash.com/photo-1630384060421-cb20d0e0649d?q=80&w=800" },
        { id: 602, name: "Crispy Chicken Burger",      price: 599, description: "Juicy crispy fried chicken fillet",               image_url: "https://images.unsplash.com/photo-1562967914-608f82629710?q=80&w=800" },
        { id: 603, name: "Loaded Fries",               price: 499, description: "Fries topped with cheese sauce & jalapeños",      image_url: "https://images.unsplash.com/photo-1576107232684-1279f390859f?q=80&w=800" },
        { id: 604, name: "Fried Chicken Strips (4pc)", price: 749, description: "Marinated crispy chicken tenders",                image_url: "https://images.unsplash.com/photo-1527477396000-e27163b481c2?q=80&w=800" },
        { id: 605, name: "Chicken Shawarma",           price: 449, description: "Spiced chicken wrap with garlic mayo",            image_url: "https://images.unsplash.com/photo-1529006557810-274b9b2fc783?q=80&w=800" }
    ]
};

const FALLBACK_PAYMENT_METHODS = [
    { id: 1, label: 'Cash on Delivery',    type: 'cash'          },
    { id: 2, label: 'Credit / Debit Card', type: 'card'          },
    { id: 3, label: 'JazzCash',            type: 'mobile_wallet' },
    { id: 4, label: 'EasyPaisa',           type: 'mobile_wallet' }
];

/* =========================
   API HELPERS
========================= */

/**
 * Generic fetch wrapper.
 * Returns { ok: true, data } on success or { ok: false, error } on failure.
 * Never throws — all errors are caught and returned as { ok: false }.
 */
async function apiCall(endpoint, method = 'GET', body = null) {
    const opts = { method, headers: { 'Content-Type': 'application/json' } };
    if (body) opts.body = JSON.stringify(body);
    try {
        const res  = await fetch(`${API_BASE}${endpoint}`, opts);
        const json = await res.json();
        if (json.success) return { ok: true, data: json.data };
        return { ok: false, error: json.error || 'Request failed' };
    } catch (err) {
        return { ok: false, error: 'Backend unreachable', offline: true };
    }
}

/* =========================
   SESSION HELPERS
   - currentUser stored in sessionStorage (clears on tab close)
   - cart stored in localStorage per user (persists across pages)
========================= */

function saveSession() {
    if (currentUser) {
        // Use localStorage so session survives across pages and tab restores
        localStorage.setItem('fooddash_user', JSON.stringify(currentUser));
        localStorage.setItem(`fooddash_cart_${currentUser.id}`, JSON.stringify(cart));
    }
}

function restoreSession() {
    // Read from localStorage('fooddash_user') — same key written by login.html
    const stored = localStorage.getItem('fooddash_user');
    if (stored) {
        try {
            currentUser = JSON.parse(stored);
            // Validate the user object has a real numeric id
            if (!currentUser || !currentUser.id) { currentUser = null; return; }
            const cartData = localStorage.getItem(`fooddash_cart_${currentUser.id}`);
            cart = cartData ? JSON.parse(cartData) : [];
            currentView = 'restaurants';
        } catch { currentUser = null; }
    }
}

function clearSession() {
    localStorage.removeItem('fooddash_user');
    if (currentUser) localStorage.removeItem(`fooddash_cart_${currentUser.id}`);
    currentUser = null; cart = []; orderHistory = []; activeOrder = null;
}

/* =========================
   CART HELPERS
========================= */

function getCartTotal()  { return cart.reduce((s,i) => s + i.price * i.quantity, 0); }
function getCartCount()  { return cart.reduce((s,i) => s + i.quantity, 0); }

function updateCartBadge() {
    const badge = document.getElementById('cartBadge');
    if (badge) {
        const n = getCartCount();
        badge.textContent = n;
        badge.style.display = n > 0 ? 'flex' : 'none';
    }
}

function addToCartLocal(item, rest) {
    const existing = cart.find(i => i.itemId === item.id);
    if (existing) existing.quantity += 1;
    else cart.push({ itemId: item.id, name: item.name, price: parseFloat(item.price),
                     quantity: 1, restaurantId: rest.id, restaurantName: rest.name });
    saveSession();
    updateCartBadge();
}

function updateCartQuantity(itemId, delta) {
    const item = cart.find(i => i.itemId === itemId);
    if (!item) return;
    item.quantity += delta;
    if (item.quantity <= 0) cart = cart.filter(i => i.itemId !== itemId);
    saveSession();
    updateCartBadge();
}

/* =========================
   AUTH — Real API with localStorage fallback
========================= */

async function doLogin(email, password) {
    // Try real backend
    const result = await apiCall('/api/users/login', 'POST', { email, password });
    if (result.ok) return { ok: true, user: result.data };

    // Offline fallback: check demo credentials
    if (result.offline) {
        if (email === 'alex@food.com' && password === '123') {
            return { ok: true, user: { id: 1, name: 'Alex Demo', email }, demo: true };
        }
        return { ok: false, error: 'Demo mode: use alex@food.com / 123' };
    }
    return { ok: false, error: result.error };
}

async function doRegister(name, email, password) {
    const result = await apiCall('/api/users', 'POST', { name, email, password });
    if (result.ok) return { ok: true, user: result.data };
    if (result.offline) {
        // Create a local-only user so the app still works in demo mode
        return { ok: true, user: { id: Date.now(), name, email }, demo: true };
    }
    return { ok: false, error: result.error };
}

/* =========================
   DATA LOADING — Real API with fallback
========================= */

async function loadRestaurants() {
    if (cachedRestaurants) return cachedRestaurants;
    const result = await apiCall('/api/restaurants/active');
    cachedRestaurants = result.ok ? result.data : FALLBACK_RESTAURANTS;
    return cachedRestaurants;
}

async function loadMenuItems(restaurantId) {
    if (cachedMenuItems[restaurantId]) return cachedMenuItems[restaurantId];
    const result = await apiCall(`/api/menu-items/restaurant/${restaurantId}`);
    cachedMenuItems[restaurantId] = result.ok ? result.data : (FALLBACK_MENU[restaurantId] || []);
    return cachedMenuItems[restaurantId];
}

async function loadPaymentMethods() {
    if (cachedPaymentMethods) return cachedPaymentMethods;
    const result = await apiCall('/api/payment-methods');
    cachedPaymentMethods = result.ok ? result.data : FALLBACK_PAYMENT_METHODS;
    return cachedPaymentMethods;
}

async function loadOrderHistory(userId) {
    const result = await apiCall(`/api/orders/user/${userId}`);
    if (result.ok) {
        orderHistory = result.data.map(o => ({
            id:             o.order_code || o.id,
            restaurantName: o.restaurant_name,
            total:          parseFloat(o.total_amount),
            status:         o.status,
            trackingStep:   o.tracking_step || 1,
            date:           new Date(o.placed_at).toLocaleString('en-PK', {
                                day:'2-digit', month:'short', year:'numeric',
                                hour:'2-digit', minute:'2-digit'
                            }),
            delivery: {
                name:    o.recipient_name || '',
                phone:   o.phone || '',
                city:    o.city  || '',
                method:  o.payment_method || 'Cash on Delivery'
            },
            items: [] // items not included in history list endpoint
        }));
    }
    // If offline, orderHistory keeps whatever was set during this session
    return orderHistory;
}

async function loadTrackingForOrder(orderId) {
    const result = await apiCall(`/api/order-tracking/order/${orderId}`);
    return result.ok ? result.data : [];
}

/* =========================
   ORDER PLACEMENT — Real API
========================= */

async function placeOrderAPI(deliveryDetails, paymentMethodId) {
    if (cart.length === 0) return { ok: false, error: 'Cart is empty' };

    // ── Guard: ensure we have a real numeric user_id from the DB ──────────────
    const userId = currentUser && currentUser.id;
    if (!userId || typeof userId !== 'number' || userId <= 0) {
        return { ok: false, error: 'You must be logged in to place an order. Please sign in again.' };
    }
    const restaurantId = cart[0].restaurantId;
    const restName     = cart[0].restaurantName;
    const totalAmount  = parseFloat((getCartTotal() * 1.0).toFixed(2)); // No tax for simplicity; backend stores exact total

    // Step 1: Sync cart items to backend (add_to_cart stored procedure)
    for (const item of cart) {
        await apiCall('/api/cart', 'POST', {
            user_id:         userId,
            menu_item_id:    item.itemId,
            restaurant_id:   item.restaurantId,
            restaurant_name: item.restaurantName,
            quantity:        item.quantity,
            unit_price:      item.price
        });
    }

    // Step 2: Place the order (place_order stored procedure)
    const result = await apiCall('/api/orders', 'POST', {
        user_id:           userId,
        restaurant_id:     restaurantId,
        restaurant_name:   restName,
        total_amount:      totalAmount,
        payment_method_id: paymentMethodId || 1,
        recipient_name:    deliveryDetails.name,
        phone:             deliveryDetails.phone,
        email:             deliveryDetails.email || '',
        address:           deliveryDetails.address,
        city:              deliveryDetails.city,
        postal_code:       deliveryDetails.postal,
        notes:             deliveryDetails.notes || ''
    });

    if (result.ok) {
        // Clear backend cart already handled by stored procedure
        activeOrder = {
            id:             result.data.id,
            restaurantName: result.data.restaurant_name,
            total:          parseFloat(result.data.total_amount),
            status:         result.data.status,
            trackingStep:   result.data.tracking_step || 1,
            date:           new Date().toLocaleString('en-PK', {
                                day:'2-digit', month:'short', year:'numeric',
                                hour:'2-digit', minute:'2-digit'
                            }),
            delivery:       deliveryDetails,
            items:          [...cart]
        };
        orderHistory.unshift(activeOrder);
        cart = [];
        saveSession();
        updateCartBadge();
        return { ok: true, order: activeOrder };
    }

    // Offline/error fallback — create a local order so the user sees confirmation
    if (result.offline) {
        activeOrder = {
            id:             'FD-' + Date.now(),
            restaurantName: restName,
            total:          totalAmount,
            status:         'confirmed',
            trackingStep:   1,
            date:           new Date().toLocaleString('en-PK', {
                                day:'2-digit', month:'short', year:'numeric',
                                hour:'2-digit', minute:'2-digit'
                            }),
            delivery:       deliveryDetails,
            items:          [...cart],
            demo:           true
        };
        orderHistory.unshift(activeOrder);
        cart = [];
        saveSession();
        updateCartBadge();
        return { ok: true, order: activeOrder, demo: true };
    }

    return { ok: false, error: result.error };
}

/* =========================
   FORM VALIDATION
========================= */

function validateCheckoutForm() {
    const errors = {};
    const name   = document.getElementById('chkName')?.value.trim();
    const phone  = document.getElementById('chkPhone')?.value.trim();
    const addr   = document.getElementById('chkAddress')?.value.trim();
    const city   = document.getElementById('chkCity')?.value.trim();
    const postal = document.getElementById('chkPostal')?.value.trim();
    if (!name)   errors.chkName    = 'Full name is required.';
    if (!phone)  errors.chkPhone   = 'Phone number is required.';
    else if (!/^[\d\s+\-()\u200B]{7,20}$/.test(phone)) errors.chkPhone = 'Enter a valid phone number.';
    if (!addr)   errors.chkAddress = 'Delivery address is required.';
    if (!city)   errors.chkCity    = 'City is required.';
    if (!postal) errors.chkPostal  = 'Postal code is required.';
    return { valid: Object.keys(errors).length === 0, errors };
}

function collectCheckoutForm() {
    return {
        name:    document.getElementById('chkName').value.trim(),
        phone:   document.getElementById('chkPhone').value.trim(),
        email:   document.getElementById('chkEmail')?.value.trim() || '',
        address: document.getElementById('chkAddress').value.trim(),
        city:    document.getElementById('chkCity').value.trim(),
        postal:  document.getElementById('chkPostal').value.trim(),
        notes:   document.getElementById('chkNotes')?.value.trim() || ''
    };
}

/* =========================
   ROOT ELEMENT
========================= */
const root = document.getElementById('appRoot');

/* =============================================
   RENDER — async main rendering function
============================================= */

async function render() {
    if (!root) return;
    let html = '';

    /* ── NAVBAR (shown when logged in) ── */
    if (currentUser && currentView !== 'auth') {
        const count = getCartCount();
        html += `
        <nav class="nav-bar">
            <div class="nav-logo" id="navHomeBtn">🍔 FoodDash</div>
            <div class="nav-links">
                <button class="nav-btn ${currentView==='restaurants'?'nav-active':''}" id="navHomeBtn2">Home</button>
                <button class="nav-btn ${currentView==='history'?'nav-active':''}" id="navHistoryBtn">My Orders</button>
                <button class="nav-btn nav-cart-btn" id="navCartBtn">
                    🛒 <span id="cartBadge" class="cart-badge" style="display:${count>0?'flex':'none'}">${count}</span>
                </button>
                <span class="nav-user">👤 ${currentUser.name || currentUser.email}</span>
                <button class="nav-btn nav-logout" id="logoutBtn">Logout</button>
            </div>
        </nav>`;
    }

    /* ── AUTH VIEW ── */
    if (currentView === 'auth') {
        html += `
        <div class="auth-wrapper">
            <div class="auth-left">
                <div class="auth-brand">
                    <div class="auth-logo">🍔</div>
                    <h1>FoodDash</h1>
                    <p>Your favourite food, delivered fast.</p>
                    <div class="auth-features">
                        <div class="auth-feat"><span>🚀</span> Fast Delivery</div>
                        <div class="auth-feat"><span>⭐</span> Top Restaurants</div>
                        <div class="auth-feat"><span>💳</span> Easy Payment</div>
                    </div>
                </div>
            </div>
            <div class="auth-right">
                <div class="auth-card">
                    <div class="auth-tabs">
                        <button class="auth-tab active" id="showLoginTab">Sign In</button>
                        <button class="auth-tab" id="showRegisterTab">Register</button>
                    </div>
                    <div id="loginPanel">
                        <h2 class="auth-form-title">Welcome back!</h2>
                        <p class="auth-form-sub">Sign in to continue ordering</p>
                        <div class="form-group">
                            <label>Email Address</label>
                            <input type="email" id="loginEmail" placeholder="you@example.com">
                        </div>
                        <div class="form-group">
                            <label>Password</label>
                            <input type="password" id="loginPassword" placeholder="Enter your password">
                        </div>
                        <button class="btn-primary full-width" id="doLoginBtn">Sign In →</button>
                        <p class="demo-hint">Demo: alex@food.com / 123</p>
                    </div>
                    <div id="registerPanel" style="display:none">
                        <h2 class="auth-form-title">Create Account</h2>
                        <p class="auth-form-sub">Join thousands of happy customers</p>
                        <div class="form-group">
                            <label>Full Name</label>
                            <input type="text" id="regName" placeholder="Your full name">
                        </div>
                        <div class="form-group">
                            <label>Email Address</label>
                            <input type="email" id="regEmail" placeholder="you@example.com">
                        </div>
                        <div class="form-group">
                            <label>Password</label>
                            <input type="password" id="regPassword" placeholder="Min. 6 characters">
                        </div>
                        <div class="form-group">
                            <label>Confirm Password</label>
                            <input type="password" id="regConfirm" placeholder="Repeat password">
                        </div>
                        <label class="checkbox-label" style="margin-bottom:16px">
                            <input type="checkbox" id="termsCheck">
                            I agree to the <a href="#" class="forgot-link">Terms & Conditions</a>
                        </label>
                        <button class="btn-primary full-width" id="doRegisterBtn">Create Account →</button>
                    </div>
                </div>
            </div>
        </div>`;
        root.innerHTML = html;
        attachEventListeners();
        return;
    }

    /* ── RESTAURANTS VIEW ── */
    if (currentView === 'restaurants' && currentUser) {
        root.innerHTML = html + `<div class="loading-state"><div class="spinner"></div><p>Loading restaurants…</p></div>`;
        const restaurants = await loadRestaurants();

        html += `
        <div class="hero">
            <div class="hero-left">
                <div class="hero-tag">🔥 Fast & Fresh</div>
                <h1>Delicious Food<br><span class="hero-accent">Delivered Fast</span></h1>
                <p>Order from top restaurants in your city. Real food, real fast.</p>
                <button class="btn-primary" id="exploreFoodBtn">Explore Restaurants ↓</button>
            </div>
            <div class="hero-image">
                <img src="https://images.unsplash.com/photo-1568901346375-23c9450c58cd?q=80&w=900" alt="Delicious food">
                <div class="hero-stat s1"><span>🚀</span> 20 min avg</div>
                <div class="hero-stat s2"><span>⭐</span> 4.8 rated</div>
            </div>
        </div>
        <div class="section-header" id="restaurantsSection">
            <h2 class="section-title">Popular Restaurants</h2>
            <p class="section-sub">Choose from our handpicked top spots</p>
        </div>
        <div class="grid-restaurants">`;

        restaurants.forEach(r => {
            const img     = r.image_url || r.image || '';
            const tag     = r.tag || '';
            const rating  = r.rating || '';
            const time    = r.delivery_time_range || r.deliveryTime || '';
            html += `
            <div class="resto-card" data-id="${r.id}">
                <div class="resto-img-wrap">
                    <img src="${img}" alt="${r.name}" loading="lazy">
                    <div class="resto-tag">${tag}</div>
                </div>
                <div class="resto-body">
                    <h3>${r.name}</h3>
                    <p class="resto-cuisine">${r.cuisine || ''}</p>
                    <div class="resto-meta">
                        <span class="resto-rating">⭐ ${rating}</span>
                        <span class="resto-time">🕐 ${time}</span>
                    </div>
                    <button class="btn-primary select-restaurant" data-id="${r.id}">View Menu →</button>
                </div>
            </div>`;
        });

        html += `</div>`;
        root.innerHTML = html;
        attachEventListeners();
        return;
    }

    /* ── MENU VIEW ── */
    if (currentView === 'menu' && currentRestaurant) {
        root.innerHTML = html + `<div class="loading-state"><div class="spinner"></div><p>Loading menu…</p></div>`;
        const items = await loadMenuItems(currentRestaurant.id);

        const img     = currentRestaurant.image_url || currentRestaurant.image || '';
        const rating  = currentRestaurant.rating || '';
        const time    = currentRestaurant.delivery_time_range || currentRestaurant.deliveryTime || '';

        html += `
        <div class="menu-header">
            <button class="btn-back" id="backBtn">← Back</button>
            <div class="menu-hero" style="background-image:url('${img}')">
                <div class="menu-hero-overlay">
                    <h2>${currentRestaurant.name}</h2>
                    <p>${currentRestaurant.cuisine || ''} • ⭐ ${rating} • 🕐 ${time}</p>
                </div>
            </div>
        </div>
        <h3 class="section-title" style="margin-top:30px">Menu</h3>
        <div class="grid-menu">`;

        items.forEach(item => {
            const itemImg  = item.image_url || item.image || '';
            const itemDesc = item.description || item.desc || '';
            html += `
            <div class="menu-card">
                <img src="${itemImg}" alt="${item.name}" loading="lazy">
                <div class="menu-card-body">
                    <h3>${item.name}</h3>
                    <p class="menu-desc">${itemDesc}</p>
                    <div class="menu-footer">
                        <span class="price">Rs ${parseFloat(item.price).toLocaleString()}</span>
                        <button class="btn-primary btn-sm add-to-cart-btn"
                            data-item='${JSON.stringify({id:item.id,name:item.name,price:parseFloat(item.price)})}'
                            data-rest='${JSON.stringify({id:currentRestaurant.id,name:currentRestaurant.name})}'>
                            + Add
                        </button>
                    </div>
                </div>
            </div>`;
        });

        html += `</div>`;
        root.innerHTML = html;
        attachEventListeners();
        return;
    }

    /* ── CART VIEW ── */
    if (currentView === 'cart') {
        html += `
        <div class="page-header">
            <h2>Your Cart</h2>
            <p>${getCartCount()} item${getCartCount()!==1?'s':''} in your cart</p>
        </div>
        <div class="cart-layout">
            <div class="cart-items-panel">`;

        if (cart.length === 0) {
            html += `
                <div class="empty-state">
                    <div class="empty-icon">🛒</div>
                    <h3>Your cart is empty</h3>
                    <p>Add some delicious items from our restaurants!</p>
                    <button class="btn-primary" id="goShopBtn">Browse Restaurants</button>
                </div>`;
        } else {
            cart.forEach(item => {
                html += `
                <div class="cart-item">
                    <div class="cart-item-info">
                        <h4>${item.name}</h4>
                        <p class="cart-rest-name">from ${item.restaurantName}</p>
                        <span class="cart-unit-price">Rs ${item.price.toLocaleString()} each</span>
                    </div>
                    <div class="qty-control">
                        <button class="qty-btn minusBtn" data-id="${item.itemId}">−</button>
                        <span class="qty-num">${item.quantity}</span>
                        <button class="qty-btn plusBtn"  data-id="${item.itemId}">+</button>
                    </div>
                    <div class="cart-item-total">Rs ${(item.price * item.quantity).toLocaleString()}</div>
                </div>`;
            });
        }

        html += `</div>`;

        if (cart.length > 0) {
            html += `
            <div class="cart-summary-panel">
                <h3>Order Summary</h3>
                <div class="summary-row"><span>Subtotal</span><span>Rs ${getCartTotal().toLocaleString()}</span></div>
                <div class="summary-row"><span>Delivery Fee</span><span class="green">Free</span></div>
                <div class="summary-divider"></div>
                <div class="summary-row total-row"><span>Total</span><span>Rs ${getCartTotal().toLocaleString()}</span></div>
                <button class="btn-primary full-width" id="checkoutBtn" style="margin-top:20px">Proceed to Checkout →</button>
                <button class="btn-outline full-width" id="goShopBtn" style="margin-top:10px">+ Add More Items</button>
            </div>`;
        }

        html += `</div>`;
        root.innerHTML = html;
        attachEventListeners();
        return;
    }

    /* ── CHECKOUT VIEW ── */
    if (currentView === 'checkout') {
        root.innerHTML = html + `<div class="loading-state"><div class="spinner"></div></div>`;
        const payMethods = await loadPaymentMethods();

        const summaryRows = cart.map(item =>
            `<div class="chk-sum-row">
                <span>${item.name} <em class="chk-qty">×${item.quantity}</em></span>
                <span>Rs ${(item.price * item.quantity).toLocaleString()}</span>
             </div>`
        ).join('');

        const payOptions = payMethods.map((m, i) =>
            `<label class="pay-method-option">
                <input type="radio" name="payMethod" value="${m.id}" ${i===0?'checked':''}>
                <span>${m.type==='cash'?'💵':m.type==='card'?'💳':'📱'} ${m.label}</span>
             </label>`
        ).join('');

        html += `
        <div class="page-header">
            <h2>Checkout</h2>
            <p>Almost there! Fill in your delivery details below.</p>
        </div>
        <div class="checkout-layout">
            <div class="checkout-form-panel">
                <h3 class="chk-section-title">📦 Delivery Information</h3>
                <div class="form-row-2">
                    <div class="form-group">
                        <label>Full Name <span class="req">*</span></label>
                        <input type="text" id="chkName" placeholder="e.g. Ahmed Ali" maxlength="60"
                               value="${currentUser.name||''}">
                        <span class="field-error" id="err-chkName"></span>
                    </div>
                    <div class="form-group">
                        <label>Phone Number <span class="req">*</span></label>
                        <input type="tel" id="chkPhone" placeholder="e.g. 03001234567" maxlength="20">
                        <span class="field-error" id="err-chkPhone"></span>
                    </div>
                </div>
                <div class="form-group">
                    <label>Email Address <span class="optional">(optional)</span></label>
                    <input type="email" id="chkEmail" placeholder="you@example.com"
                           value="${currentUser.email||''}">
                </div>
                <div class="form-group">
                    <label>Delivery Address <span class="req">*</span></label>
                    <input type="text" id="chkAddress" placeholder="House no., Street, Area" maxlength="120">
                    <span class="field-error" id="err-chkAddress"></span>
                </div>
                <div class="form-row-2">
                    <div class="form-group">
                        <label>City <span class="req">*</span></label>
                        <input type="text" id="chkCity" placeholder="e.g. Rawalpindi" maxlength="50">
                        <span class="field-error" id="err-chkCity"></span>
                    </div>
                    <div class="form-group">
                        <label>Postal Code <span class="req">*</span></label>
                        <input type="text" id="chkPostal" placeholder="e.g. 46000" maxlength="10" inputmode="numeric">
                        <span class="field-error" id="err-chkPostal"></span>
                    </div>
                </div>
                <div class="form-group">
                    <label>Additional Notes <span class="optional">(optional)</span></label>
                    <textarea id="chkNotes" placeholder="Special instructions, landmarks…" rows="3"></textarea>
                </div>
                <h3 class="chk-section-title" style="margin-top:24px">💳 Payment Method</h3>
                <div class="pay-methods">${payOptions}</div>
                <p class="req-note"><span class="req">*</span> Required fields</p>
            </div>
            <div class="checkout-summary-panel">
                <h3 class="chk-section-title">🧾 Order Summary</h3>
                <div class="chk-restaurant">🏪 ${cart[0]?.restaurantName||''}</div>
                <div class="chk-items">${summaryRows}</div>
                <div class="chk-divider"></div>
                <div class="chk-sum-row"><span>Subtotal</span><span>Rs ${getCartTotal().toLocaleString()}</span></div>
                <div class="chk-sum-row"><span>Delivery Fee</span><span class="green">Free</span></div>
                <div class="chk-divider"></div>
                <div class="chk-sum-row chk-total"><span>Total</span><span>Rs ${getCartTotal().toLocaleString()}</span></div>
                <div style="margin:16px 0;padding:12px;background:#fff3ee;border-radius:10px;font-size:0.82rem;color:#ff6b35;">
                    🔒 Your order is secured and encrypted
                </div>
                <button class="btn-primary full-width" id="confirmOrderBtn" style="margin-top:22px">
                    🎉 Confirm Order →
                </button>
                <button class="btn-back full-width" id="backToCartBtn" style="margin-top:10px;display:block;text-align:center">
                    ← Back to Cart
                </button>
            </div>
        </div>`;

        root.innerHTML = html;
        attachEventListeners();
        return;
    }

    /* ── ORDER CONFIRMATION VIEW ── */
    if (currentView === 'confirmation' && activeOrder) {
        const o = activeOrder;
        const d = o.delivery || {};
        const itemList = (o.items || []).map(i =>
            `<div class="conf-item-row">
                <span>${i.name}</span>
                <span>×${i.quantity} &nbsp; Rs ${(i.price * i.quantity).toLocaleString()}</span>
             </div>`
        ).join('');

        html += `
        <div class="confirmation-wrapper">
            <div class="conf-icon-wrap"><div class="conf-checkmark">✓</div></div>
            <h2 class="conf-title">Order Placed!</h2>
            <p class="conf-sub">${o.demo ? '(Demo mode — backend offline)' : 'Your order is confirmed and being prepared.'}</p>
            <div class="conf-card">
                <div class="conf-section">
                    <div class="conf-section-title">📋 Order Details</div>
                    <div class="conf-detail-row"><span>Order ID</span><strong>${o.id}</strong></div>
                    <div class="conf-detail-row"><span>Restaurant</span><strong>${o.restaurantName}</strong></div>
                    <div class="conf-detail-row"><span>Date & Time</span><strong>${o.date}</strong></div>
                </div>
                <div class="conf-divider"></div>
                <div class="conf-section">
                    <div class="conf-section-title">🛍️ Items Ordered</div>
                    ${itemList || '<p style="color:#999;font-size:0.88rem">Items saved to database</p>'}
                    <div class="conf-total-row"><span>Total Paid</span><strong>Rs ${o.total.toLocaleString()}</strong></div>
                </div>
                <div class="conf-divider"></div>
                <div class="conf-section">
                    <div class="conf-section-title">📦 Delivery To</div>
                    <div class="conf-detail-row"><span>Name</span><strong>${d.name||'—'}</strong></div>
                    <div class="conf-detail-row"><span>Phone</span><strong>${d.phone||'—'}</strong></div>
                    ${d.email?`<div class="conf-detail-row"><span>Email</span><strong>${d.email}</strong></div>`:''}
                    <div class="conf-detail-row"><span>Address</span><strong>${d.address||'—'}</strong></div>
                    <div class="conf-detail-row"><span>City</span><strong>${d.city||'—'}, ${d.postal||''}</strong></div>
                    ${d.notes?`<div class="conf-detail-row"><span>Notes</span><strong>${d.notes}</strong></div>`:''}
                </div>
                <div class="conf-divider"></div>
                <div class="conf-tracking-preview">
                    <div class="conf-track-step done">✅ Order Confirmed</div>
                    <div class="conf-track-arrow">→</div>
                    <div class="conf-track-step">👨‍🍳 Preparing</div>
                    <div class="conf-track-arrow">→</div>
                    <div class="conf-track-step">🛵 On the Way</div>
                    <div class="conf-track-arrow">→</div>
                    <div class="conf-track-step">🎉 Delivered</div>
                </div>
            </div>
            <div class="conf-actions">
                <button class="btn-primary" id="trackOrderBtn">My Orders →</button>
                <button class="btn-outline" id="goShopBtn">Order More</button>
            </div>
        </div>`;

        root.innerHTML = html;
        attachEventListeners();
        return;
    }

    /* ── ORDER HISTORY VIEW ── */
    if (currentView === 'history') {
        root.innerHTML = html + `<div class="loading-state"><div class="spinner"></div><p>Loading orders…</p></div>`;
        await loadOrderHistory(currentUser.id);

        html += `
        <div class="page-header">
            <h2>My Orders</h2>
            <p>Your complete order history</p>
        </div>`;

        if (orderHistory.length === 0) {
            html += `
            <div class="empty-state">
                <div class="empty-icon">📦</div>
                <h3>No orders yet</h3>
                <p>Your orders will appear here after you place one.</p>
                <button class="btn-primary" id="goShopBtn">Order Now</button>
            </div>`;
        } else {
            const stepLabels = ['','Order Confirmed','Preparing Food','Out for Delivery','Delivered'];
            const stepIcons  = ['','✅','👨‍🍳','🛵','🎉'];

            orderHistory.forEach(order => {
                const step        = order.trackingStep || 1;
                const isDelivered = step >= 4;

                let trackingHTML = `<div class="tracking-bar">`;
                for (let i = 1; i <= 4; i++) {
                    trackingHTML += `
                    <div class="track-step ${i<=step?'done':''} ${i===step?'current':''}">
                        <div class="track-icon">${stepIcons[i]}</div>
                        <div class="track-label">${stepLabels[i]}</div>
                    </div>
                    ${i<4?`<div class="track-line ${i<step?'done':''}"></div>`:''}`;
                }
                trackingHTML += `</div>`;

                html += `
                <div class="order-card ${isDelivered?'delivered':'active-order'}">
                    <div class="order-card-header">
                        <div>
                            <span class="order-id">${order.id}</span>
                            <span class="order-badge ${isDelivered?'badge-delivered':'badge-active'}">
                                ${isDelivered?'✓ Delivered':'● In Progress'}
                            </span>
                        </div>
                        <span class="order-date">${order.date}</span>
                    </div>
                    <div class="order-card-body">
                        <div class="order-rest-name">🏪 ${order.restaurantName}</div>
                        <div class="order-total">Total: <strong>Rs ${order.total.toLocaleString()}</strong></div>
                        ${order.delivery?.method?`<div class="order-pay-method">💳 ${order.delivery.method}</div>`:''}
                    </div>
                    ${trackingHTML}
                </div>`;
            });
        }

        root.innerHTML = html;
        attachEventListeners();
        return;
    }

    /* Fallback: write whatever html we have */
    root.innerHTML = html;
    attachEventListeners();
}

/* =============================================
   EVENT LISTENERS
============================================= */

function attachEventListeners() {

    /* Auth tabs */
    document.getElementById('showLoginTab')?.addEventListener('click', () => {
        document.getElementById('loginPanel').style.display    = 'block';
        document.getElementById('registerPanel').style.display = 'none';
        document.querySelectorAll('.auth-tab').forEach((t,i)=>t.classList.toggle('active',i===0));
    });
    document.getElementById('showRegisterTab')?.addEventListener('click', () => {
        document.getElementById('loginPanel').style.display    = 'none';
        document.getElementById('registerPanel').style.display = 'block';
        document.querySelectorAll('.auth-tab').forEach((t,i)=>t.classList.toggle('active',i===1));
    });

    /* Login */
    document.getElementById('doLoginBtn')?.addEventListener('click', async () => {
        const email    = document.getElementById('loginEmail').value.trim();
        const password = document.getElementById('loginPassword').value;
        if (!email || !password) { showError('Please fill in all fields.'); return; }

        const btn = document.getElementById('doLoginBtn');
        btn.disabled = true; btn.textContent = '⏳ Signing in…';

        const result = await doLogin(email, password);
        btn.disabled = false; btn.textContent = 'Sign In →';

        if (result.ok) {
            currentUser = result.user;
            saveSession();
            if (result.demo) showSuccess('✅ Logged in! (Demo mode — backend offline)');
            else             showSuccess('✅ Welcome back, ' + (currentUser.name||currentUser.email) + '!');
            currentView = 'restaurants';
            render();
        } else {
            showError(result.error || 'Invalid credentials.');
        }
    });

    document.getElementById('loginPassword')?.addEventListener('keydown', e => {
        if (e.key === 'Enter') document.getElementById('doLoginBtn')?.click();
    });

    /* Register */
    document.getElementById('doRegisterBtn')?.addEventListener('click', async () => {
        const name    = document.getElementById('regName').value.trim();
        const email   = document.getElementById('regEmail').value.trim();
        const pass    = document.getElementById('regPassword').value;
        const confirm = document.getElementById('regConfirm').value;
        const agreed  = document.getElementById('termsCheck').checked;

        if (!name||!email||!pass||!confirm) { showError('Please fill all fields.'); return; }
        if (pass !== confirm) { showError('Passwords do not match.'); return; }
        if (pass.length < 6)  { showError('Password must be at least 6 characters.'); return; }
        if (!agreed)          { showError('Please accept the Terms & Conditions.'); return; }

        const btn = document.getElementById('doRegisterBtn');
        btn.disabled = true; btn.textContent = '⏳ Creating account…';

        const result = await doRegister(name, email, pass);
        btn.disabled = false; btn.textContent = 'Create Account →';

        if (result.ok) {
            currentUser = result.user;
            saveSession();
            if (result.demo) showSuccess('🎉 Account created! (Demo mode)');
            else             showSuccess('🎉 Welcome to FoodDash, ' + name + '!');
            currentView = 'restaurants';
            render();
        } else {
            showError(result.error || 'Registration failed.');
        }
    });

    /* Navbar */
    document.getElementById('navHomeBtn')  ?.addEventListener('click', () => { currentView='restaurants'; render(); });
    document.getElementById('navHomeBtn2') ?.addEventListener('click', () => { currentView='restaurants'; render(); });
    document.getElementById('navCartBtn')  ?.addEventListener('click', () => { currentView='cart'; render(); });
    document.getElementById('navHistoryBtn')?.addEventListener('click', () => { currentView='history'; render(); });
    document.getElementById('logoutBtn')   ?.addEventListener('click', () => {
        clearSession(); currentView='auth'; render();
    });

    /* Select restaurant */
    document.querySelectorAll('.select-restaurant').forEach(btn => {
        btn.addEventListener('click', e => {
            e.stopPropagation();
            const id = parseInt(btn.dataset.id);
            const list = cachedRestaurants || FALLBACK_RESTAURANTS;
            currentRestaurant = list.find(r => r.id === id);
            currentView = 'menu';
            render();
        });
    });
    document.querySelectorAll('.resto-card').forEach(card => {
        card.addEventListener('click', () => {
            const id = parseInt(card.dataset.id);
            const list = cachedRestaurants || FALLBACK_RESTAURANTS;
            currentRestaurant = list.find(r => r.id === id);
            currentView = 'menu';
            render();
        });
    });

    /* Add to cart */
    document.querySelectorAll('.add-to-cart-btn').forEach(btn => {
        btn.addEventListener('click', e => {
            e.stopPropagation();
            const item = JSON.parse(btn.dataset.item);
            const rest = JSON.parse(btn.dataset.rest);
            addToCartLocal(item, rest);
            showAddedFeedback();
            btn.textContent = '✓ Added';
            btn.disabled = true;
            setTimeout(() => { btn.textContent = '+ Add'; btn.disabled = false; }, 1500);
        });
    });

    /* Back button */
    document.getElementById('backBtn')?.addEventListener('click', () => { currentView='restaurants'; render(); });

    /* Cart quantity */
    document.querySelectorAll('.plusBtn').forEach(btn => {
        btn.addEventListener('click', () => { updateCartQuantity(parseInt(btn.dataset.id), 1);  render(); });
    });
    document.querySelectorAll('.minusBtn').forEach(btn => {
        btn.addEventListener('click', () => { updateCartQuantity(parseInt(btn.dataset.id), -1); render(); });
    });

    /* Go shop */
    document.getElementById('goShopBtn')?.addEventListener('click', () => { currentView='restaurants'; render(); });

    /* Checkout */
    document.getElementById('checkoutBtn')?.addEventListener('click', () => {
        currentView='checkout'; render(); window.scrollTo({top:0,behavior:'smooth'});
    });
    document.getElementById('backToCartBtn')?.addEventListener('click', () => { currentView='cart'; render(); });

    /* Confirm order */
    document.getElementById('confirmOrderBtn')?.addEventListener('click', async () => {
        const { valid, errors } = validateCheckoutForm();
        document.querySelectorAll('.field-error').forEach(el => el.textContent='');
        document.querySelectorAll('input,textarea').forEach(el => el.classList.remove('input-error'));

        if (!valid) {
            Object.entries(errors).forEach(([id, msg]) => {
                const errEl = document.getElementById(`err-${id}`);
                const input = document.getElementById(id);
                if (errEl) errEl.textContent = msg;
                if (input) input.classList.add('input-error');
            });
            document.querySelector('.input-error')?.scrollIntoView({behavior:'smooth',block:'center'});
            return;
        }

        const deliveryDetails  = collectCheckoutForm();
        const selectedPayMethod = parseInt(document.querySelector('input[name="payMethod"]:checked')?.value || 1);

        const btn = document.getElementById('confirmOrderBtn');
        btn.disabled = true; btn.textContent = '⏳ Placing order…';

        const result = await placeOrderAPI(deliveryDetails, selectedPayMethod);
        btn.disabled = false; btn.textContent = '🎉 Confirm Order →';

        if (result.ok) {
            if (result.demo) showSuccess('🎉 Order placed! (Demo mode)');
            else             showSuccess('🎉 Order placed successfully!');
            currentView = 'confirmation';
            render();
            window.scrollTo({top:0,behavior:'smooth'});
        } else {
            showError('Failed to place order: ' + (result.error || 'Unknown error'));
        }
    });

    /* Track order / go back to orders */
    document.getElementById('trackOrderBtn')?.addEventListener('click', () => { currentView='history'; render(); });

    /* Explore scroll */
    document.getElementById('exploreFoodBtn')?.addEventListener('click', () => {
        document.getElementById('restaurantsSection')?.scrollIntoView({behavior:'smooth'});
    });
}

/* =========================
   UI HELPERS
========================= */

function showError(msg)   { showToast(msg, 'error'); }
function showSuccess(msg) { showToast(msg, 'success'); }

function showToast(msg, type='success') {
    let t = document.getElementById('mainToast');
    if (!t) {
        t = document.createElement('div');
        t.id = 'mainToast';
        document.body.appendChild(t);
    }
    t.className = `main-toast toast-${type} show`;
    t.textContent = msg;
    clearTimeout(t._timer);
    t._timer = setTimeout(() => t.classList.remove('show'), 3500);
}

function showAddedFeedback() {
    let t = document.getElementById('cartToast');
    if (!t) {
        t = document.createElement('div');
        t.id = 'cartToast';
        t.className = 'cart-toast';
        document.body.appendChild(t);
    }
    t.textContent = '✓ Added to cart!';
    t.classList.add('show');
    setTimeout(() => t.classList.remove('show'), 2000);
}

/* =========================
   START APP
========================= */
restoreSession();
render();
