
import pytest

from database import db
from services import seating_validator


@pytest.fixture
def seating_db(tmp_path, monkeypatch):
    test_path = tmp_path / "seating_test.db"
    monkeypatch.setattr(db, "DB_PATH", test_path)
    monkeypatch.setattr(
        seating_validator, "get_connection", db.get_connection
    )

    db.initialize_database()

    connection = db.get_connection()

    connection.execute(
        "INSERT INTO students (prn, name, branch, semester) VALUES (?, ?, ?, ?)",
        ("TEST001", "Aarav Patil", "AIML", 5)
    )

    connection.execute(
        "INSERT INTO students (prn, name, branch, semester, is_active) VALUES (?, ?, ?, ?, ?)",
        ("TEST002", "Ananya Sharma", "CSE", 3, 0)
    )

    connection.execute(
        "INSERT INTO rooms (room_name, capacity) VALUES (?, ?)",
        ("Room A", 2)
    )

    connection.commit()
    connection.close()


def valid_record(prn="TEST001", name="Aarav Patil",
                 room="Room A", seat="A1"):
    return {
        "PRN": prn,
        "Student Name": name,
        "Room": room,
        "Seat Number": seat
    }


def test_valid_seating_record(seating_db):
    result = seating_validator.validate_seating_records(
        [valid_record()]
    )

    assert result["total"] == 1
    assert result["valid"] == 1
    assert result["invalid"] == 0


def test_unregistered_student_is_rejected(seating_db):
    result = seating_validator.validate_seating_records(
        [valid_record(prn="UNKNOWN")]
    )

    assert result["invalid"] == 1
    assert "PRN not registered" in result["records"][0]["Errors"]


def test_inactive_student_is_rejected(seating_db):
    result = seating_validator.validate_seating_records(
        [valid_record(prn="TEST002", name="Ananya Sharma")]
    )

    assert result["invalid"] == 1
    assert "Student is inactive" in result["records"][0]["Errors"]


def test_duplicate_prn_is_rejected(seating_db):
    records = [
        valid_record(seat="A1"),
        valid_record(seat="A2")
    ]

    result = seating_validator.validate_seating_records(records)

    assert result["invalid"] == 2
    assert all(
        "Duplicate PRN" in record["Errors"]
        for record in result["records"]
    )


def test_duplicate_seat_is_rejected(seating_db):
    records = [
        valid_record(prn="TEST001", seat="A1"),
        valid_record(prn="TEST002", name="Ananya Sharma", seat="A1")
    ]

    result = seating_validator.validate_seating_records(records)

    assert all(
        "Duplicate seat number" in record["Errors"]
        for record in result["records"]
    )


def test_room_capacity_is_checked(seating_db):
    records = [
        valid_record(seat="A1"),
        valid_record(prn="TEST002", name="Ananya Sharma", seat="A2"),
        valid_record(prn="UNKNOWN", name="Unknown Student", seat="A3")
    ]

    result = seating_validator.validate_seating_records(records)

    assert all(
        "Room capacity exceeded" in record["Errors"]
        for record in result["records"]
    )
