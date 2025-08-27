import bcrypt
from .db import get_db_connection

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())

def user_exists(email: str) -> bool:
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM users WHERE email=%s", (email,))
    row = cur.fetchone()
    cur.close(); conn.close()
    return row is not None

def create_user(username: str, email: str, password_hash: str):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)",
        (username, email, password_hash)
    )
    conn.commit()
    cur.close(); conn.close()

def update_password(email, new_password):
    """Update the password of a user identified by email (hashed)."""
    from utils.auth import hash_password  # import from utils.auth (not relative) if needed
    hashed_password = hash_password(new_password)  # hash the new password

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("UPDATE users SET password_hash=%s WHERE email=%s", (hashed_password, email))
    conn.commit()
    cur.close()
    conn.close()


def validate_login(email: str, password: str):
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM users WHERE email=%s", (email,))
    user = cur.fetchone()
    cur.close(); conn.close()
    if not user:
        return None
    if verify_password(password, user["password_hash"]):
        return user
    return None
