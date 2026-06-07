"""
routes/restaurants_routes.py
------------------------------
REST endpoints for the restaurants table.

  GET    /api/restaurants           → all restaurants
  GET    /api/restaurants/active    → active restaurants only
  GET    /api/restaurants/<id>      → single restaurant
  POST   /api/restaurants           → create restaurant
  PUT    /api/restaurants/<id>      → update restaurant
  DELETE /api/restaurants/<id>      → delete restaurant
"""

from flask import Blueprint, request
from controllers import restaurants_controller as ctrl
from utils.response import success, error

restaurants_bp = Blueprint("restaurants", __name__, url_prefix="/api/restaurants")


@restaurants_bp.route("", methods=["GET"])
def list_restaurants():
    return success(ctrl.get_all_restaurants())


@restaurants_bp.route("/active", methods=["GET"])
def list_active_restaurants():
    return success(ctrl.get_active_restaurants())


@restaurants_bp.route("/<int:restaurant_id>", methods=["GET"])
def get_restaurant(restaurant_id):
    restaurant = ctrl.get_restaurant_by_id(restaurant_id)
    if not restaurant:
        return error("Restaurant not found", 404)
    return success(restaurant)


@restaurants_bp.route("", methods=["POST"])
def create_restaurant():
    data = request.get_json(silent=True) or {}
    restaurant, err = ctrl.create_restaurant(data)
    if err:
        return error(err, 400)
    return success(restaurant, 201)


@restaurants_bp.route("/<int:restaurant_id>", methods=["PUT"])
def update_restaurant(restaurant_id):
    data = request.get_json(silent=True) or {}
    restaurant, err = ctrl.update_restaurant(restaurant_id, data)
    if err:
        status = 404 if "not found" in err.lower() else 400
        return error(err, status)
    return success(restaurant)


@restaurants_bp.route("/<int:restaurant_id>", methods=["DELETE"])
def delete_restaurant(restaurant_id):
    deleted, err = ctrl.delete_restaurant(restaurant_id)
    if err:
        return error(err, 400)
    if not deleted:
        return error("Restaurant not found", 404)
    return success({"message": f"Restaurant {restaurant_id} deleted successfully"})
