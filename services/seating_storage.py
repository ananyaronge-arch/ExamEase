
import uuid
from pathlib import Path

from database.db import get_connection


BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"


def save_seating_draft(examination_id, records, pdf_bytes):
    """
    Save a fully validated seating arrangement as a draft.

    - Generates a new version number.
    - Stores the original PDF.
    - Saves seating allocations in SQLite.
    - Never approves or publishes the arrangement.
    """

    if not records:
        return {
            "success": False,
            "message": "No seating records were provided."
        }

    # Never save an arrangement containing invalid records.
    for record in records:
        if record.get("Validation Status") != "Valid":
            return {
                "success": False,
                "message": "All records must pass validation before saving."
            }

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    filename = f"seating_{uuid.uuid4().hex}.pdf"
    file_path = UPLOAD_DIR / filename
    relative_path = f"uploads/{filename}"

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        # Confirm that the examination exists.
        exam = connection.execute(
            "SELECT id FROM examinations WHERE id = ?",
            (examination_id,)
        ).fetchone()

        if not exam:
            raise ValueError("Selected examination does not exist.")

        # Generate the next version number.
        version_row = connection.execute(
            """
            SELECT COALESCE(MAX(version), 0) + 1 AS next_version
            FROM seating_versions
            WHERE examination_id = ?
            """,
            (examination_id,)
        ).fetchone()

        version = version_row["next_version"]

        # Resolve every student and room before saving.
        allocations = []

        for record in records:
            prn = str(record.get("PRN", "")).strip()
            room_name = str(record.get("Room", "")).strip()
            seat_number = str(record.get("Seat Number", "")).strip()

            if not prn or not room_name or not seat_number:
                raise ValueError("A seating record contains missing information.")

            student = connection.execute(
                """
                SELECT id FROM students
                WHERE prn = ? AND is_active = 1
                """,
                (prn,)
            ).fetchone()

            if not student:
                raise ValueError(f"Active student not found: {prn}")

            room = connection.execute(
                """
                SELECT id FROM rooms
                WHERE LOWER(TRIM(room_name)) = LOWER(TRIM(?))
                """,
                (room_name,)
            ).fetchone()

            if not room:
                raise ValueError(f"Registered room not found: {room_name}")

            allocations.append(
                (examination_id, student["id"], room["id"], seat_number, version)
            )

        # Store the original uploaded PDF.
        file_path.write_bytes(pdf_bytes)

        # Create an unapproved seating version.
        connection.execute(
            """
            INSERT INTO seating_versions
            (examination_id, version, uploaded_file, approved)
            VALUES (?, ?, ?, 0)
            """,
            (examination_id, version, relative_path)
        )

        # Save all seating allocations.
        connection.executemany(
            """
            INSERT INTO seating_records
            (examination_id, student_id, room_id, seat_number, version)
            VALUES (?, ?, ?, ?, ?)
            """,
            allocations
        )

        connection.commit()

        return {
            "success": True,
            "version": version,
            "records_saved": len(allocations),
            "message": f"Seating arrangement saved as Version {version} draft."
        }

    except Exception as error:
        connection.rollback()

        if file_path.exists():
            file_path.unlink()

        return {
            "success": False,
            "message": str(error)
        }

    finally:
        connection.close()
