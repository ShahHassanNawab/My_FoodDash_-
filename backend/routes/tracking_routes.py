"""
routes/tracking_routes.py
---------------------------
REST endpoints for the order_tracking table.

  GET    /api/order-tracking                        → all entries
  GET    /api/order-tracking/<id>                   → single entry
  GET    /api/order-tracking/order/<order_id>       → timeline for one order
  POST   /api/order-tracking                        → create entry
  PUT    /api/order-tracking/<id>                   → update entry
  DELETE /api/order-tracking/<id>                   → delete entry
"""

from flask import Blueprint, request
from controllers import tracking_controller as ctrl
from utils.response import success, error

tracking_bp = Blueprint("tracking", __name__, url_prefix="/api/order-tracking")


@tracking_bp.route("", methods=["GET"])
def list_tracking():
    return success(ctrl.get_all_tracking())


@tracking_bp.route("/order/<string:order_id>", methods=["GET"])
def get_order_timeline(order_id):
    return success(ctrl.get_tracking_by_order(order_id))


@tracking_bp.route("/<int:tracking_id>", methods=["GET"])
def get_tracking_entry(tracking_id):
    entry = ctrl.get_tracking_by_id(tracking_id)
    if not entry:
        return error("Tracking entry not found", 404)
    return success(entry)


@tracking_bp.route("", methods=["POST"])
def create_tracking():
    data = request.get_json(silent=True) or {}
    entry, err = ctrl.create_tracking_entry(data)
    if err:
        return error(err, 400)
    return success(entry, 201)


@tracking_bp.route("/<int:tracking_id>", methods=["PUT"])
def update_tracking(tracking_id):
    data = request.get_json(silent=True) or {}
    entry, err = ctrl.update_tracking_entry(tracking_id, data)
    if err:
        status = 404 if "not found" in err.lower() else 400
        return error(err, status)
    return success(entry)


@tracking_bp.route("/<int:tracking_id>", methods=["DELETE"])
def delete_tracking(tracking_id):
    deleted, err = ctrl.delete_tracking_entry(tracking_id)
    if err:
        return error(err, 400)
    if not deleted:
        return error("Tracking entry not found", 404)
    return success({"message": f"Tracking entry {tracking_id} deleted successfully"})
