from database.db import get_connection


def migrate():
    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(seating_versions)"
            ).fetchall()
        }

        if "status" not in columns:
            connection.execute("""
                ALTER TABLE seating_versions
                ADD COLUMN status TEXT NOT NULL DEFAULT 'Pending'
            """)

        if "rejection_reason" not in columns:
            connection.execute("""
                ALTER TABLE seating_versions
                ADD COLUMN rejection_reason TEXT
            """)

        if "decided_at" not in columns:
            connection.execute("""
                ALTER TABLE seating_versions
                ADD COLUMN decided_at TEXT
            """)

        connection.execute("""
            UPDATE seating_versions
            SET status = CASE
                WHEN approved = 1 THEN 'Approved'
                ELSE 'Pending'
            END
        """)

        connection.commit()
        print("Approval workflow database migration successful!")

    except Exception as error:
        connection.rollback()
        print("Migration failed:", error)

    finally:
        connection.close()


if __name__ == "__main__":
    migrate()