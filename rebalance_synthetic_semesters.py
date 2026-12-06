import sqlite3
from pathlib import Path

DB = Path("examease.db")
BACKUP = Path("examease_before_semester_rebalance.db")

if not DB.exists():
    raise FileNotFoundError(DB)

if BACKUP.exists():
    n = 1
    while Path(f"examease_before_semester_rebalance_{n}.db").exists():
        n += 1
    BACKUP = Path(f"examease_before_semester_rebalance_{n}.db")

con = sqlite3.connect(DB)

try:
    # Create a safe database backup
    backup = sqlite3.connect(BACKUP)
    con.backup(backup)
    backup.close()
    print("Backup created:", BACKUP)

    con.execute("BEGIN IMMEDIATE")

    before = con.execute(
        "SELECT COUNT(*) FROM students WHERE prn LIKE 'SYNTH26%'"
    ).fetchone()[0]

    # Assign semesters in PRN order separately for each branch
    con.execute("""
        CREATE TEMP TABLE semester_map (
            prn TEXT PRIMARY KEY,
            semester INTEGER NOT NULL
        )
    """)

    con.execute("""
        INSERT INTO semester_map (prn, semester)
        SELECT
            prn,
            CASE
                ((ROW_NUMBER() OVER (
                    PARTITION BY branch
                    ORDER BY CAST(SUBSTR(prn, 8) AS INTEGER)
                ) - 1) % 4)
                WHEN 0 THEN 1
                WHEN 1 THEN 3
                WHEN 2 THEN 5
                WHEN 3 THEN 7
            END
        FROM students
        WHERE prn LIKE 'SYNTH26%'
    """)

    con.execute("""
        UPDATE students
        SET semester = (
            SELECT semester_map.semester
            FROM semester_map
            WHERE semester_map.prn = students.prn
        )
        WHERE prn LIKE 'SYNTH26%'
    """)

    after = con.execute(
        "SELECT COUNT(*) FROM students WHERE prn LIKE 'SYNTH26%'"
    ).fetchone()[0]

    if before != after or after != 999997:
        raise RuntimeError("Student count verification failed")

    distribution = con.execute("""
        SELECT branch, semester, COUNT(*)
        FROM students
        WHERE prn LIKE 'SYNTH26%'
        GROUP BY branch, semester
        ORDER BY branch, semester
    """).fetchall()

    con.execute("DROP TABLE semester_map")
    con.commit()

    print("\nSEMESTER REBALANCING SUCCESSFUL")
    print("Synthetic students:", after)
    print("\nDEPARTMENT / SEMESTER DISTRIBUTION:")
    for row in distribution:
        print(row)

    print("\nOriginal non-synthetic students:",
          con.execute(
              "SELECT COUNT(*) FROM students WHERE prn NOT LIKE 'SYNTH26%'"
          ).fetchone()[0])

except Exception:
    con.rollback()
    raise

finally:
    con.close()