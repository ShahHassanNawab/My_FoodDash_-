"""
controllers/order_items_controller.py
--------------------------------------
Business logic for the /api/order-items endpoints.
"""

from config.db import get_connection
from utils.validators import validate_required, validate_positive_number, validate_integer_min


# ── GET all order items ────────────────────────────────────────────────────────
def get_all_order_items():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, order_id, menu_item_id, item_name, quantity, unit_price "
        "FROM order_items ORDER BY order_id, id"
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


# ── GET order items by order ID ────────────────────────────────────────────────
def get_items_by_order(order_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """SELECT oi.id, oi.order_id, oi.menu_item_id, oi.item_name,
                  oi.quantity, oi.unit_price,
                  (oi.quantity * oi.unit_price) AS line_total
           FROM order_items oi
           WHERE oi.order_id = %s
           ORDER BY oi.id""",
        (order_id,)
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


# ── GET order item by ID ───────────────────────────────────────────────────────
def get_order_item_by_id(item_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, order_id, menu_item_id, item_name, quantity, unit_price "
        "FROM order_items WHERE id = %s",
        (item_id,)
    )
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row


# ── POST create order item ─────────────────────────────────────────────────────
def create_order_item(data: dict):
    ok, msg = validate_required(data, ["order_id", "menu_item_id", "item_name", "unit_price"])
    if not ok:
        return None, msg

    ok, msg = validate_positive_number(data["unit_price"], "unit_price")
    if not ok:
        return None, msg

    ok, msg = validate_integer_min(data.get("quantity", 1), "quantity", 1)
    if not ok:
        return None, msg

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """INSERT INTO order_items (order_id, menu_item_id, item_name, quantity, unit_price)
               VALUES (%s, %s, %s, %s, %s)""",
            (
                data["order_id"],
                int(data["menu_item_id"]),
                data["item_name"].strip(),
                int(data.get("quantity", 1)),
                float(data["unit_price"]),
            )
        )
        conn.commit()
        new_id = cursor.lastrowid
        return get_order_item_by_id(new_id), None
    except Exception as e:
        conn.rollback()
        if "1452" in str(e):
            return None, "Order or menu item not found"
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


# ── PUT update order item ──────────────────────────────────────────────────────
def update_order_item(item_id, data: dict):
    updates = {}
    if "quantity" in data:
        ok, msg = validate_integer_min(data["quantity"], "quantity", 1)
        if not ok:
            return None, msg
        updates["quantity"] = int(data["quantity"])

    if "unit_price" in data:
        ok, msg = validate_positive_number(data["unit_price"], "unit_price")
        if not ok:
            return None, msg
        updates["unit_price"] = float(data["unit_price"])

    if not updates:
        return None, "No valid fields provided to update"

    set_clause = ", ".join(f"{col} = %s" for col in updates)
    values = list(updates.values()) + [item_id]

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(f"UPDATE order_items SET {set_clause} WHERE id = %s", values)
        conn.commit()
        if cursor.rowcount == 0:
            return None, "Order item not found"
        return get_order_item_by_id(item_id), None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


# ── DELETE order item ──────────────────────────────────────────────────────────
def delete_order_item(item_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM order_items WHERE id = %s", (item_id,))
        conn.commit()
        return cursor.rowcount > 0, None
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        cursor.close()
        conn.close()
