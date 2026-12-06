from database.db import get_connection

connection = get_connection()

tables = connection.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    AND name = 'seating_publications'
""").fetchall()

print("PUBLICATION TABLE:")
for table in tables:
    print(table["name"])

columns = connection.execute("""
    PRAGMA table_info(seating_publications)
""").fetchall()

print("\nTABLE COLUMNS:")
for column in columns:
    print(column["name"], "-", column["type"])

connection.close()