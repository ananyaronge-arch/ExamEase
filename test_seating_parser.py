
import fitz

from services.seating_parser import parse_seating_text


# Open the sample seating PDF
pdf = fitz.open("Sample_Seating_Arrangement.pdf")

# Extract text from all pages
full_text = ""

for page in pdf:
    full_text += page.get_text("text") + "\n"

pdf.close()

# Detect student seating records
records = parse_seating_text(full_text)

print("\n========== EXAMEASE PARSER TEST ==========\n")

print("Total students detected:", len(records))

for record in records:
    print(record)

print("\n==========================================")

if len(records) == 5:
    print("SUCCESS: All five student records detected!")
else:
    print("CHECK REQUIRED: Expected five student records.")
