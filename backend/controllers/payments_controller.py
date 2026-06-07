"""
controllers/payments_controller.py
------------------------------------
Business logic for the /api/payments and /api/payment-methods endpoints.
"""

from config.db import get_connection
from utils.validators import validate_required, validate_positive_number, validate_enum


# ════════════════════════════════════════════════════════════════
#  PAYMENT METHODS (lookup table)
# ════════════════════════════════════════════════════════════════

def get_all_payment_methods():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, label, type FROM payment_methods ORDER BY id")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def get_payment_method_by_id(method_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, label, type FROM payment_methods WHERE id = %s", (method_id,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row


def create_payment_method(data: dict):
    ok, msg = validate_required(data, ["label", "type"])
    if not ok:
        return None, msg

    ok, msg = validate_enum(data["type"], "type", ["cash", "card", "mobile_wallet"])
    if not ok:
        return None, msg

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            "INSERT INTO payment_methods (label, type) VALUES (%s, %s)",
            (data["label"].strip(), data["type"])
        )
        conn.commit()
        new_id = cursor.lastrowid
        return get_payment_method_by_id(new_id), None
    except Exception as e:
        conn.rollback()
        if "1062" in str(e):
            return None, "Payment method label already exists"
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


def update_payment_method(method_id, data: dict):
    updates = {}
    if "label" in data and data["label"]:
        updates["label"] = data["label"].strip()
    if "type" in data and data["type"]:
        ok, msg = validate_enum(data["type"], "type", ["cash", "card", "mobile_wallet"])
        if not ok:
            return None, msg
        updates["type"] = data["type"]

    if not updates:
        return None, "No valid fields provided to update"

    set_clause = ", ".join(f"{col} = %s" for col in updates)
    values = list(updates.values()) + [method_id]

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(f"UPDATE payment_methods SET {set_clause} WHERE id = %s", values)
        conn.commit()
        if cursor.rowcount == 0:
            return None, "Payment method not found"
        return get_payment_method_by_id(method_id), None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


def delete_payment_method(method_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM payment_methods WHERE id = %s", (method_id,))
        conn.commit()
        return cursor.rowcount > 0, None
    except Exception as e:
        conn.rollback()
        if "1451" in str(e):
            return False, "Cannot delete: payment method is used in existing payments"
        return False, str(e)
    finally:
        cursor.close()
        conn.close()


# ════════════════════════════════════════════════════════════════
#  PAYMENTS
# ════════════════════════════════════════════════════════════════

def get_all_payments():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """SELECT p.id, p.order_id, pm.label AS payment_method,
                  pm.type AS payment_type, p.amount, p.status, p.paid_at
           FROM payments p
           JOIN payment_methods pm ON p.payment_method_id = pm.id
           ORDER BY p.id"""
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def get_payment_by_id(payment_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """SELECT p.id, p.order_id, p.payment_method_id,
                  pm.label AS payment_method, pm.type AS payment_type,
                  p.amount, p.status, p.paid_at
           FROM payments p
           JOIN payment_methods pm ON p.payment_method_id = pm.id
           WHERE p.id = %s""",
        (payment_id,)
    )
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row


def get_payment_by_order(order_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """SELECT p.id, p.order_id, p.payment_method_id,
                  pm.label AS payment_method, pm.type AS payment_type,
                  p.amount, p.status, p.paid_at
           FROM payments p
           JOIN payment_methods pm ON p.payment_method_id = pm.id
           WHERE p.order_id = %s""",
        (order_id,)
    )
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row


def create_payment(data: dict):
    ok, msg = validate_required(data, ["order_id", "payment_method_id", "amount"])
    if not ok:
        return None, msg

    ok, msg = validate_positive_number(data["amount"], "amount")
    if not ok:
        return None, msg

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """INSERT INTO payments (order_id, payment_method_id, amount, status)
               VALUES (%s, %s, %s, %s)""",
            (
                data["order_id"],
                int(data["payment_method_id"]),
                float(data["amount"]),
                data.get("status", "pending"),
            )
        )
        conn.commit()
        new_id = cursor.lastrowid
        return get_payment_by_id(new_id), None
    except Exception as e:
        conn.rollback()
        if "1062" in str(e):
            return None, "Payment already exists for this order"
        if "1452" in str(e):
            return None, "Order or payment method not found"
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


def update_payment(payment_id, data: dict):
    allowed_statuses = ["pending", "completed", "failed", "refunded"]
    updates = {}

    if "status" in data:
        ok, msg = validate_enum(data["status"], "status", allowed_statuses)
        if not ok:
            return None, msg
        updates["status"] = data["status"]
        # Auto-set paid_at when marking completed
        if data["status"] == "completed":
            updates["paid_at"] = "NOW()"

    if "amount" in data:
        ok, msg = validate_positive_number(data["amount"], "amount")
        if not ok:
            return None, msg
        updates["amount"] = float(data["amount"])

    if not updates:
        return None, "No valid fields provided to update"

    # Handle NOW() as a raw SQL function
    set_parts = []
    values = []
    for col, val in updates.items():
        if val == "NOW()":
            set_parts.append(f"{col} = NOW()")
        else:
            set_parts.append(f"{col} = %s")
            values.append(val)
    values.append(payment_id)

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(f"UPDATE payments SET {', '.join(set_parts)} WHERE id = %s", values)
        conn.commit()
        if cursor.rowcount == 0:
            return None, "Payment not found"
        return get_payment_by_id(payment_id), None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


def delete_payment(payment_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM payments WHERE id = %s", (payment_id,))
        conn.commit()
        return cursor.rowcount > 0, None
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        cursor.close()
        conn.close()
