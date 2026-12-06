from database.db import get_connection

connection = get_connection()

exams = connection.execute("""
    SELECT id, name, exam_date, start_time,
           release_time, status
    FROM examinations
""").fetchall()

for exam in exams:
    print(dict(exam))

connection.close()