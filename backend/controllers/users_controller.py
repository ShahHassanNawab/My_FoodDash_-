"""
controllers/users_controller.py
--------------------------------
Business logic for the /api/users endpoints.
Passwords are hashed with bcrypt before storage.
"""

import bcrypt
from config.db import get_connection
from utils.validators import validate_required, validate_email


# ── GET all users ──────────────────────────────────────────────────────────────
def get_all_users():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, name, email, created_at, updated_at FROM users ORDER BY id")
    users = cursor.fetchall()
    cursor.close()
    conn.close()
    return users


# ── GET user by ID ─────────────────────────────────────────────────────────────
def get_user_by_id(user_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, name, email, created_at, updated_at FROM users WHERE id = %s",
        (user_id,)
    )
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return user  # None if not found


# ── POST create user ───────────────────────────────────────────────────────────
def create_user(data: dict):
    # Validate required fields
    ok, msg = validate_required(data, ["name", "email", "password"])
    if not ok:
        return None, msg

    ok, msg = validate_email(data["email"])
    if not ok:
        return None, msg

    # Hash the password — never store plain text
    password_hash = bcrypt.hashpw(
        data["password"].encode("utf-8"), bcrypt.gensalt()
    ).decode("utf-8")

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
            (data["name"].strip(), data["email"].strip().lower(), password_hash)
        )
        conn.commit()
        new_id = cursor.lastrowid
        cursor.execute(
            "SELECT id, name, email, created_at FROM users WHERE id = %s", (new_id,)
        )
        new_user = cursor.fetchone()
        return new_user, None
    except Exception as e:
        conn.rollback()
        # Duplicate email → MySQL error 1062
        if "1062" in str(e):
            return None, "Email already registered"
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


# ── PUT update user ────────────────────────────────────────────────────────────
def update_user(user_id, data: dict):
    # Build dynamic SET clause from provided fields
    allowed = {"name", "email", "password"}
    updates = {}

    if "name" in data and data["name"]:
        updates["name"] = data["name"].strip()

    if "email" in data and data["email"]:
        ok, msg = validate_email(data["email"])
        if not ok:
            return None, msg
        updates["email"] = data["email"].strip().lower()

    if "password" in data and data["password"]:
        updates["password_hash"] = bcrypt.hashpw(
            data["password"].encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")

    if not updates:
        return None, "No valid fields provided to update"

    set_clause = ", ".join(f"{col} = %s" for col in updates)
    values = list(updates.values()) + [user_id]

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(f"UPDATE users SET {set_clause} WHERE id = %s", values)
        conn.commit()
        if cursor.rowcount == 0:
            return None, "User not found"
        cursor.execute(
            "SELECT id, name, email, created_at, updated_at FROM users WHERE id = %s",
            (user_id,)
        )
        return cursor.fetchone(), None
    except Exception as e:
        conn.rollback()
        if "1062" in str(e):
            return None, "Email already in use"
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


# ── DELETE user ────────────────────────────────────────────────────────────────
def delete_user(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
        conn.commit()
        return cursor.rowcount > 0, None
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        cursor.close()
        conn.close()


# ── POST login (bonus) ─────────────────────────────────────────────────────────
def login_user(data: dict):
    ok, msg = validate_required(data, ["email", "password"])
    if not ok:
        return None, msg

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, name, email, password_hash FROM users WHERE email = %s",
        (data["email"].strip().lower(),)
    )
    user = cursor.fetchone()
    cursor.close()
    conn.close()

    if not user:
        return None, "Invalid email or password"

    if not bcrypt.checkpw(data["password"].encode("utf-8"), user["password_hash"].encode("utf-8")):
        return None, "Invalid email or password"

    # Don't return the hash to the client
    user.pop("password_hash")
    return user, None
