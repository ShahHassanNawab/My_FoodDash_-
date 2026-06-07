"""
routes/order_items_routes.py
------------------------------
REST endpoints for the order_items table.

  GET    /api/order-items                   → all order items
  GET    /api/order-items/<id>              → single order item
  GET    /api/order-items/order/<order_id>  → items for one order
  POST   /api/order-items                   → create order item
  PUT    /api/order-items/<id>              → update order item
  DELETE /api/order-items/<id>              → delete order item
"""

from flask import Blueprint, request
from controllers import order_items_controller as ctrl
from utils.response import success, error

order_items_bp = Blueprint("order_items", __name__, url_prefix="/api/order-items")


@order_items_bp.route("", methods=["GET"])
def list_order_items():
    return success(ctrl.get_all_order_items())


@order_items_bp.route("/order/<string:order_id>", methods=["GET"])
def list_by_order(order_id):
    return success(ctrl.get_items_by_order(order_id))


@order_items_bp.route("/<int:item_id>", methods=["GET"])
def get_order_item(item_id):
    item = ctrl.get_order_item_by_id(item_id)
    if not item:
        return error("Order item not found", 404)
    return success(item)


@order_items_bp.route("", methods=["POST"])
def create_order_item():
    data = request.get_json(silent=True) or {}
    item, err = ctrl.create_order_item(data)
    if err:
        return error(err, 400)
    return success(item, 201)


@order_items_bp.route("/<int:item_id>", methods=["PUT"])
def update_order_item(item_id):
    data = request.get_json(silent=True) or {}
    item, err = ctrl.update_order_item(item_id, data)
    if err:
        status = 404 if "not found" in err.lower() else 400
        return error(err, status)
    return success(item)


@order_items_bp.route("/<int:item_id>", methods=["DELETE"])
def delete_order_item(item_id):
    deleted, err = ctrl.delete_order_item(item_id)
    if err:
        return error(err, 400)
    if not deleted:
        return error("Order item not found", 404)
    return success({"message": f"Order item {item_id} deleted successfully"})
