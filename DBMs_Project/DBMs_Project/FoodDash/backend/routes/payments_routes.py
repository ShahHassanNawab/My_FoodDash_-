"""
routes/payments_routes.py
---------------------------
REST endpoints for payments and payment_methods tables.

Payment Methods:
  GET    /api/payment-methods           → all methods
  GET    /api/payment-methods/<id>      → single method
  POST   /api/payment-methods           → create method
  PUT    /api/payment-methods/<id>      → update method
  DELETE /api/payment-methods/<id>      → delete method

Payments:
  GET    /api/payments                  → all payments
  GET    /api/payments/<id>             → single payment
  GET    /api/payments/order/<order_id> → payment for an order
  POST   /api/payments                  → create payment
  PUT    /api/payments/<id>             → update payment
  DELETE /api/payments/<id>             → delete payment
"""

from flask import Blueprint, request
from controllers import payments_controller as ctrl
from utils.response import success, error

# ── Payment Methods Blueprint ──────────────────────────────────────────────────
payment_methods_bp = Blueprint("payment_methods", __name__, url_prefix="/api/payment-methods")


@payment_methods_bp.route("", methods=["GET"])
def list_payment_methods():
    return success(ctrl.get_all_payment_methods())


@payment_methods_bp.route("/<int:method_id>", methods=["GET"])
def get_payment_method(method_id):
    method = ctrl.get_payment_method_by_id(method_id)
    if not method:
        return error("Payment method not found", 404)
    return success(method)


@payment_methods_bp.route("", methods=["POST"])
def create_payment_method():
    data = request.get_json(silent=True) or {}
    method, err = ctrl.create_payment_method(data)
    if err:
        return error(err, 400)
    return success(method, 201)


@payment_methods_bp.route("/<int:method_id>", methods=["PUT"])
def update_payment_method(method_id):
    data = request.get_json(silent=True) or {}
    method, err = ctrl.update_payment_method(method_id, data)
    if err:
        status = 404 if "not found" in err.lower() else 400
        return error(err, status)
    return success(method)


@payment_methods_bp.route("/<int:method_id>", methods=["DELETE"])
def delete_payment_method(method_id):
    deleted, err = ctrl.delete_payment_method(method_id)
    if err:
        return error(err, 400)
    if not deleted:
        return error("Payment method not found", 404)
    return success({"message": f"Payment method {method_id} deleted successfully"})


# ── Payments Blueprint ─────────────────────────────────────────────────────────
payments_bp = Blueprint("payments", __name__, url_prefix="/api/payments")


@payments_bp.route("", methods=["GET"])
def list_payments():
    return success(ctrl.get_all_payments())


@payments_bp.route("/order/<string:order_id>", methods=["GET"])
def get_payment_by_order(order_id):
    payment = ctrl.get_payment_by_order(order_id)
    if not payment:
        return error("Payment not found for this order", 404)
    return success(payment)


@payments_bp.route("/<int:payment_id>", methods=["GET"])
def get_payment(payment_id):
    payment = ctrl.get_payment_by_id(payment_id)
    if not payment:
        return error("Payment not found", 404)
    return success(payment)


@payments_bp.route("", methods=["POST"])
def create_payment():
    data = request.get_json(silent=True) or {}
    payment, err = ctrl.create_payment(data)
    if err:
        return error(err, 400)
    return success(payment, 201)


@payments_bp.route("/<int:payment_id>", methods=["PUT"])
def update_payment(payment_id):
    data = request.get_json(silent=True) or {}
    payment, err = ctrl.update_payment(payment_id, data)
    if err:
        status = 404 if "not found" in err.lower() else 400
        return error(err, status)
    return success(payment)


@payments_bp.route("/<int:payment_id>", methods=["DELETE"])
def delete_payment(payment_id):
    deleted, err = ctrl.delete_payment(payment_id)
    if err:
        return error(err, 400)
    if not deleted:
        return error("Payment not found", 404)
    return success({"message": f"Payment {payment_id} deleted successfully"})
