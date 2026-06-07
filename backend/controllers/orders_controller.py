"""
controllers/orders_controller.py
---------------------------------
Business logic for the /api/orders endpoints.
Uses the place_order and advance_order stored procedures.
"""

from config.db import get_connection
from utils.validators import validate_required, validate_positive_number, validate_enum


# ── GET all orders ─────────────────────────────────────────────────────────────
def get_all_orders():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """SELECT o.id, o.user_id, u.name AS customer_name,
                  o.restaurant_id, o.restaurant_name,
                  o.status, o.tracking_step, o.total_amount, o.placed_at
           FROM orders o
           JOIN users u ON o.user_id = u.id
           ORDER BY o.placed_at DESC"""
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


# ── GET order by ID ────────────────────────────────────────────────────────────
def get_order_by_id(order_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """SELECT o.id, o.user_id, u.name AS customer_name,
                  o.restaurant_id, o.restaurant_name,
                  o.status, o.tracking_step, o.total_amount, o.placed_at
           FROM orders o
           JOIN users u ON o.user_id = u.id
           WHERE o.id = %s""",
        (order_id,)
    )
    order = cursor.fetchone()
    cursor.close()
    conn.close()
    return order


# ── GET orders by user ─────────────────────────────────────────────────────────
def get_orders_by_user(user_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    # Uses the get_user_orders stored procedure
    cursor.callproc("get_user_orders", [user_id])
    rows = []
    for result in cursor.stored_results():
        rows = result.fetchall()
    cursor.close()
    conn.close()
    return rows


# ── POST place order (uses stored procedure) ───────────────────────────────────
def place_order(data: dict):
    required = [
        "user_id", "restaurant_id", "restaurant_name", "total_amount",
        "payment_method_id", "recipient_name", "phone",
        "address", "city", "postal_code"
    ]
    ok, msg = validate_required(data, required)
    if not ok:
        return None, msg

    ok, msg = validate_positive_number(data["total_amount"], "total_amount")
    if not ok:
        return None, msg

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        args = [
            int(data["user_id"]),
            int(data["restaurant_id"]),
            data["restaurant_name"],
            float(data["total_amount"]),
            int(data["payment_method_id"]),
            data["recipient_name"],
            data["phone"],
            data.get("email", ""),
            data["address"],
            data["city"],
            data["postal_code"],
            data.get("notes", ""),
            ""   # OUT parameter placeholder
        ]
        cursor.callproc("place_order", args)
        conn.commit()

        # Retrieve the OUT parameter — try both 0-based and 1-based index names
        order_id = None
        for var_name in ["@_place_order_12", "@_place_order_13"]:
            try:
                cursor.execute(f"SELECT {var_name} AS order_id")
                result = cursor.fetchone()
                if result and result.get("order_id"):
                    order_id = result["order_id"]
                    break
            except Exception:
                continue

        # Fallback: find the most recently inserted order for this user
        if not order_id:
            cursor.execute(
                "SELECT id FROM orders WHERE user_id = %s ORDER BY placed_at DESC LIMIT 1",
                (int(data["user_id"]),)
            )
            row = cursor.fetchone()
            if row:
                order_id = row["id"]

        if not order_id:
            return None, "Order placement failed — could not retrieve order ID"

        return get_order_by_id(order_id), None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


# ── PUT update order status manually ──────────────────────────────────────────
def update_order_status(order_id, data: dict):
    allowed_statuses = ["confirmed", "preparing", "out_for_delivery", "delivered", "cancelled"]
    ok, msg = validate_enum(data.get("status", ""), "status", allowed_statuses)
    if not ok:
        return None, msg

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE orders SET status = %s WHERE id = %s",
            (data["status"], order_id)
        )
        conn.commit()
        if cursor.rowcount == 0:
            return None, "Order not found"
        return get_order_by_id(order_id), None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


# ── POST advance order to next step (uses stored procedure) ───────────────────
def advance_order(order_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.callproc("advance_order", [order_id])
        conn.commit()
        return get_order_by_id(order_id), None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


# ── DELETE order ───────────────────────────────────────────────────────────────
def delete_order(order_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM orders WHERE id = %s", (order_id,))
        conn.commit()
        return cursor.rowcount > 0, None
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        cursor.close()
        conn.close()
