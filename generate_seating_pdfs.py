
import sqlite3
import re
import csv
from pathlib import Path
import fitz

DB = Path("examease.db")
OUTPUT = Path("generated_seating_pdfs")
STUDENTS_PER_PDF = 1000

OUTPUT.mkdir(exist_ok=True)

def safe_name(value):
    return re.sub(r"[^A-Za-z0-9_-]+", "_", value).strip("_")

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row

rooms = con.execute("""
    SELECT room_name, capacity
    FROM rooms
    ORDER BY room_name
""").fetchall()

total_capacity = sum(r["capacity"] for r in rooms)

if total_capacity < STUDENTS_PER_PDF:
    raise RuntimeError("Room capacity is insufficient.")

exams = con.execute("""
    SELECT id, name, subject_name, subject_code,
           exam_date, branch, semester
    FROM examinations
    WHERE subject_code LIKE 'SYN-%'
    ORDER BY branch, semester, subject_code
""").fetchall()

manifest = []
generated = 0
skipped = 0

for exam in exams:
    branch = exam["branch"]
    semester = exam["semester"]

    students = con.execute("""
        SELECT prn, name
        FROM students
        WHERE branch = ?
          AND semester = ?
          AND prn LIKE 'SYNTH26%'
        ORDER BY CAST(SUBSTR(prn, 8) AS INTEGER)
        LIMIT ?
    """, (branch, semester, STUDENTS_PER_PDF * 5)).fetchall()

    if len(students) < STUDENTS_PER_PDF:
        print("SKIPPED:", branch, semester, exam["subject_code"])
        skipped += 1
        continue

    # Determine the subject's position within its semester.
    same_group = [
        e for e in exams
        if e["branch"] == branch
        and e["semester"] == semester
    ]
    paper_index = next(
        i for i, e in enumerate(same_group)
        if e["id"] == exam["id"]
    )

    start = paper_index * STUDENTS_PER_PDF
    selected = students[start:start + STUDENTS_PER_PDF]

    if len(selected) != STUDENTS_PER_PDF:
        print("INSUFFICIENT STUDENTS:", exam["subject_code"])
        skipped += 1
        continue

    pdf = fitz.open()
    student_index = 0

    for room in rooms:
        if student_index >= STUDENTS_PER_PDF:
            break

        capacity = room["capacity"]
        room_students = selected[
            student_index:student_index + capacity
        ]

        if not room_students:
            break

        page = pdf.new_page(width=595, height=842)

        page.insert_text(
            (35, 35),
            "EXAMEASE - SYNTHETIC SEATING ARRANGEMENT",
            fontsize=12
        )
        page.insert_text(
            (35, 55),
            f"Department: {branch}",
            fontsize=8
        )
        page.insert_text(
            (35, 70),
            f"Semester: {semester} | Subject: {exam['subject_name']}",
            fontsize=8
        )
        page.insert_text(
            (35, 85),
            f"Subject Code: {exam['subject_code']} | Date: {exam['exam_date']}",
            fontsize=8
        )
        page.insert_text(
            (35, 110),
            f"Room: {room['room_name']}",
            fontsize=11
        )

        y = 132

        for seat_number, student in enumerate(room_students, start=1):
            seat = f"A{seat_number:02d}"
            line = f"{student['prn']} {student['name']} {seat}"

            page.insert_text(
                (35, y),
                line,
                fontsize=8
            )
            y += 11

        student_index += len(room_students)

    filename = (
        f"{safe_name(branch)}_SEM{semester}_"
        f"{safe_name(exam['subject_code'])}.pdf"
    )

    filepath = OUTPUT / filename
    pdf.set_metadata({
        "title": f"{branch} Semester {semester} Seating",
        "author": "ExamEase Synthetic Data Generator"
    })
    pdf.save(filepath)
    pdf.close()

    generated += 1

    manifest.append([
        exam["id"],
        branch,
        semester,
        exam["subject_name"],
        exam["subject_code"],
        exam["exam_date"],
        len(selected),
        filename
    ])

    print(f"GENERATED {generated}/160: {filename}")

with open(OUTPUT / "seating_manifest.csv", "w",
          newline="", encoding="utf-8-sig") as file:
    writer = csv.writer(file)
    writer.writerow([
        "Exam ID", "Department", "Semester",
        "Subject", "Subject Code", "Exam Date",
        "Student Count", "PDF Filename"
    ])
    writer.writerows(manifest)

con.close()

print("\n========== GENERATION SUMMARY ==========")
print("PDFs generated:", generated)
print("Examinations skipped:", skipped)
print("Students per PDF:", STUDENTS_PER_PDF)
print("Total seating allocations:", generated * STUDENTS_PER_PDF)
print("Output folder:", OUTPUT.resolve())
print("Manifest:", (OUTPUT / "seating_manifest.csv").resolve())
