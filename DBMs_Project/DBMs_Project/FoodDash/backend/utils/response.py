"""
utils/response.py
-----------------
Standardised JSON response helpers.
Every API endpoint returns the same envelope shape:

  Success:  { "success": true,  "data": <payload> }
  Error:    { "success": false, "error": "<message>" }
"""

from flask import jsonify


def success(data, status_code=200):
    """Return a successful JSON response."""
    return jsonify({"success": True, "data": data}), status_code


def error(message, status_code=400):
    """Return an error JSON response."""
    return jsonify({"success": False, "error": message}), status_code
