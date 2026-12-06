
import sqlite3
import time
import random
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "examease.db"
TARGET_TOTAL = 1_000_000
BATCH_SIZE = 10_000

FIRST_NAMES = [
    "Aarav", "Ananya", "Rohan", "Priya", "Ishaan",
    "Sneha", "Aditya", "Kavya", "Arjun", "Neha",
    "Rahul", "Aditi", "Sahil", "Pooja", "Vihaan",
    "Meera", "Karan", "Ira", "Dev", "Sana"
]

LAST_NAMES = [
    "Patil", "Sharma", "Ronge", "Kulkarni", "Deshmukh",
    "Joshi", "Pawar", "Jadhav", "Shinde", "Gupta",
    "Kadam", "More", "Chavan", "Singh", "Verma",
    "Naik", "Mane", "Bhosale", "Kale", "Reddy"
]

BRANCHES = [
    "Artificial Intelligence and ML",
    "Computer Science and Engineering",
    "Information Technology",
    "Electronics and Telecommunication",
    "Mechanical Engineering",
    "Civil Engineering",
    "Electrical Engineering",
    "MBA"
]

def main():
    connection = sqlite3.connect(DB_PATH, timeout=60)
    connection.execute("PRAGMA journal_mode=WAL")
    connection.execute("PRAGMA synchronous=NORMAL")

    existing = connection.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    if existing >= TARGET_TOTAL:
        print(f"Already have {existing:,} students. Nothing to add.")
        connection.close()
        return

    remaining = TARGET_TOTAL - existing
    rng = random.Random(20261206)

    print(f"Existing students: {existing:,}")
    print(f"Synthetic students to add: {remaining:,}")
    print("Starting batch insertion...")

    start = time.time()
    inserted = 0

    try:
        for batch_start in range(0, remaining, BATCH_SIZE):
            batch_end = min(batch_start + BATCH_SIZE, remaining)
            batch = []

            for number in range(batch_start, batch_end):
                first = rng.choice(FIRST_NAMES)
                last = rng.choice(LAST_NAMES)
                name = f"{first} {last}"

                branch = BRANCHES[number % len(BRANCHES)]
                semester = (number % 8) + 1
                prn = f"SYNTH26{number + 1:07d}"

                batch.append((
                    prn,
                    name,
                    branch,
                    semester,
                    None
                ))

            connection.executemany(
                """
                INSERT OR IGNORE INTO students
                (prn, name, branch, semester, registered_contact)
                VALUES (?, ?, ?, ?, ?)
                """,
                batch
            )

            connection.commit()
            inserted += connection.execute(
                "SELECT changes()"
            ).fetchone()[0]

            print(
                f"Progress: {min(batch_end, remaining):,}"
                f"/{remaining:,} processed"
            )

        total = connection.execute(
            "SELECT COUNT(*) FROM students"
        ).fetchone()[0]

        elapsed = time.time() - start

        print("\nIMPORT COMPLETED")
        print(f"Students inserted: {inserted:,}")
        print(f"Total students: {total:,}")
        print(f"Time taken: {elapsed:.2f} seconds")
        print(f"Database size: "
              f"{DB_PATH.stat().st_size / (1024 * 1024):.2f} MB")

    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

if __name__ == "__main__":
    main()
