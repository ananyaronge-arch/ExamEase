from datetime import datetime
from database.db import get_connection


def schedule_publication(examination_id, seating_version_id, release_at):
    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        version = connection.execute("""
            SELECT id, examination_id, status
            FROM seating_versions
            WHERE id = ?
        """, (seating_version_id,)).fetchone()

        if not version:
            return False, "Seating version not found."

        if version["examination_id"] != examination_id:
            return False, "The selected version does not belong to this examination."

        if version["status"] != "Approved":
            return False, "Only approved seating versions can be scheduled."

        existing = connection.execute("""
            SELECT id FROM seating_publications
            WHERE seating_version_id = ?
        """, (seating_version_id,)).fetchone()

        if existing:
            return False, "A publication schedule already exists for this version."

        connection.execute("""
            INSERT INTO seating_publications (
                examination_id,
                seating_version_id,
                scheduled_release_at,
                status
            )
            VALUES (?, ?, ?, 'Scheduled')
        """, (examination_id, seating_version_id, release_at))

        connection.commit()
        return True, "Seating publication scheduled successfully."

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()


def publish_due_seatings(admin_id=None):
    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        now = datetime.now().isoformat(timespec="seconds")

        due_publications = connection.execute("""
            SELECT
                sp.id,
                sp.examination_id,
                sp.seating_version_id,
                sv.version
            FROM seating_publications sp
            JOIN seating_versions sv
                ON sv.id = sp.seating_version_id
            WHERE sp.status = 'Scheduled'
              AND sp.scheduled_release_at <= ?
              AND sv.status = 'Approved'
        """, (now,)).fetchall()

        published_count = 0

        for publication in due_publications:

            records = connection.execute("""
                SELECT DISTINCT student_id
                FROM seating_records
                WHERE examination_id = ?
                  AND version = ?
            """, (
                publication["examination_id"],
                publication["version"]
            )).fetchall()

            for record in records:
                connection.execute("""
                    INSERT INTO notifications (student_id, message)
                    VALUES (?, ?)
                """, (
                    record["student_id"],
                    "Your examination seating arrangement has been published. Please log in to view your seat details."
                ))

            connection.execute("""
                UPDATE seating_publications
                SET status = 'Published',
                    published_at = ?,
                    published_by = ?
                WHERE id = ? AND status = 'Scheduled'
            """, (
                now,
                admin_id,
                publication["id"]
            ))

            connection.execute("""
                UPDATE examinations
                SET status = 'published'
                WHERE id = ?
            """, (publication["examination_id"],))

            connection.execute("""
                INSERT INTO audit_logs (admin_id, action, details)
                VALUES (?, ?, ?)
            """, (
                admin_id,
                "SEATING_PUBLISHED",
                f"Published seating version {publication['version']} for examination ID {publication['examination_id']}."
            ))

            published_count += 1

        connection.commit()

        return True, published_count

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()