"""
controllers/cart_controller.py
--------------------------------
Business logic for the /api/cart endpoints.
Uses the add_to_cart stored procedure for upsert logic.
"""

from config.db import get_connection
from utils.validators import validate_required, validate_positive_number, validate_integer_min


# ── GET cart items for a user ──────────────────────────────────────────────────
def get_cart_by_user(user_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """SELECT c.id, c.user_id, c.menu_item_id, m.name AS item_name,
                  c.restaurant_id, c.restaurant_name,
                  c.quantity, c.unit_price,
                  (c.quantity * c.unit_price) AS line_total,
                  c.added_at
           FROM cart_items c
           JOIN menu_items m ON c.menu_item_id = m.id
           WHERE c.user_id = %s
           ORDER BY c.added_at DESC""",
        (user_id,)
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


# ── GET all cart items (admin) ─────────────────────────────────────────────────
def get_all_cart_items():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """SELECT c.id, c.user_id, u.name AS customer_name,
                  c.menu_item_id, c.restaurant_id, c.restaurant_name,
                  c.quantity, c.unit_price, c.added_at
           FROM cart_items c
           JOIN users u ON c.user_id = u.id
           ORDER BY c.user_id, c.added_at DESC"""
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


# ── GET single cart item by ID ─────────────────────────────────────────────────
def get_cart_item_by_id(item_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, user_id, menu_item_id, restaurant_id, restaurant_name, "
        "quantity, unit_price, added_at FROM cart_items WHERE id = %s",
        (item_id,)
    )
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row


# ── POST add to cart (uses stored procedure) ───────────────────────────────────
def add_to_cart(data: dict):
    ok, msg = validate_required(
        data, ["user_id", "menu_item_id", "restaurant_id", "restaurant_name", "unit_price"]
    )
    if not ok:
        return None, msg

    ok, msg = validate_positive_number(data["unit_price"], "unit_price")
    if not ok:
        return None, msg

    quantity = int(data.get("quantity", 1))
    ok, msg = validate_integer_min(quantity, "quantity", 1)
    if not ok:
        return None, msg

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.callproc("add_to_cart", [
            int(data["user_id"]),
            int(data["menu_item_id"]),
            int(data["restaurant_id"]),
            data["restaurant_name"],
            quantity,
            float(data["unit_price"]),
        ])
        conn.commit()
        # Return the updated cart for this user
        return get_cart_by_user(int(data["user_id"])), None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


# ── PUT update cart item quantity ──────────────────────────────────────────────
def update_cart_item(item_id, data: dict):
    if "quantity" not in data:
        return None, "Field 'quantity' is required"

    ok, msg = validate_integer_min(data["quantity"], "quantity", 1)
    if not ok:
        return None, msg

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE cart_items SET quantity = %s WHERE id = %s",
            (int(data["quantity"]), item_id)
        )
        conn.commit()
        if cursor.rowcount == 0:
            return None, "Cart item not found"
        return get_cart_item_by_id(item_id), None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


# ── DELETE single cart item ────────────────────────────────────────────────────
def delete_cart_item(item_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM cart_items WHERE id = %s", (item_id,))
        conn.commit()
        return cursor.rowcount > 0, None
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        cursor.close()
        conn.close()


# ── DELETE entire cart for a user ──────────────────────────────────────────────
def clear_cart(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM cart_items WHERE user_id = %s", (user_id,))
        conn.commit()
        return True, None
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        cursor.close()
        conn.close()
