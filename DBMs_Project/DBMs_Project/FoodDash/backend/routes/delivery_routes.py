"""
routes/delivery_routes.py
---------------------------
REST endpoints for the delivery_details table.

  GET    /api/delivery-details                      → all records
  GET    /api/delivery-details/<id>                 → single record
  GET    /api/delivery-details/order/<order_id>     → by order
  POST   /api/delivery-details                      → create
  PUT    /api/delivery-details/<id>                 → update
  DELETE /api/delivery-details/<id>                 → delete
"""

from flask import Blueprint, request
from controllers import delivery_controller as ctrl
from utils.response import success, error

delivery_bp = Blueprint("delivery", __name__, url_prefix="/api/delivery-details")


@delivery_bp.route("", methods=["GET"])
def list_delivery_details():
    return success(ctrl.get_all_delivery_details())


@delivery_bp.route("/order/<string:order_id>", methods=["GET"])
def get_by_order(order_id):
    detail = ctrl.get_delivery_by_order(order_id)
    if not detail:
        return error("Delivery details not found for this order", 404)
    return success(detail)


@delivery_bp.route("/<int:detail_id>", methods=["GET"])
def get_delivery_detail(detail_id):
    detail = ctrl.get_delivery_by_id(detail_id)
    if not detail:
        return error("Delivery details not found", 404)
    return success(detail)


@delivery_bp.route("", methods=["POST"])
def create_delivery():
    data = request.get_json(silent=True) or {}
    detail, err = ctrl.create_delivery_details(data)
    if err:
        return error(err, 400)
    return success(detail, 201)


@delivery_bp.route("/<int:detail_id>", methods=["PUT"])
def update_delivery(detail_id):
    data = request.get_json(silent=True) or {}
    detail, err = ctrl.update_delivery_details(detail_id, data)
    if err:
        status = 404 if "not found" in err.lower() else 400
        return error(err, status)
    return success(detail)


@delivery_bp.route("/<int:detail_id>", methods=["DELETE"])
def delete_delivery(detail_id):
    deleted, err = ctrl.delete_delivery_details(detail_id)
    if err:
        return error(err, 400)
    if not deleted:
        return error("Delivery details not found", 404)
    return success({"message": f"Delivery details {detail_id} deleted successfully"})
