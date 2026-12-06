
import hashlib
import hmac
import secrets

from database.db import get_connection


ITERATIONS = 310000


def hash_password(password):

    salt = secrets.token_bytes(32)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        ITERATIONS
    )

    return (
        f"pbkdf2_sha256${ITERATIONS}$"
        f"{salt.hex()}${password_hash.hex()}"
    )


def verify_password(password, stored_hash):

    try:
        algorithm, iterations, salt_hex, hash_hex = (
            stored_hash.split("$")
        )

        if algorithm != "pbkdf2_sha256":
            return False

        salt = bytes.fromhex(salt_hex)
        expected_hash = bytes.fromhex(hash_hex)

        actual_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            int(iterations)
        )

        return hmac.compare_digest(
            actual_hash,
            expected_hash
        )

    except (ValueError, TypeError):
        return False


def create_admin(username, password):

    username = username.strip()

    if not username:
        return False, "Username is required."

    if len(password) < 12:
        return False, "Password must contain at least 12 characters."

    connection = get_connection()

    try:

        existing_admin = connection.execute(
            "SELECT id FROM admins LIMIT 1"
        ).fetchone()

        if existing_admin:
            return False, "An administrator account already exists."

        connection.execute(
            """
            INSERT INTO admins (username, password_hash)
            VALUES (?, ?)
            """,
            (username, hash_password(password))
        )

        connection.commit()

        return True, "Administrator account created successfully."

    except Exception as error:

        connection.rollback()

        if "UNIQUE constraint failed" in str(error):
            return False, "This username is already registered."

        return False, f"Account creation failed: {error}"

    finally:
        connection.close()


def authenticate_admin(username, password):

    connection = get_connection()

    try:

        admin = connection.execute(
            """
            SELECT id, username, password_hash
            FROM admins
            WHERE username = ?
            """,
            (username.strip(),)
        ).fetchone()

        if not admin:
            return None

        if verify_password(password, admin["password_hash"]):
            return {
                "id": admin["id"],
                "username": admin["username"]
            }

        return None

    finally:
        connection.close()
