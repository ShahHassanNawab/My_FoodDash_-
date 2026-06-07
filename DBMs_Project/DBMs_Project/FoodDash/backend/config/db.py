"""
config/db.py
------------
Database connection setup using mysql-connector-python.
Reads credentials from the .env file via python-dotenv.
"""

import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


def get_connection():
    """
    Opens and returns a new MySQL connection.
    Raises a RuntimeError with a clear message if connection fails,
    so the route layer can catch it and return a proper JSON 500.
    """
    try:
        conn = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", 3306)),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "fooddash"),
            charset="utf8mb4",
            collation="utf8mb4_unicode_ci",
            autocommit=False,
        )
        return conn
    except Error as e:
        raise RuntimeError(f"Database connection failed: {e}")
