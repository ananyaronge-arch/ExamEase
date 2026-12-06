from database.db import get_connection

connection = get_connection()

print("\n===== SEATING VERSION =====")

versions = connection.execute("""
    SELECT id, version, approved, status,
           approved_by, decided_at
    FROM seating_versions
""").fetchall()

for row in versions:
    print(dict(row))

print("\n===== AUDIT HISTORY =====")

logs = connection.execute("""
    SELECT admin_id, action, details, created_at
    FROM audit_logs
    ORDER BY id DESC
    LIMIT 5
""").fetchall()

for row in logs:
    print(dict(row))

connection.close()