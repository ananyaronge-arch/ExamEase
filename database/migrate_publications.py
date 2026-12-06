from database.db import get_connection


def migrate():
    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        connection.execute("""
            CREATE TABLE IF NOT EXISTS seating_publications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                examination_id INTEGER NOT NULL,
                seating_version_id INTEGER NOT NULL,
                scheduled_release_at TEXT NOT NULL,
                published_at TEXT,
                published_by INTEGER,
                status TEXT NOT NULL DEFAULT 'Scheduled',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (examination_id)
                    REFERENCES examinations(id),

                FOREIGN KEY (seating_version_id)
                    REFERENCES seating_versions(id),

                FOREIGN KEY (published_by)
                    REFERENCES admins(id),

                UNIQUE (seating_version_id)
            )
        """)

        connection.commit()

        print("Publication database table created successfully!")

    except Exception as error:
        connection.rollback()
        print("Migration failed:", error)

    finally:
        connection.close()


if __name__ == "__main__":
    migrate()