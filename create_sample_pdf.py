
import fitz

pdf = fitz.open()
page = pdf.new_page()

page.insert_text(
    (60, 50),
    "UNIVERSITY EXAMINATION SEATING ARRANGEMENT",
    fontsize=16
)

lines = [
    "Examination: Winter Semester Examination 2026",
    "Subject: Operating Systems",
    "Subject Code: AIML501",
    "Date: 10 December 2026",
    "Room: Room 101",
    "",
    "PRN          STUDENT NAME       SEAT NUMBER",
    "2026001      Rahul Sharma       A01",
    "2026002      Priya Patil        A02",
]

y = 90

for line in lines:
    page.insert_text(
        (60, y),
        line,
        fontsize=11
    )
    y += 30

pdf.save("Sample_Seating_Arrangement.pdf")
pdf.close()

print("Updated sample seating PDF created successfully!")
