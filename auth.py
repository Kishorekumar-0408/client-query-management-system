import hashlib
from database import get_connection


def hash_password(password: str) -> str:
    """Return SHA-256 hash of a plaintext password."""
    return hashlib.sha256(password.encode()).hexdigest()


def ensure_admin_exists():
    """
    Ensure there is at least one admin user.
    If not, create default admin:
      username: admin
      password: Admin@123
    """
    conn = get_connection()
    cursor = conn.cursor(buffered=True)

    cursor.execute(
        "SELECT 1 FROM users WHERE username = %s AND role = %s",
        ("admin", "Admin"),
    )
    exists = cursor.fetchone()

    if not exists:
        admin_password = "Admin@123"
        hashed = hash_password(admin_password)

        cursor.execute(
            "INSERT INTO users (username, hashed_password, role) VALUES (%s, %s, %s)",
            ("admin", hashed, "Admin"),
        )
        conn.commit()

    cursor.close()
    conn.close()


def register_user(username: str, password: str, role: str) -> bool:
    """
    Register a new user.
    Returns True if user was created, False if username already exists.
    NOTE: This should now be called ONLY from the Admin UI.
    """
    conn = get_connection()
    cursor = conn.cursor(buffered=True)

    # Check for duplicate username
    cursor.execute("SELECT 1 FROM users WHERE username = %s", (username,))
    exists = cursor.fetchone()

    if exists:
        cursor.close()
        conn.close()
        return False

    hashed = hash_password(password)
    cursor.execute(
        "INSERT INTO users (username, hashed_password, role) VALUES (%s, %s, %s)",
        (username, hashed, role),
    )
    conn.commit()
    cursor.close()
    conn.close()
    return True


def login_user(username: str, password: str):
    """
    Validate user login.
    Returns role (e.g. 'Client', 'Support', 'Admin') if credentials are correct,
    otherwise returns None.
    """
    conn = get_connection()
    cursor = conn.cursor(buffered=True)

    hashed = hash_password(password)

    cursor.execute(
        "SELECT role FROM users WHERE username = %s AND hashed_password = %s",
        (username, hashed),
    )
    row = cursor.fetchone()

    cursor.close()
    conn.close()

    return row[0] if row else None
