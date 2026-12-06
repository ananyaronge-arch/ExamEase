
import sqlite3
import pytest

from database import db


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    # Use a temporary database, never the real ExamEase database.
    test_path = tmp_path / "test_examease.db"
    monkeypatch.setattr(db, "DB_PATH", test_path)

    db.initialize_database()
    connection = db.get_connection()

    yield connection

    connection.close()


def test_required_tables_exist(test_db):
    tables = {
        row["name"]
        for row in test_db.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )
    }

    expected = {
        "admins",
        "students",
        "examinations",
        "rooms",
        "seating_records",
        "otp_requests",
        "seating_versions",
        "notifications",
        "audit_logs",
    }

    assert expected.issubset(tables)


def test_student_can_be_inserted(test_db):
    test_db.execute(
        """
        INSERT INTO students
        (prn, name, branch, semester)
        VALUES (?, ?, ?, ?)
        """,
        ("TEST001", "Aarav Patil", "AIML", 5)
    )

    student = test_db.execute(
        "SELECT * FROM students WHERE prn=?",
        ("TEST001",)
    ).fetchone()

    assert student is not None
    assert student["name"] == "Aarav Patil"


def test_duplicate_prn_is_rejected(test_db):
    student = ("TEST002", "Ananya Sharma", "CSE", 3)

    test_db.execute(
        "INSERT INTO students (prn, name, branch, semester) VALUES (?, ?, ?, ?)",
        student
    )

    with pytest.raises(sqlite3.IntegrityError):
        test_db.execute(
            "INSERT INTO students (prn, name, branch, semester) VALUES (?, ?, ?, ?)",
            student
        )


def test_invalid_seating_foreign_key_is_rejected(test_db):
    with pytest.raises(sqlite3.IntegrityError):
        test_db.execute(
            """
            INSERT INTO seating_records
            (examination_id, student_id, room_id, seat_number)
            VALUES (999, 999, 999, 'A1')
            """
        )
