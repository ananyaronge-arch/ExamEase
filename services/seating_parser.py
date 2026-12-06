
import re


def parse_seating_text(text):
    """
    Extract student PRN, name, room and seat number
    from PDF-extracted seating arrangement text.
    """

    records = []
    current_room = None

    lines = text.splitlines()

    # Example: Room: Room 101
    room_pattern = re.compile(
        r"Room\s*:\s*(.+)",
        re.IGNORECASE
    )

    # Example: 2026001 Student One A01
    student_pattern = re.compile(
        r"^\s*([A-Z0-9]{7,})\s+(.+?)\s+([A-Z]\d{2,})\s*$",
        re.IGNORECASE
    )

    for line in lines:

        line = line.strip()

        if not line:
            continue

        # Detect room information
        room_match = room_pattern.search(line)

        if room_match:
            current_room = room_match.group(1).strip()
            continue

        # Detect student seating information
        student_match = student_pattern.match(line)

        if student_match:

            prn = student_match.group(1).strip()
            student_name = student_match.group(2).strip()
            seat_number = student_match.group(3).strip().upper()

            records.append({
                "PRN": prn,
                "Student Name": student_name,
                "Room": current_room or "Unknown",
                "Seat Number": seat_number
            })

    return records
