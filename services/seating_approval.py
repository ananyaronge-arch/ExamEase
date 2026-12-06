from database.db import get_connection


def approve_seating(version_id, admin_id):
    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        version = connection.execute(
            """
            SELECT id, examination_id, version, status
            FROM seating_versions
            WHERE id = ?
            """,
            (version_id,)
        ).fetchone()

        if not version:
            return False, "Seating version not found."

        if version["status"] != "Pending":
            return False, "Only pending versions can be approved."

        connection.execute(
            """
            UPDATE seating_versions
            SET status = 'Approved',
                approved = 1,
                approved_by = ?,
                rejection_reason = NULL,
                decided_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (admin_id, version_id)
        )

        connection.execute(
            """
            INSERT INTO audit_logs (admin_id, action, details)
            VALUES (?, ?, ?)
            """,
            (
                admin_id,
                "SEATING_APPROVED",
                f"Approved seating version {version['version']} "
                f"for examination ID {version['examination_id']}."
            )
        )

        connection.commit()
        return True, "Seating arrangement approved successfully."

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()


def reject_seating(version_id, admin_id, reason):
    connection = get_connection()

    try:
        reason = reason.strip()

        if not reason:
            return False, "Please provide a rejection reason."

        if len(reason) > 1000:
            return False, "Rejection reason must be under 1000 characters."

        connection.execute("BEGIN IMMEDIATE")

        version = connection.execute(
            """
            SELECT id, examination_id, version, status
            FROM seating_versions
            WHERE id = ?
            """,
            (version_id,)
        ).fetchone()

        if not version:
            return False, "Seating version not found."

        if version["status"] != "Pending":
            return False, "Only pending versions can be rejected."

        connection.execute(
            """
            UPDATE seating_versions
            SET status = 'Rejected',
                approved = 0,
                approved_by = ?,
                rejection_reason = ?,
                decided_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (admin_id, reason, version_id)
        )

        connection.execute(
            """
            INSERT INTO audit_logs (admin_id, action, details)
            VALUES (?, ?, ?)
            """,
            (
                admin_id,
                "SEATING_REJECTED",
                f"Rejected seating version {version['version']} "
                f"for examination ID {version['examination_id']}. "
                f"Reason: {reason}"
            )
        )

        connection.commit()
        return True, "Seating arrangement rejected successfully."

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()