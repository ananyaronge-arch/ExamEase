
import sqlite3
from pathlib import Path
from datetime import date, timedelta

DB_PATH = Path("examease.db")

# One standard name for the AIML department.
departments = {
    "Artificial Intelligence and Machine Learning": {
        "code": "AIML",
        "old_name": "Artificial Intelligence and ML",
        "subjects": [
            "Python Programming",
            "Mathematics for Computing",
            "Digital Logic Design",
            "Problem Solving and Algorithms",
            "Introduction to Artificial Intelligence"
        ]
    },
    "Civil Engineering": {
        "code": "CIV",
        "subjects": [
            "Engineering Mechanics",
            "Surveying",
            "Building Materials",
            "Fluid Mechanics",
            "Structural Analysis"
        ]
    },
    "Computer Engineering": {
        "code": "COMP",
        "subjects": [
            "Data Structures",
            "Object Oriented Programming",
            "Computer Organization",
            "Database Management Systems",
            "Operating Systems"
        ]
    },
    "Computer Science and Engineering": {
        "code": "CSE",
        "subjects": [
            "Discrete Mathematics",
            "Data Structures and Algorithms",
            "Computer Networks",
            "Software Engineering",
            "Theory of Computation"
        ]
    },
    "Electrical Engineering": {
        "code": "ELE",
        "subjects": [
            "Circuit Theory",
            "Electrical Machines",
            "Power Systems",
            "Control Systems",
            "Power Electronics"
        ]
    },
    "Electronics and Telecommunication": {
        "code": "ETC",
        "subjects": [
            "Electronic Devices",
            "Analog Circuits",
            "Digital Electronics",
            "Signals and Systems",
            "Communication Systems"
        ]
    },
    "Information Technology": {
        "code": "IT",
        "subjects": [
            "Web Technologies",
            "Database Systems",
            "Network Fundamentals",
            "Cloud Computing",
            "Cyber Security"
        ]
    },
    "MBA": {
        "code": "MBA",
        "subjects": [
            "Principles of Management",
            "Financial Accounting",
            "Marketing Management",
            "Human Resource Management",
            "Business Analytics"
        ]
    },
    "Mechanical Engineering": {
        "code": "MECH",
        "subjects": [
            "Engineering Mechanics",
            "Thermodynamics",
            "Manufacturing Processes",
            "Fluid Mechanics",
            "Machine Design"
        ]
    }
}

semester_prefix = {
    1: "Foundations of",
    3: "Applied",
    5: "Advanced",
    7: "Emerging Trends in"
}

semesters = [1, 3, 5, 7]
academic_year = "2026-27"
exam_name = "SYNTHETIC ODD SEMESTER EXAMINATION 2026-27"

# Five examination dates: 14 to 18 December 2026.
first_exam_date = date(2026, 12, 14)

# Create a backup without overwriting an earlier backup.
backup_path = Path("examease_before_synthetic_exams.db")
number = 1

while backup_path.exists():
    backup_path = Path(
        f"examease_before_synthetic_exams_{number}.db"
    )
    number += 1

source = sqlite3.connect(DB_PATH)
backup = sqlite3.connect(backup_path)
source.backup(backup)
backup.close()
source.close()

print("Database backup created:", backup_path)

connection = sqlite3.connect(DB_PATH)

try:
    connection.execute("BEGIN IMMEDIATE")

    # Standardise only synthetic AIML students.
    old_branch = "Artificial Intelligence and ML"
    new_branch = "Artificial Intelligence and Machine Learning"

    old_count = connection.execute(
        "SELECT COUNT(*) FROM students WHERE branch = ?",
        (old_branch,)
    ).fetchone()[0]

    old_synthetic_count = connection.execute(
        """
        SELECT COUNT(*)
        FROM students
        WHERE branch = ?
          AND prn LIKE 'SYNTH26%'
        """,
        (old_branch,)
    ).fetchone()[0]

    if old_count != old_synthetic_count:
        raise RuntimeError(
            "AIML branch contains non-synthetic records. "
            "No branch names were changed."
        )

    connection.execute(
        """
        UPDATE students
        SET branch = ?
        WHERE branch = ?
          AND prn LIKE 'SYNTH26%'
        """,
        (new_branch, old_branch)
    )

    inserted = 0
    expected_codes = []

    for branch, details in departments.items():

        branch_code = details["code"]
        subjects = details["subjects"]

        for semester in semesters:

            prefix = semester_prefix[semester]

            for paper_number, subject in enumerate(subjects, 1):

                subject_code = (
                    f"SYN-{branch_code}-S{semester}-P{paper_number}"
                )

                expected_codes.append(subject_code)

                existing = connection.execute(
                    """
                    SELECT id
                    FROM examinations
                    WHERE subject_code = ?
                    """,
                    (subject_code,)
                ).fetchone()

                if existing:
                    continue

                exam_date = (
                    first_exam_date
                    + timedelta(days=paper_number - 1)
                ).isoformat()

                subject_name = f"{prefix} {subject}"

                connection.execute(
                    """
                    INSERT INTO examinations (
                        name,
                        academic_year,
                        semester,
                        branch,
                        subject_name,
                        subject_code,
                        exam_date,
                        start_time,
                        end_time,
                        release_time,
                        status
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        exam_name,
                        academic_year,
                        semester,
                        branch,
                        subject_name,
                        subject_code,
                        exam_date,
                        "09:00",
                        "12:00",
                        "08:30",
                        "draft"
                    )
                )

                inserted += 1

    # Verify all 180 expected examination codes exist.
    verified = 0

    for code in expected_codes:
        result = connection.execute(
            """
            SELECT COUNT(*)
            FROM examinations
            WHERE subject_code = ?
            """,
            (code,)
        ).fetchone()[0]

        if result != 1:
            raise RuntimeError(
                f"Verification failed for subject code: {code}"
            )

        verified += 1

    if verified != 180:
        raise RuntimeError("Expected 180 examination records.")

    connection.commit()

    print("\nEXAMINATION GENERATION SUCCESSFUL")
    print("Departments:", len(departments))
    print("Odd semesters:", semesters)
    print("Papers per semester: 5")
    print("Expected examinations:", 180)
    print("Newly inserted:", inserted)
    print("Verified examination codes:", verified)

    print(
        "Standardised synthetic AIML students:",
        old_synthetic_count
    )

    print(
        "Total examinations now:",
        connection.execute(
            "SELECT COUNT(*) FROM examinations"
        ).fetchone()[0]
    )

    print("\nAll generated examinations have draft status.")

except Exception:
    connection.rollback()
    print("\nERROR: Changes rolled back.")
    raise

finally:
    connection.close()
