
import os
import hashlib
import hmac
import secrets

from datetime import datetime, timedelta, timezone

from database.db import get_connection


OTP_EXPIRY_MINUTES = 5
MAX_OTP_ATTEMPTS = 5
MAX_OTP_REQUESTS = 3
OTP_REQUEST_WINDOW_MINUTES = 15
OTP_HASH_ITERATIONS = 100000

def development_mode():
    value = os.getenv("EXAMEASE_DEV_MODE")

    if value is None:
        try:
            import streamlit as st
            value = st.secrets.get("EXAMEASE_DEV_MODE", "false")
        except Exception:
            value = "false"

    return str(value).lower() == "true"
def hash_otp(otp):
    salt = secrets.token_bytes(16)

    digest = hashlib.pbkdf2_hmac(
        "sha256",
        otp.encode("utf-8"),
        salt,
        OTP_HASH_ITERATIONS
    )

    return f"{salt.hex()}${digest.hex()}"


def verify_otp_hash(otp, stored_hash):
    try:
        salt_hex, digest_hex = stored_hash.split("$")

        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(digest_hex)

        actual = hashlib.pbkdf2_hmac(
            "sha256",
            otp.encode("utf-8"),
            salt,
            OTP_HASH_ITERATIONS
        )

        return hmac.compare_digest(actual, expected)

    except (ValueError, TypeError):
        return False


def request_student_otp(prn):

    prn = prn.strip().upper()

    if not prn:
        return {
            "success": False,
            "message": "Please enter your PRN."
        }

    # Real SMS delivery has not been configured yet.
    # Do not silently pretend that an SMS was sent.
    if not development_mode():
        return {
            "success": False,
            "message": (
                "SMS delivery is not configured. "
                "Please contact the administrator."
            )
        }

    connection = get_connection()

    try:
        student = connection.execute(
            """
            SELECT id, prn, name
            FROM students
            WHERE prn = ? AND is_active = 1
            """,
            (prn,)
        ).fetchone()

        if not student:
            return {
                "success": False,
                "message": "Student record not found or inactive."
            }

        # Limit OTP requests to three within fifteen minutes.
        recent_requests = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM otp_requests
            WHERE student_id = ?
              AND created_at >= datetime('now', '-15 minutes')
            """,
            (student["id"],)
        ).fetchone()["total"]

        if recent_requests >= MAX_OTP_REQUESTS:
            return {
                "success": False,
                "message": (
                    "Too many OTP requests. "
                    "Please try again after 15 minutes."
                )
            }

        otp = f"{secrets.randbelow(1000000):06d}"

        expires_at = (
            datetime.now(timezone.utc)
            + timedelta(minutes=OTP_EXPIRY_MINUTES)
        ).isoformat(timespec="seconds")

        connection.execute("BEGIN IMMEDIATE")

        # Invalidate previous unverified OTPs.
        connection.execute(
            """
            UPDATE otp_requests
            SET attempts = ?
            WHERE student_id = ?
              AND verified = 0
            """,
            (MAX_OTP_ATTEMPTS, student["id"])
        )

        connection.execute(
            """
            INSERT INTO otp_requests
            (student_id, otp_hash, expires_at, attempts, verified)
            VALUES (?, ?, ?, 0, 0)
            """,
            (
                student["id"],
                hash_otp(otp),
                expires_at
            )
        )

        connection.commit()

        return {
            "success": True,
            "student_id": student["id"],
            "student_name": student["name"],
            "development_otp": otp,
            "message": "OTP generated successfully."
        }

    except Exception as error:
        connection.rollback()

        return {
            "success": False,
            "message": f"OTP request failed: {error}"
        }

    finally:
        connection.close()


def verify_student_otp(student_id, entered_otp):

    entered_otp = entered_otp.strip()

    if len(entered_otp) != 6 or not entered_otp.isdigit():
        return False, "Enter a valid six-digit OTP."

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        request = connection.execute(
            """
            SELECT id, otp_hash, expires_at, attempts, verified
            FROM otp_requests
            WHERE student_id = ?
              AND verified = 0
              AND attempts < ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (student_id, MAX_OTP_ATTEMPTS)
        ).fetchone()

        if not request:
            connection.rollback()
            return False, "No active OTP. Please request a new one."

        expiry = datetime.fromisoformat(request["expires_at"])

        if datetime.now(timezone.utc) > expiry:
            connection.execute(
                """
                UPDATE otp_requests
                SET attempts = ?
                WHERE id = ?
                """,
                (MAX_OTP_ATTEMPTS, request["id"])
            )

            connection.commit()
            return False, "OTP expired. Please request a new one."

        # Count every attempt, including an incorrect one.
        connection.execute(
            """
            UPDATE otp_requests
            SET attempts = attempts + 1
            WHERE id = ?
            """,
            (request["id"],)
        )

        if not verify_otp_hash(entered_otp, request["otp_hash"]):
            connection.commit()
            return False, "Incorrect OTP."

        connection.execute(
            """
            UPDATE otp_requests
            SET verified = 1
            WHERE id = ?
            """,
            (request["id"],)
        )

        connection.commit()

        return True, "Student verification successful."

    except Exception as error:
        connection.rollback()
        return False, f"Verification failed: {error}"

    finally:
        connection.close()
