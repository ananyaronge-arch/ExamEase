
import sqlite3
import pandas as pd
import pytest

from database import db
from services.student_import import import_students


@pytest.fixture
def temporary_database(tmp_path, monkeypatch):
    test_path = tmp_path / "import_test.db"
    monkeypatch.setattr(db, "DB_PATH", test_path)

    db.initialize_database()

    yield test_path


def make_csv(data):
    return data.encode("utf-8")


def test_successful_csv_import(temporary_database):
    csv_data = make_csv(
        "prn,name,branch,semester\n"
        "TEST101,Aarav Patil,AIML,5\n"
        "TEST102,Ananya Sharma,CSE,3\n"
    )

    result = import_students(csv_data, "students.csv")

    assert result["success"] == 2
    assert result["failed"] == 0

    connection = sqlite3.connect(temporary_database)
    count = connection.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]
    connection.close()

    assert count == 2


def test_duplicate_prn_in_uploaded_file(temporary_database):
    csv_data = make_csv(
        "prn,name,branch,semester\n"
        "TEST201,Aarav Patil,AIML,5\n"
        "TEST201,Rohan Sharma,CSE,3\n"
    )

    result = import_students(csv_data, "students.csv")

    assert result["success"] == 1
    assert result["failed"] == 1
    assert any("Duplicate PRN" in error for error in result["errors"])


def test_invalid_semester_is_rejected(temporary_database):
    csv_data = make_csv(
        "prn,name,branch,semester\n"
        "TEST301,Aarav Patil,AIML,9\n"
    )

    result = import_students(csv_data, "students.csv")

    assert result["success"] == 0
    assert result["failed"] == 1
    assert any("Semester must be between 1 and 8" in error
               for error in result["errors"])


def test_missing_required_column_is_rejected(temporary_database):
    csv_data = make_csv(
        "prn,name,semester\n"
        "TEST401,Aarav Patil,5\n"
    )

    result = import_students(csv_data, "students.csv")

    assert result["success"] == 0
    assert result["failed"] == 1
    assert any("Missing required columns" in error
               for error in result["errors"])


def test_unsupported_file_format_is_rejected(temporary_database):
    result = import_students(b"sample data", "students.txt")

    assert result["success"] == 0
    assert result["failed"] == 0
    assert any("Unsupported file format" in error
               for error in result["errors"])
