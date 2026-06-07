"""
routes/menu_items_routes.py
-----------------------------
REST endpoints for the menu_items table.

  GET    /api/menu-items                              → all items
  GET    /api/menu-items/<id>                         → single item
  GET    /api/menu-items/restaurant/<restaurant_id>   → items by restaurant
  POST   /api/menu-items                              → create item
  PUT    /api/menu-items/<id>                         → update item
  DELETE /api/menu-items/<id>                         → delete item
"""

from flask import Blueprint, request
from controllers import menu_items_controller as ctrl
from utils.response import success, error

menu_items_bp = Blueprint("menu_items", __name__, url_prefix="/api/menu-items")


@menu_items_bp.route("", methods=["GET"])
def list_menu_items():
    return success(ctrl.get_all_menu_items())


@menu_items_bp.route("/restaurant/<int:restaurant_id>", methods=["GET"])
def list_by_restaurant(restaurant_id):
    return success(ctrl.get_menu_by_restaurant(restaurant_id))


@menu_items_bp.route("/<int:item_id>", methods=["GET"])
def get_menu_item(item_id):
    item = ctrl.get_menu_item_by_id(item_id)
    if not item:
        return error("Menu item not found", 404)
    return success(item)


@menu_items_bp.route("", methods=["POST"])
def create_menu_item():
    data = request.get_json(silent=True) or {}
    item, err = ctrl.create_menu_item(data)
    if err:
        return error(err, 400)
    return success(item, 201)


@menu_items_bp.route("/<int:item_id>", methods=["PUT"])
def update_menu_item(item_id):
    data = request.get_json(silent=True) or {}
    item, err = ctrl.update_menu_item(item_id, data)
    if err:
        status = 404 if "not found" in err.lower() else 400
        return error(err, status)
    return success(item)


@menu_items_bp.route("/<int:item_id>", methods=["DELETE"])
def delete_menu_item(item_id):
    deleted, err = ctrl.delete_menu_item(item_id)
    if err:
        return error(err, 400)
    if not deleted:
        return error("Menu item not found", 404)
    return success({"message": f"Menu item {item_id} deleted successfully"})
