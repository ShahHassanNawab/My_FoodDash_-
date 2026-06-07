"""
controllers/menu_items_controller.py
-------------------------------------
Business logic for the /api/menu-items endpoints.
"""

from config.db import get_connection
from utils.validators import validate_required, validate_positive_number


# ── GET all menu items ─────────────────────────────────────────────────────────
def get_all_menu_items():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """SELECT m.id, m.restaurant_id, r.name AS restaurant_name,
                  m.name, m.description, m.price, m.image_url,
                  m.is_available, m.created_at
           FROM menu_items m
           JOIN restaurants r ON m.restaurant_id = r.id
           ORDER BY m.restaurant_id, m.id"""
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


# ── GET menu items by restaurant ───────────────────────────────────────────────
def get_menu_by_restaurant(restaurant_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """SELECT id, restaurant_id, name, description, price,
                  image_url, is_available, created_at
           FROM menu_items
           WHERE restaurant_id = %s
           ORDER BY id""",
        (restaurant_id,)
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


# ── GET menu item by ID ────────────────────────────────────────────────────────
def get_menu_item_by_id(item_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """SELECT m.id, m.restaurant_id, r.name AS restaurant_name,
                  m.name, m.description, m.price, m.image_url,
                  m.is_available, m.created_at
           FROM menu_items m
           JOIN restaurants r ON m.restaurant_id = r.id
           WHERE m.id = %s""",
        (item_id,)
    )
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row


# ── POST create menu item ──────────────────────────────────────────────────────
def create_menu_item(data: dict):
    ok, msg = validate_required(data, ["restaurant_id", "name", "price"])
    if not ok:
        return None, msg

    ok, msg = validate_positive_number(data["price"], "price")
    if not ok:
        return None, msg

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """INSERT INTO menu_items
               (restaurant_id, name, description, price, image_url, is_available)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (
                int(data["restaurant_id"]),
                data["name"].strip(),
                data.get("description"),
                float(data["price"]),
                data.get("image_url"),
                int(data.get("is_available", 1)),
            )
        )
        conn.commit()
        new_id = cursor.lastrowid
        return get_menu_item_by_id(new_id), None
    except Exception as e:
        conn.rollback()
        if "1452" in str(e):
            return None, "Restaurant not found"
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


# ── PUT update menu item ───────────────────────────────────────────────────────
def update_menu_item(item_id, data: dict):
    allowed_cols = {
        "name": str, "description": str, "price": float,
        "image_url": str, "is_available": int
    }
    updates = {}
    for col, cast in allowed_cols.items():
        if col in data and data[col] is not None:
            updates[col] = cast(data[col])

    if not updates:
        return None, "No valid fields provided to update"

    if "price" in updates and updates["price"] <= 0:
        return None, "Price must be greater than 0"

    set_clause = ", ".join(f"{col} = %s" for col in updates)
    values = list(updates.values()) + [item_id]

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(f"UPDATE menu_items SET {set_clause} WHERE id = %s", values)
        conn.commit()
        if cursor.rowcount == 0:
            return None, "Menu item not found"
        return get_menu_item_by_id(item_id), None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


# ── DELETE menu item ───────────────────────────────────────────────────────────
def delete_menu_item(item_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM menu_items WHERE id = %s", (item_id,))
        conn.commit()
        return cursor.rowcount > 0, None
    except Exception as e:
        conn.rollback()
        if "1451" in str(e):
            return False, "Cannot delete: item exists in order history"
        return False, str(e)
    finally:
        cursor.close()
        conn.close()
