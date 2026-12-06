
import os
import sqlite3
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent


def get_database_path():
    """
    Use a separately configured database when specified.
    Otherwise, use the original local ExamEase database.
    """

    configured_path = os.getenv("EXAMEASE_DB_PATH")

    # Read Streamlit Cloud secrets if no environment variable exists.
    if not configured_path:
        try:
            import streamlit as st
            configured_path = st.secrets.get("EXAMEASE_DB_PATH")
        except Exception:
            configured_path = None

    if configured_path:
        return Path(configured_path)

    # Original local database remains the default.
    return BASE_DIR / "examease.db"


DB_PATH = get_database_path()


def get_connection():
    """Create a connection to the ExamEase database."""

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():
    """Create all required ExamEase database tables."""

    connection = get_connection()
    cursor = connection.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            prn TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            branch TEXT NOT NULL,
            semester INTEGER NOT NULL,
            registered_contact TEXT,
            is_active INTEGER DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS examinations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            academic_year TEXT,
            semester INTEGER,
            branch TEXT,
            subject_name TEXT NOT NULL,
            subject_code TEXT,
            exam_date TEXT NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT,
            release_time TEXT,
            status TEXT DEFAULT 'draft'
        );

        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_name TEXT UNIQUE NOT NULL,
            capacity INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS seating_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            examination_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            room_id INTEGER NOT NULL,
            seat_number TEXT NOT NULL,
            version INTEGER DEFAULT 1,
            FOREIGN KEY (examination_id) REFERENCES examinations(id),
            FOREIGN KEY (student_id) REFERENCES students(id),
            FOREIGN KEY (room_id) REFERENCES rooms(id),
            UNIQUE (examination_id, student_id, version),
            UNIQUE (examination_id, room_id, seat_number, version)
        );

        CREATE TABLE IF NOT EXISTS otp_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            otp_hash TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            attempts INTEGER DEFAULT 0,
            verified INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id)
        );

        CREATE TABLE IF NOT EXISTS seating_versions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            examination_id INTEGER NOT NULL,
            version INTEGER NOT NULL,
            uploaded_file TEXT,
            approved INTEGER DEFAULT 0,
            approved_by INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (examination_id) REFERENCES examinations(id),
            FOREIGN KEY (approved_by) REFERENCES admins(id),
            UNIQUE (examination_id, version)
        );

        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            is_read INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id)
        );

        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            admin_id INTEGER,
            action TEXT NOT NULL,
            details TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (admin_id) REFERENCES admins(id)
        );
    """)

    connection.commit()
    connection.close()

    print("ExamEase database initialized successfully!")


if __name__ == "__main__":
    initialize_database()
