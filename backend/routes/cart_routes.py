"""
routes/cart_routes.py
-----------------------
REST endpoints for the cart_items table.

  GET    /api/cart                      → all cart items (admin)
  GET    /api/cart/user/<user_id>       → cart for a specific user
  GET    /api/cart/<id>                 → single cart item
  POST   /api/cart                      → add to cart (via SP)
  PUT    /api/cart/<id>                 → update quantity
  DELETE /api/cart/<id>                 → remove single item
  DELETE /api/cart/user/<user_id>/clear → clear entire cart
"""

from flask import Blueprint, request
from controllers import cart_controller as ctrl
from utils.response import success, error

cart_bp = Blueprint("cart", __name__, url_prefix="/api/cart")


@cart_bp.route("", methods=["GET"])
def list_all_cart_items():
    return success(ctrl.get_all_cart_items())


@cart_bp.route("/user/<int:user_id>", methods=["GET"])
def get_user_cart(user_id):
    return success(ctrl.get_cart_by_user(user_id))


@cart_bp.route("/<int:item_id>", methods=["GET"])
def get_cart_item(item_id):
    item = ctrl.get_cart_item_by_id(item_id)
    if not item:
        return error("Cart item not found", 404)
    return success(item)


@cart_bp.route("", methods=["POST"])
def add_to_cart():
    data = request.get_json(silent=True) or {}
    cart, err = ctrl.add_to_cart(data)
    if err:
        return error(err, 400)
    return success(cart, 201)


@cart_bp.route("/<int:item_id>", methods=["PUT"])
def update_cart_item(item_id):
    data = request.get_json(silent=True) or {}
    item, err = ctrl.update_cart_item(item_id, data)
    if err:
        status = 404 if "not found" in err.lower() else 400
        return error(err, status)
    return success(item)


@cart_bp.route("/<int:item_id>", methods=["DELETE"])
def delete_cart_item(item_id):
    deleted, err = ctrl.delete_cart_item(item_id)
    if err:
        return error(err, 400)
    if not deleted:
        return error("Cart item not found", 404)
    return success({"message": "Item removed from cart"})


@cart_bp.route("/user/<int:user_id>/clear", methods=["DELETE"])
def clear_user_cart(user_id):
    ok, err = ctrl.clear_cart(user_id)
    if err:
        return error(err, 400)
    return success({"message": f"Cart cleared for user {user_id}"})
