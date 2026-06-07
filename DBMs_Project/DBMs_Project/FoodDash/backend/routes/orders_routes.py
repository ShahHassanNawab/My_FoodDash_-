"""
routes/orders_routes.py
-------------------------
REST endpoints for the orders table.

  GET    /api/orders                    → all orders
  GET    /api/orders/<id>               → single order
  GET    /api/orders/user/<user_id>     → orders by user (via SP)
  POST   /api/orders                    → place order (via SP)
  POST   /api/orders/<id>/advance       → advance to next step (via SP)
  PUT    /api/orders/<id>               → update order status
  DELETE /api/orders/<id>               → delete order
"""

from flask import Blueprint, request
from controllers import orders_controller as ctrl
from utils.response import success, error

orders_bp = Blueprint("orders", __name__, url_prefix="/api/orders")


@orders_bp.route("", methods=["GET"])
def list_orders():
    return success(ctrl.get_all_orders())


@orders_bp.route("/user/<int:user_id>", methods=["GET"])
def list_orders_by_user(user_id):
    return success(ctrl.get_orders_by_user(user_id))


@orders_bp.route("/<string:order_id>", methods=["GET"])
def get_order(order_id):
    order = ctrl.get_order_by_id(order_id)
    if not order:
        return error("Order not found", 404)
    return success(order)


@orders_bp.route("", methods=["POST"])
def place_order():
    data = request.get_json(silent=True) or {}
    order, err = ctrl.place_order(data)
    if err:
        return error(err, 400)
    return success(order, 201)


@orders_bp.route("/<string:order_id>/advance", methods=["POST"])
def advance_order(order_id):
    order, err = ctrl.advance_order(order_id)
    if err:
        return error(err, 400)
    if not order:
        return error("Order not found", 404)
    return success(order)


@orders_bp.route("/<string:order_id>", methods=["PUT"])
def update_order(order_id):
    data = request.get_json(silent=True) or {}
    order, err = ctrl.update_order_status(order_id, data)
    if err:
        status = 404 if "not found" in err.lower() else 400
        return error(err, status)
    return success(order)


@orders_bp.route("/<string:order_id>", methods=["DELETE"])
def delete_order(order_id):
    deleted, err = ctrl.delete_order(order_id)
    if err:
        return error(err, 400)
    if not deleted:
        return error("Order not found", 404)
    return success({"message": f"Order {order_id} deleted successfully"})
