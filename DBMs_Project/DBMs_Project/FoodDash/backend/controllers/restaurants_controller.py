"""
controllers/restaurants_controller.py
--------------------------------------
Business logic for the /api/restaurants endpoints.
"""

from config.db import get_connection
from utils.validators import validate_required, validate_positive_number


# ── GET all restaurants ────────────────────────────────────────────────────────
def get_all_restaurants():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, name, cuisine, rating, delivery_time_range, tag, image_url, is_active, created_at "
        "FROM restaurants ORDER BY id"
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


# ── GET active restaurants only ────────────────────────────────────────────────
def get_active_restaurants():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, name, cuisine, rating, delivery_time_range, tag, image_url "
        "FROM restaurants WHERE is_active = 1 ORDER BY id"
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


# ── GET restaurant by ID ───────────────────────────────────────────────────────
def get_restaurant_by_id(restaurant_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, name, cuisine, rating, delivery_time_range, tag, image_url, is_active, created_at "
        "FROM restaurants WHERE id = %s",
        (restaurant_id,)
    )
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row


# ── POST create restaurant ─────────────────────────────────────────────────────
def create_restaurant(data: dict):
    ok, msg = validate_required(data, ["name"])
    if not ok:
        return None, msg

    # Optional rating validation
    if data.get("rating") is not None:
        try:
            r = float(data["rating"])
            if not (0.0 <= r <= 5.0):
                return None, "Rating must be between 0.0 and 5.0"
        except (TypeError, ValueError):
            return None, "Rating must be a decimal number"

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """INSERT INTO restaurants
               (name, cuisine, rating, delivery_time_range, tag, image_url, is_active)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (
                data["name"].strip(),
                data.get("cuisine"),
                data.get("rating"),
                data.get("delivery_time_range"),
                data.get("tag"),
                data.get("image_url"),
                int(data.get("is_active", 1)),
            )
        )
        conn.commit()
        new_id = cursor.lastrowid
        return get_restaurant_by_id(new_id), None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


# ── PUT update restaurant ──────────────────────────────────────────────────────
def update_restaurant(restaurant_id, data: dict):
    allowed_cols = {
        "name": str, "cuisine": str, "rating": float,
        "delivery_time_range": str, "tag": str,
        "image_url": str, "is_active": int
    }
    updates = {}
    for col, cast in allowed_cols.items():
        if col in data and data[col] is not None:
            updates[col] = cast(data[col])

    if not updates:
        return None, "No valid fields provided to update"

    if "rating" in updates and not (0.0 <= updates["rating"] <= 5.0):
        return None, "Rating must be between 0.0 and 5.0"

    set_clause = ", ".join(f"{col} = %s" for col in updates)
    values = list(updates.values()) + [restaurant_id]

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(f"UPDATE restaurants SET {set_clause} WHERE id = %s", values)
        conn.commit()
        if cursor.rowcount == 0:
            return None, "Restaurant not found"
        return get_restaurant_by_id(restaurant_id), None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


# ── DELETE restaurant ──────────────────────────────────────────────────────────
def delete_restaurant(restaurant_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM restaurants WHERE id = %s", (restaurant_id,))
        conn.commit()
        return cursor.rowcount > 0, None
    except Exception as e:
        conn.rollback()
        # FK restrict error
        if "1451" in str(e):
            return False, "Cannot delete: restaurant has existing orders or menu items"
        return False, str(e)
    finally:
        cursor.close()
        conn.close()
