
import sqlite3
from datetime import datetime, timedelta

from database.db import get_connection


def seed_demo_database():
    connection = get_connection()

    try:
        existing = connection.execute(
            "SELECT COUNT(*) FROM students"
        ).fetchone()[0]

        if existing > 0:
            print("Demo database already contains data. Skipping seed.")
            return

        connection.execute("BEGIN IMMEDIATE")

        first_names = [
            "Aarav", "Ananya", "Rohan", "Priya", "Ishaan",
            "Sneha", "Aditya", "Kavya", "Arjun", "Neha"
        ]

        last_names = [
            "Patil", "Sharma", "Ronge", "Kulkarni", "Joshi",
            "Pawar", "Shinde", "Gupta", "Kadam", "More"
        ]

        students = []

        for i in range(1, 201):
            name = (
                first_names[(i - 1) % len(first_names)]
                + " "
                + last_names[(i - 1) % len(last_names)]
            )

            students.append((
                f"DEMO2026{i:04d}",
                name,
                "Artificial Intelligence and ML",
                5,
                "9000000000"
            ))

        connection.executemany("""
            INSERT INTO students
            (prn, name, branch, semester, registered_contact)
            VALUES (?, ?, ?, ?, ?)
        """, students)

        rooms = [
            ("Demo Room 101", 50),
            ("Demo Room 102", 50),
            ("Demo Room 103", 50),
            ("Demo Room 104", 50),
            ("Demo Room 105", 50)
        ]

        connection.executemany("""
            INSERT INTO rooms (room_name, capacity)
            VALUES (?, ?)
        """, rooms)

        subjects = [
            ("Artificial Intelligence", "AIML501"),
            ("Machine Learning", "AIML502"),
            ("Deep Learning", "AIML503"),
            ("Data Science", "AIML504"),
            ("Natural Language Processing", "AIML505")
        ]

        exam_ids = []

        for i, (subject, code) in enumerate(subjects):
            exam_date = (
                datetime.now().date() + timedelta(days=8 + i)
            ).isoformat()

            cursor = connection.execute("""
                INSERT INTO examinations (
                    name, academic_year, semester, branch,
                    subject_name, subject_code, exam_date,
                    start_time, end_time, release_time, status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                subject + " Examination",
                "2026-27",
                5,
                "Artificial Intelligence and ML",
                subject,
                code,
                exam_date,
                "09:00",
                "12:00",
                None,
                "draft"
            ))

            exam_ids.append(cursor.lastrowid)

        # Published seating arrangement for the first examination.
        cursor = connection.execute("""
            INSERT INTO seating_versions (
                examination_id, version, uploaded_file,
                approved, approved_by, status, decided_at
            )
            VALUES (?, 1, ?, 1, NULL, 'Approved', CURRENT_TIMESTAMP)
        """, (exam_ids[0], "demo_seating.csv"))

        published_version_id = cursor.lastrowid

        for i in range(50):
            student_id = i + 1
            room_id = 1 if i < 25 else 2
            seat_number = f"A{(i % 25) + 1:02d}"

            connection.execute("""
                INSERT INTO seating_records (
                    examination_id, student_id, room_id,
                    seat_number, version
                )
                VALUES (?, ?, ?, ?, 1)
            """, (
                exam_ids[0], student_id, room_id, seat_number
            ))

            connection.execute("""
                INSERT INTO notifications (student_id, message)
                VALUES (?, ?)
            """, (
                student_id,
                "Demo: Your examination seating arrangement has been published."
            ))

        now = datetime.now().isoformat(timespec="seconds")
        past = (
            datetime.now() - timedelta(minutes=5)
        ).isoformat(timespec="seconds")

        connection.execute("""
            INSERT INTO seating_publications (
                examination_id, seating_version_id,
                scheduled_release_at, published_at,
                published_by, status
            )
            VALUES (?, ?, ?, ?, NULL, 'Published')
        """, (
            exam_ids[0], published_version_id, past, now
        ))

        connection.execute("""
            UPDATE examinations
            SET status = 'published'
            WHERE id = ?
        """, (exam_ids[0],))

        # Pending seating arrangement for the second examination.
        cursor = connection.execute("""
            INSERT INTO seating_versions (
                examination_id, version, uploaded_file,
                approved, status
            )
            VALUES (?, 1, ?, 0, 'Pending')
        """, (exam_ids[1], "demo_pending_seating.csv"))

        for i in range(20):
            connection.execute("""
                INSERT INTO seating_records (
                    examination_id, student_id, room_id,
                    seat_number, version
                )
                VALUES (?, ?, ?, ?, 1)
                        """, (
                exam_ids[1],
                i + 1,
                3,
                f"B{i + 1:02d}"
            ))
        connection.commit()

        print("Demo database seeded successfully!")
        print("Students: 200")
        print("Examinations: 5")
        print("Rooms: 5")
        print("Published seating records: 50")
        print("Pending seating records: 20")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
