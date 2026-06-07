"""
controllers/delivery_controller.py
------------------------------------
Business logic for the /api/delivery-details endpoints.
"""

from config.db import get_connection
from utils.validators import validate_required


# ── GET all delivery details ───────────────────────────────────────────────────
def get_all_delivery_details():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, order_id, recipient_name, phone, email, "
        "address, city, postal_code, notes FROM delivery_details ORDER BY id"
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


# ── GET delivery details by order ID ──────────────────────────────────────────
def get_delivery_by_order(order_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, order_id, recipient_name, phone, email, "
        "address, city, postal_code, notes "
        "FROM delivery_details WHERE order_id = %s",
        (order_id,)
    )
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row


# ── GET delivery details by ID ─────────────────────────────────────────────────
def get_delivery_by_id(detail_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, order_id, recipient_name, phone, email, "
        "address, city, postal_code, notes "
        "FROM delivery_details WHERE id = %s",
        (detail_id,)
    )
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row


# ── POST create delivery details ───────────────────────────────────────────────
def create_delivery_details(data: dict):
    ok, msg = validate_required(
        data, ["order_id", "recipient_name", "phone", "address", "city", "postal_code"]
    )
    if not ok:
        return None, msg

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """INSERT INTO delivery_details
               (order_id, recipient_name, phone, email, address, city, postal_code, notes)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            (
                data["order_id"],
                data["recipient_name"].strip(),
                data["phone"].strip(),
                data.get("email", ""),
                data["address"].strip(),
                data["city"].strip(),
                data["postal_code"].strip(),
                data.get("notes", ""),
            )
        )
        conn.commit()
        new_id = cursor.lastrowid
        return get_delivery_by_id(new_id), None
    except Exception as e:
        conn.rollback()
        if "1062" in str(e):
            return None, "Delivery details already exist for this order"
        if "1452" in str(e):
            return None, "Order not found"
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


# ── PUT update delivery details ────────────────────────────────────────────────
def update_delivery_details(detail_id, data: dict):
    allowed = ["recipient_name", "phone", "email", "address", "city", "postal_code", "notes"]
    updates = {col: data[col] for col in allowed if col in data and data[col] is not None}

    if not updates:
        return None, "No valid fields provided to update"

    set_clause = ", ".join(f"{col} = %s" for col in updates)
    values = list(updates.values()) + [detail_id]

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(f"UPDATE delivery_details SET {set_clause} WHERE id = %s", values)
        conn.commit()
        if cursor.rowcount == 0:
            return None, "Delivery details not found"
        return get_delivery_by_id(detail_id), None
    except Exception as e:
        conn.rollback()
        return None, str(e)
    finally:
        cursor.close()
        conn.close()


# ── DELETE delivery details ────────────────────────────────────────────────────
def delete_delivery_details(detail_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM delivery_details WHERE id = %s", (detail_id,))
        conn.commit()
        return cursor.rowcount > 0, None
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        cursor.close()
        conn.close()
