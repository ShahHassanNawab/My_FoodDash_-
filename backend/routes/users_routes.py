"""
routes/users_routes.py
-----------------------
REST endpoints for the users table.

  GET    /api/users              → all users
  GET    /api/users/<id>         → single user
  POST   /api/users              → create user
  POST   /api/users/login        → login
  PUT    /api/users/<id>         → update user
  DELETE /api/users/<id>         → delete user
"""

from flask import Blueprint, request
from controllers import users_controller as ctrl
from utils.response import success, error

users_bp = Blueprint("users", __name__, url_prefix="/api/users")


@users_bp.route("", methods=["GET"])
def list_users():
    return success(ctrl.get_all_users())


@users_bp.route("/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = ctrl.get_user_by_id(user_id)
    if not user:
        return error("User not found", 404)
    return success(user)


@users_bp.route("", methods=["POST"])
def create_user():
    data = request.get_json(silent=True) or {}
    user, err = ctrl.create_user(data)
    if err:
        return error(err, 400)
    return success(user, 201)


@users_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    user, err = ctrl.login_user(data)
    if err:
        return error(err, 401)
    return success(user)


@users_bp.route("/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    data = request.get_json(silent=True) or {}
    user, err = ctrl.update_user(user_id, data)
    if err:
        status = 404 if "not found" in err.lower() else 400
        return error(err, status)
    return success(user)


@users_bp.route("/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    deleted, err = ctrl.delete_user(user_id)
    if err:
        return error(err, 400)
    if not deleted:
        return error("User not found", 404)
    return success({"message": f"User {user_id} deleted successfully"})
