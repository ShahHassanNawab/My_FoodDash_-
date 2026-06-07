"""
utils/validators.py
-------------------
Reusable input validation helpers.
Each function returns (is_valid: bool, error_message: str | None).
"""

import re


def validate_required(data: dict, fields: list) -> tuple:
    """
    Check that all required fields are present and non-empty.
    Returns (True, None) if all present, else (False, error_message).
    """
    missing = [f for f in fields if not data.get(f)]
    if missing:
        return False, f"Missing required fields: {', '.join(missing)}"
    return True, None


def validate_email(email: str) -> tuple:
    """Basic email format check."""
    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    if not re.match(pattern, email):
        return False, "Invalid email format"
    return True, None


def validate_positive_number(value, field_name: str) -> tuple:
    """Ensure a value is a positive number."""
    try:
        num = float(value)
        if num <= 0:
            raise ValueError
    except (TypeError, ValueError):
        return False, f"'{field_name}' must be a positive number"
    return True, None


def validate_integer_min(value, field_name: str, minimum: int = 1) -> tuple:
    """Ensure a value is an integer >= minimum."""
    try:
        num = int(value)
        if num < minimum:
            raise ValueError
    except (TypeError, ValueError):
        return False, f"'{field_name}' must be an integer >= {minimum}"
    return True, None


def validate_enum(value, field_name: str, allowed: list) -> tuple:
    """Ensure a value is one of the allowed choices."""
    if value not in allowed:
        return False, f"'{field_name}' must be one of: {', '.join(allowed)}"
    return True, None
