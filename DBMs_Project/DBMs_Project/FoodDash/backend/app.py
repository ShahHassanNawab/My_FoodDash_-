"""
app.py
------
FoodDash Backend — Flask entry point.

Run with:
    python app.py

The server starts on http://127.0.0.1:5000
"""

import os
from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Load .env before anything else
load_dotenv()

# ── Import all route blueprints ────────────────────────────────────────────────
from routes.users_routes        import users_bp
from routes.restaurants_routes  import restaurants_bp
from routes.menu_items_routes   import menu_items_bp
from routes.orders_routes       import orders_bp
from routes.order_items_routes  import order_items_bp
from routes.cart_routes         import cart_bp
from routes.delivery_routes     import delivery_bp
from routes.payments_routes     import payment_methods_bp, payments_bp
from routes.tracking_routes     import tracking_bp


def create_app():
    app = Flask(__name__)

    # Allow requests from any origin — required for GitHub Pages / Vercel frontend
    # Explicit supports_credentials=False is correct here (no cookies/sessions used)
    CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=False)

    # ── Register all blueprints ────────────────────────────────────────────────
    app.register_blueprint(users_bp)
    app.register_blueprint(restaurants_bp)
    app.register_blueprint(menu_items_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(order_items_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(delivery_bp)
    app.register_blueprint(payment_methods_bp)
    app.register_blueprint(payments_bp)
    app.register_blueprint(tracking_bp)

    # ── Health check endpoint ──────────────────────────────────────────────────
    @app.route("/", methods=["GET"])
    def health_check():
        return jsonify({
            "success": True,
            "message": "FoodDash API is running",
            "version": "1.0.0",
            "endpoints": {
                "users":           "/api/users",
                "restaurants":     "/api/restaurants",
                "menu_items":      "/api/menu-items",
                "orders":          "/api/orders",
                "order_items":     "/api/order-items",
                "cart":            "/api/cart",
                "delivery":        "/api/delivery-details",
                "payment_methods": "/api/payment-methods",
                "payments":        "/api/payments",
                "tracking":        "/api/order-tracking",
            }
        })

    # ── Global error handlers ──────────────────────────────────────────────────
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"success": False, "error": "Endpoint not found"}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"success": False, "error": "Method not allowed"}), 405

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({"success": False, "error": "Internal server error"}), 500

    @app.errorhandler(RuntimeError)
    def handle_runtime_error(e):
        return jsonify({"success": False, "error": str(e)}), 500

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", 5000)),
        debug=True          # Set to False in production
    )
