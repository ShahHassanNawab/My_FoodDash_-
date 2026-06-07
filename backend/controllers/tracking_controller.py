"""
controllers/tracking_controller.py
------------------------------------
Business logic for the /api/order-tracking endpoints.
"""

from config.db import get_connection
from utils.validators import validate_required, validate_integer_min, validate_enum


VALID_LABELS = ["Order Confirmed", "Preparing Food", "Out for Delivery", "Delivered"]


# ── GET all tracking entries ───────────────────────────────────────────────────
def get_all_tracking():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, order_id, step, status_label, updated_at "
        "FROM order_tracking ORDER BY order_id, step"
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


# ── GET tracking timeline for one order ───────────────────────────────────────
def get_tracking_by_order(order_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, order_id, step, status_label, updated_at "
        "FROM order_tracking WHERE order_id = %s ORDER BY step ASC",
        (order_id,)
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


# ── GET tracking entry by ID ───────────────────────────────────────────────────
def get_tracking_by_id(tracking_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, order_id, step, status_label, updated_at "
        "FROM order_tracking WHERE id = %s",
        (tracking_id,)
    )
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row


# ── POST create tracking entry ─────────────────────────────────────────────────
def create_tracking_entry(data: dict):
    ok, msg = validate_required(data, ["order_id", "step", "status_label"])
    if not ok:
        return None, msg

    ok, msg = validate_integer_min(data["step"], "step", 1)
    if not ok:
        return None, msg
    if int(data["step"]) > 4:
        return None, "step must be between 1 and 4"

    ok, msg = validate_enum(data["status_label"], "status_label", VALID_LABELS)
    if not ok:
        return None, msg

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            "INSERT INTO order_tracking (order_id, step, status_label) VALUES (%s, %s, %s)",
            (data["order_id"], int(data["step"]), data["status_label"])
        )
        conn.commit()
        new_id = cursor.lastrowid
        return get_tracking_by_id(new_id), None
    except Exception as e:
        conn.rollback()
        if "1452" in str(e):
            return None, "Order not found"
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


# ── PUT update tracking entry ──────────────────────────────────────────────────
def update_tracking_entry(tracking_id, data: dict):
    updates = {}

    if "step" in data:
        ok, msg = validate_integer_min(data["step"], "step", 1)
        if not ok:
            return None, msg
        if int(data["step"]) > 4:
            return None, "step must be between 1 and 4"
        updates["step"] = int(data["step"])

    if "status_label" in data:
        ok, msg = validate_enum(data["status_label"], "status_label", VALID_LABELS)
        if not ok:
            return None, msg
        updates["status_label"] = data["status_label"]

    if not updates:
        return None, "No valid fields provided to update"

    set_clause = ", ".join(f"{col} = %s" for col in updates)
    values = list(updates.values()) + [tracking_id]

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(f"UPDATE order_tracking SET {set_clause} WHERE id = %s", values)
        conn.commit()
        if cursor.rowcount == 0:
            return None, "Tracking entry not found"
        return get_tracking_by_id(tracking_id), None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


# ── DELETE tracking entry ──────────────────────────────────────────────────────
def delete_tracking_entry(tracking_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM order_tracking WHERE id = %s", (tracking_id,))
        conn.commit()
        return cursor.rowcount > 0, None
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        cursor.close()
        conn.close()
