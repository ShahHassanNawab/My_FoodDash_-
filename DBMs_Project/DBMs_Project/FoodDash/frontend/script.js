/* ============================================
   FoodDash - Main JavaScript
   Handles: Cart, UI, Filters, Animations
   ============================================ */

// =============================================
// CART STATE (stored in localStorage)
// =============================================

/* Load cart from localStorage or start with empty array */
let cart = JSON.parse(localStorage.getItem('fooddash-cart')) || [];

/* Save cart to localStorage so it persists across pages */
function saveCart() {
  localStorage.setItem('fooddash-cart', JSON.stringify(cart));
}

/* Count total number of items across all cart entries */
function getCartCount() {
  return cart.reduce((total, item) => total + item.qty, 0);
}

/* Calculate total price of all cart items */
function getCartTotal() {
  return cart.reduce((total, item) => total + (item.price * item.qty), 0);
}

/* Update all cart badge counters on the page */
function updateCartBadges() {
  const count = getCartCount();
  document.querySelectorAll('.cart-badge').forEach(badge => {
    badge.textContent = count;
    badge.style.display = count === 0 ? 'none' : 'flex';
  });
}

/* Add an item to the cart (or increase quantity if already there) */
function addToCart(id, name, price, emoji, category = '') {
  const existing = cart.find(item => item.id === id);
  if (existing) {
    existing.qty += 1; // Already in cart → just increase quantity
  } else {
    cart.push({ id, name, price, emoji, category, qty: 1 }); // New item
  }
  saveCart();
  updateCartBadges();
  showToast(`🛒 ${name} added to cart!`);
}

/* Remove an item completely from the cart */
function removeFromCart(id) {
  cart = cart.filter(item => item.id !== id);
  saveCart();
  updateCartBadges();
  renderCartPage(); // Re-render if on cart page
}

/* Change quantity of a specific cart item */
function changeQty(id, delta) {
  const item = cart.find(i => i.id === id);
  if (!item) return;
  item.qty += delta;
  if (item.qty <= 0) {
    removeFromCart(id); // Remove if quantity reaches 0
    return;
  }
  saveCart();
  renderCartPage();
}

// =============================================
// TOAST NOTIFICATION
// =============================================

/* Show a small popup message at the bottom-right */
function showToast(message) {
  let toast = document.getElementById('fd-toast');
  if (!toast) {
    toast = document.createElement('div');
    toast.id = 'fd-toast';
    toast.className = 'toast';
    document.body.appendChild(toast);
  }
  toast.innerHTML = `<span class="toast-icon">✅</span> ${message}`;
  toast.classList.add('show');
  setTimeout(() => toast.classList.remove('show'), 3000); // Hide after 3s
}

// =============================================
// NAVBAR
// =============================================

function initNavbar() {
  const toggle = document.getElementById('nav-toggle');
  const mobileMenu = document.getElementById('mobile-menu');
  const navbar = document.querySelector('.navbar');

  // Mobile hamburger menu toggle
  if (toggle && mobileMenu) {
    toggle.addEventListener('click', () => {
      toggle.classList.toggle('active');
      mobileMenu.classList.toggle('open');
    });
  }

  // Close mobile menu when clicking a link
  document.querySelectorAll('.mobile-menu a').forEach(link => {
    link.addEventListener('click', () => {
      toggle?.classList.remove('active');
      mobileMenu?.classList.remove('open');
    });
  });

  // Add shadow to navbar when user scrolls down
  window.addEventListener('scroll', () => {
    if (navbar) {
      navbar.classList.toggle('scrolled', window.scrollY > 20);
    }
    // Show/hide scroll-to-top button
    const scrollBtn = document.getElementById('scroll-top');
    if (scrollBtn) {
      scrollBtn.classList.toggle('visible', window.scrollY > 300);
    }
  });

  // Update cart badge count on load
  updateCartBadges();
}

// =============================================
// HERO SECTION SEARCH
// =============================================

function initHeroSearch() {
  const searchBtn = document.getElementById('hero-search-btn');
  const searchInput = document.getElementById('hero-search-input');
  if (!searchBtn || !searchInput) return;

  searchBtn.addEventListener('click', () => {
    const query = searchInput.value.trim();
    if (query) {
      window.location.href = `menu.html?q=${encodeURIComponent(query)}`;
    }
  });

  searchInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') searchBtn.click();
  });
}

// =============================================
// CATEGORY CARDS (Homepage)
// =============================================

function initCategories() {
  const cards = document.querySelectorAll('.category-card');
  cards.forEach(card => {
    card.addEventListener('click', () => {
      cards.forEach(c => c.classList.remove('active'));
      card.classList.add('active');
      const category = card.dataset.category;
      if (category) {
        window.location.href = `menu.html?cat=${encodeURIComponent(category)}`;
      }
    });
  });
}

// =============================================
// FAVORITE BUTTON TOGGLE
// =============================================

function initFavorites() {
  document.querySelectorAll('.fav-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      btn.classList.toggle('active');
      btn.textContent = btn.classList.contains('active') ? '❤️' : '🤍';
    });
  });
}

// =============================================
// ADD TO CART BUTTONS (Food Cards)
// =============================================

function initAddToCartButtons() {
  document.querySelectorAll('.add-cart-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const id = btn.dataset.id;
      const name = btn.dataset.name;
      const price = parseFloat(btn.dataset.price);
      const emoji = btn.dataset.emoji || '🍽️';
      const category = btn.dataset.category || '';
      if (id && name && price) {
        addToCart(id, name, price, emoji, category);
        // Animate the button briefly
        btn.style.transform = 'scale(1.3) rotate(10deg)';
        setTimeout(() => btn.style.transform = '', 300);
      }
    });
  });
}

// =============================================
// MENU PAGE - SEARCH & FILTER
// =============================================

function initMenuPage() {
  const searchInput = document.getElementById('menu-search');
  const filterChips = document.querySelectorAll('.filter-chip');
  const sidebarItems = document.querySelectorAll('.sidebar-cat-item');
  const foodCards = document.querySelectorAll('.menu-food-card');

  let activeCategory = 'all'; // Currently selected category
  let searchQuery = '';       // Current search text

  /* Filter food cards based on category and search query */
  function applyFilter() {
    foodCards.forEach(card => {
      const cat = card.dataset.category || '';
      const name = (card.dataset.name || '').toLowerCase();
      const matchesCat = activeCategory === 'all' || cat === activeCategory;
      const matchesSearch = name.includes(searchQuery);
      card.style.display = matchesCat && matchesSearch ? 'block' : 'none';
    });
  }

  // Search input event
  if (searchInput) {
    searchInput.addEventListener('input', () => {
      searchQuery = searchInput.value.toLowerCase().trim();
      applyFilter();
    });
  }

  // Filter chip buttons (e.g. "Trending", "Vegetarian")
  filterChips.forEach(chip => {
    chip.addEventListener('click', () => {
      filterChips.forEach(c => c.classList.remove('active'));
      chip.classList.add('active');
    });
  });

  // Sidebar category items
  sidebarItems.forEach(item => {
    item.addEventListener('click', () => {
      sidebarItems.forEach(i => i.classList.remove('active'));
      item.classList.add('active');
      activeCategory = item.dataset.category || 'all';
      applyFilter();
    });
  });

  // Check for URL query params (from homepage search/category click)
  const urlParams = new URLSearchParams(window.location.search);
  const urlCat = urlParams.get('cat');
  const urlQ = urlParams.get('q');

  if (urlCat) {
    activeCategory = urlCat;
    sidebarItems.forEach(item => {
      if (item.dataset.category === urlCat) {
        item.classList.add('active');
        sidebarItems.forEach(i => i !== item && i.classList.remove('active'));
      }
    });
  }

  if (urlQ && searchInput) {
    searchInput.value = urlQ;
    searchQuery = urlQ.toLowerCase();
  }

  applyFilter();
}

// =============================================
// CART PAGE - RENDER & TOTALS
// =============================================

function renderCartPage() {
  const cartList = document.getElementById('cart-items-list');
  const cartSummary = document.getElementById('cart-summary-section');
  const emptySection = document.getElementById('cart-empty');
  if (!cartList) return;

  // Delivery fee and tax constants
  const DELIVERY_FEE = cart.length > 0 ? 150 : 0;  // Rs. 150 delivery fee
  const TAX_RATE = 0.08;

  if (cart.length === 0) {
    // Show empty cart state
    cartList.innerHTML = '';
    if (emptySection) emptySection.style.display = 'block';
    if (cartSummary) cartSummary.style.display = 'none';
  } else {
    if (emptySection) emptySection.style.display = 'none';
    if (cartSummary) cartSummary.style.display = 'block';

    // Render each cart item
    cartList.innerHTML = cart.map(item => `
      <div class="cart-item animate-fade-up" id="cart-item-${item.id}">
        <div class="cart-item-img">${item.emoji}</div>
        <div class="cart-item-info">
          <div class="cart-item-name">${item.name}</div>
          <div class="cart-item-desc">${item.category}</div>
          <div class="cart-item-price">Rs. ${(item.price * item.qty).toFixed(0)}</div>
        </div>
        <div class="cart-item-controls">
          <div class="qty-controls">
            <button class="qty-btn" onclick="changeQty('${item.id}', -1)">−</button>
            <div class="qty-display">${item.qty}</div>
            <button class="qty-btn" onclick="changeQty('${item.id}', 1)">+</button>
          </div>
          <button class="remove-btn" onclick="removeFromCart('${item.id}')">🗑 Remove</button>
        </div>
      </div>
    `).join('');
  }

  // Update cart counter badge
  const countBadge = document.getElementById('cart-count-text');
  if (countBadge) countBadge.textContent = `${getCartCount()} items`;

  // Calculate and update totals
  const subtotal = getCartTotal();
  const tax = subtotal * TAX_RATE;
  const total = subtotal + tax + DELIVERY_FEE;

  const el = (id) => document.getElementById(id);
  if (el('cart-subtotal')) el('cart-subtotal').textContent = `Rs. ${subtotal.toFixed(0)}`;
  if (el('cart-tax')) el('cart-tax').textContent = `Rs. ${tax.toFixed(0)}`;
  if (el('cart-delivery')) el('cart-delivery').textContent = DELIVERY_FEE === 0 ? 'Free' : `Rs. ${DELIVERY_FEE}`;
  if (el('cart-total')) el('cart-total').textContent = `Rs. ${total.toFixed(0)}`;

  updateCartBadges();
}

// =============================================
// PAYMENT PAGE
// =============================================

function initPaymentPage() {
  // Render order summary on payment page
  const summaryList = document.getElementById('payment-order-items');
  if (summaryList) {
    if (cart.length === 0) {
      summaryList.innerHTML = '<p style="color:var(--text-light);font-size:0.88rem;">Your cart is empty.</p>';
    } else {
      summaryList.innerHTML = cart.map(item => `
        <div class="summary-row">
          <span>${item.emoji} ${item.name} x${item.qty}</span>
          <span>Rs. ${(item.price * item.qty).toFixed(0)}</span>
        </div>
      `).join('');
    }
  }

  // Update totals on payment page
  const subtotal = getCartTotal();
  const tax = subtotal * 0.08;
  const delivery = cart.length > 0 ? 150 : 0;
  const total = subtotal + tax + delivery;

  const el = (id) => document.getElementById(id);
  if (el('pay-subtotal')) el('pay-subtotal').textContent = `Rs. ${subtotal.toFixed(0)}`;
  if (el('pay-delivery')) el('pay-delivery').textContent = delivery === 0 ? 'Free' : `Rs. ${delivery}`;
  if (el('pay-total')) el('pay-total').textContent = `Rs. ${total.toFixed(0)}`;

  // Payment method radio buttons
  document.querySelectorAll('.payment-option').forEach(option => {
    option.addEventListener('click', () => {
      document.querySelectorAll('.payment-option').forEach(o => o.classList.remove('selected'));
      option.classList.add('selected');
      option.querySelector('input[type="radio"]').checked = true;
    });
  });

  // Place Order button
  const placeOrderBtn = document.getElementById('place-order-btn');
  if (placeOrderBtn) {
    placeOrderBtn.addEventListener('click', () => {
      if (validatePaymentForm()) {
        cart = [];
        saveCart();
        updateCartBadges();
        showToast('🎉 Order placed successfully!');
        setTimeout(() => window.location.href = 'tracking.html', 1200);
      }
    });
  }
}

/* Validate all required fields in the payment form */
function validatePaymentForm() {
  const required = ['pay-name', 'pay-email', 'pay-phone', 'pay-address', 'pay-city', 'pay-zip'];
  let valid = true;

  required.forEach(id => {
    const input = document.getElementById(id);
    const error = document.getElementById(`${id}-error`);
    if (input && !input.value.trim()) {
      input.classList.add('error');
      if (error) error.classList.add('show');
      valid = false;
    } else if (input) {
      input.classList.remove('error');
      if (error) error.classList.remove('show');
    }
  });

  if (!valid) showToast('⚠️ Please fill all required fields.');
  return valid;
}

// =============================================
// LOGIN & REGISTER FORMS
// =============================================

function initAuthForms() {
  // Login form submission
  const loginForm = document.getElementById('login-form');
  if (loginForm) {
    loginForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const email = document.getElementById('login-email').value;
      const pass = document.getElementById('login-pass').value;
      if (email && pass) {
        showToast('✅ Logged in successfully!');
        setTimeout(() => window.location.href = 'index.html', 1200);
      } else {
        showToast('⚠️ Please enter email and password.');
      }
    });
  }

  // Register form submission
  const registerForm = document.getElementById('register-form');
  if (registerForm) {
    registerForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const pass = document.getElementById('reg-pass').value;
      const confirm = document.getElementById('reg-confirm').value;
      if (pass !== confirm) {
        showToast('⚠️ Passwords do not match!');
        return;
      }
      showToast('🎉 Account created! Redirecting...');
      setTimeout(() => window.location.href = 'index.html', 1200);
    });
  }
}

// =============================================
// RESTAURANTS PAGE - FILTER
// =============================================

function initRestaurantsFilter() {
  const filterChips = document.querySelectorAll('.rest-filter-chip');
  const cards = document.querySelectorAll('.restaurant-card');

  filterChips.forEach(chip => {
    chip.addEventListener('click', () => {
      filterChips.forEach(c => c.classList.remove('active'));
      chip.classList.add('active');
      const filter = chip.dataset.filter;

      cards.forEach(card => {
        if (filter === 'all' || card.dataset.type === filter) {
          card.style.display = 'block';
        } else {
          card.style.display = 'none';
        }
      });
    });
  });
}

// =============================================
// TRACKING PAGE - ANIMATED PROGRESS
// =============================================

function initTrackingPage() {
  // Animate progress bar to 66% (on-the-way status)
  setTimeout(() => {
    const progressFill = document.getElementById('delivery-progress-fill');
    if (progressFill) progressFill.style.width = '66%';
  }, 500);

  // Simulate order progress updates
  const progressMessages = [
    { time: 2000, msg: '🔥 Your food is being prepared!' },
    { time: 5000, msg: '🛵 Rider has picked up your order!' },
    { time: 8000, msg: '📍 Rider is 2km away from you!' },
  ];

  progressMessages.forEach(({ time, msg }) => {
    setTimeout(() => showToast(msg), time);
  });
}

// =============================================
// NEWSLETTER
// =============================================

function initNewsletter() {
  const form = document.getElementById('newsletter-form');
  if (!form) return;
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const email = form.querySelector('input[type="email"]').value;
    if (email) {
      showToast('📧 Subscribed successfully!');
      form.reset();
    }
  });
}

// =============================================
// SCROLL TO TOP
// =============================================

function initScrollTop() {
  const btn = document.getElementById('scroll-top');
  if (btn) {
    btn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
  }
}

// =============================================
// INTERSECTION OBSERVER - FADE IN ON SCROLL
// =============================================

function initScrollAnimations() {
  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.style.opacity = '1';
          entry.target.style.transform = 'translateY(0)';
        }
      });
    },
    { threshold: 0.1 }
  );

  // Apply fade-in effect to all food and restaurant cards
  document.querySelectorAll('.food-card, .restaurant-card, .testimonial-card').forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(20px)';
    el.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
    observer.observe(el);
  });
}

// =============================================
// SMOOTH SCROLL FOR ANCHOR LINKS
// =============================================

function initSmoothScroll() {
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
      const target = document.querySelector(this.getAttribute('href'));
      if (target) {
        e.preventDefault();
        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
  });
}

// =============================================
// MAIN INIT - RUNS ON PAGE LOAD
// =============================================

document.addEventListener('DOMContentLoaded', () => {
  /* Initialize features shared across all pages */
  initNavbar();
  initSmoothScroll();
  initScrollTop();
  initScrollAnimations();

  /* Detect which page we're on and initialize page-specific features */
  const page = document.body.dataset.page;

  if (page === 'home') {
    initHeroSearch();
    initCategories();
    initFavorites();
    initAddToCartButtons();
    initNewsletter();
  }

  if (page === 'menu') {
    initMenuPage();
    initFavorites();
    initAddToCartButtons();
  }

  if (page === 'cart') {
    renderCartPage(); // Initial render of cart items
  }

  if (page === 'payment') {
    initPaymentPage();
  }

  if (page === 'auth') {
    initAuthForms();
  }

  if (page === 'restaurants') {
    initRestaurantsFilter();
  }

  if (page === 'tracking') {
    initTrackingPage();
  }
});


// =============================================
// API SERVICE LAYER — Backend Integration Ready
// Change BASE_URL to your Flask server address
// =============================================

const API = {
  BASE_URL: 'http://127.0.0.1:5000',

  /* Generic fetch wrapper with error handling */
  async request(endpoint, method = 'GET', body = null) {
    const options = {
      method,
      headers: { 'Content-Type': 'application/json' },
    };
    if (body) options.body = JSON.stringify(body);
    try {
      const res = await fetch(`${this.BASE_URL}${endpoint}`, options);
      const data = await res.json();
      if (!data.success) throw new Error(data.error || 'Request failed');
      return data.data;
    } catch (err) {
      console.error(`API Error [${method} ${endpoint}]:`, err.message);
      throw err;
    }
  },

  /* AUTH */
  login:    (email, password)   => API.request('/api/users/login', 'POST', { email, password }),
  register: (name, email, pass) => API.request('/api/users', 'POST', { name, email, password: pass }),

  /* RESTAURANTS */
  getRestaurants: () => API.request('/api/restaurants/active'),
  getRestaurant:  (id) => API.request(`/api/restaurants/${id}`),

  /* MENU */
  getMenuItems:      ()   => API.request('/api/menu-items'),
  getMenuByRestaurant:(id) => API.request(`/api/menu-items/restaurant/${id}`),

  /* CART */
  getCart:    (userId) => API.request(`/api/cart/user/${userId}`),
  addToCart:  (data)   => API.request('/api/cart', 'POST', data),
  updateCart: (id, qty) => API.request(`/api/cart/${id}`, 'PUT', { quantity: qty }),
  removeCart: (id)     => API.request(`/api/cart/${id}`, 'DELETE'),
  clearCart:  (userId) => API.request(`/api/cart/user/${userId}/clear`, 'DELETE'),

  /* ORDERS */
  placeOrder:   (data)    => API.request('/api/orders', 'POST', data),
  getOrders:    (userId)  => API.request(`/api/orders/user/${userId}`),
  getOrder:     (orderId) => API.request(`/api/orders/${orderId}`),
  advanceOrder: (orderId) => API.request(`/api/orders/${orderId}/advance`, 'POST'),

  /* TRACKING */
  getTracking: (orderId) => API.request(`/api/order-tracking/order/${orderId}`),

  /* PAYMENTS */
  getPaymentMethods: () => API.request('/api/payment-methods'),
  getPayment:        (orderId) => API.request(`/api/payments/order/${orderId}`),
};

// =============================================
// SESSION HELPERS
// =============================================

function getLoggedInUser() {
  try { return JSON.parse(localStorage.getItem('fooddash-user')); }
  catch { return null; }
}

function setLoggedInUser(user) {
  localStorage.setItem('fooddash-user', JSON.stringify(user));
}

function logoutUser() {
  localStorage.removeItem('fooddash-user');
  window.location.href = 'login.html';
}
