import sqlite3
import hashlib
import secrets
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).parent / "listify.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """)
        conn.execute("""
        CREATE TABLE IF NOT EXISTS listings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            marketplace TEXT NOT NULL,
            features TEXT NOT NULL,
            result TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
        """)

def hash_password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 200_000).hex()

def create_user(email, password):
    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)
    now = datetime.now(timezone.utc).isoformat()
    try:
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO users (email, password_hash, salt, created_at) VALUES (?, ?, ?, ?)",
                (email, password_hash, salt, now)
            )
        return True, "Account created successfully."
    except sqlite3.IntegrityError:
        return False, "An account with this email already exists."

def verify_user(email, password):
    with get_connection() as conn:
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    if user and hash_password(password, user["salt"]) == user["password_hash"]:
        return {"id": user["id"], "email": user["email"]}
    return None

def save_listing(user_id, product_name, marketplace, features, result):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO listings (user_id, product_name, marketplace, features, result, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, product_name, marketplace, features, result, now)
        )

def get_user_listings(user_id):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM listings WHERE user_id = ? ORDER BY id DESC", (user_id,)
        ).fetchall()
    return [dict(row) for row in rows]
