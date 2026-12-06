
from collections import Counter
from database.db import get_connection


def validate_seating_records(records):
    """
    Validate extracted seating records against the ExamEase database.

    Checks:
    1. Student PRN registration and active status
    2. Room registration
    3. Duplicate PRNs
    4. Duplicate seat numbers within a room
    5. Room seating capacity

    Fetches only relevant students in batches instead of
    loading the entire student database into memory.
    """

    # Count duplicate PRNs
    prn_counts = Counter(
        str(record.get("PRN", "")).strip()
        for record in records
    )

    # Get only non-empty PRNs required for this validation
    required_prns = list({
        str(record.get("PRN", "")).strip()
        for record in records
        if str(record.get("PRN", "")).strip()
    })

    connection = get_connection()

    try:
        # Fetch only relevant students in safe batches
        student_lookup = {}

        batch_size = 900

        for start in range(0, len(required_prns), batch_size):
            batch = required_prns[start:start + batch_size]

            placeholders = ",".join("?" for _ in batch)

            students = connection.execute(
                f"""
                SELECT prn, name, is_active
                FROM students
                WHERE prn IN ({placeholders})
                """,
                batch
            ).fetchall()

            for student in students:
                student_lookup[student["prn"]] = student

        # Load registered rooms
        rooms = connection.execute(
            """
            SELECT room_name, capacity
            FROM rooms
            """
        ).fetchall()

        room_lookup = {
            room["room_name"].strip().casefold(): room
            for room in rooms
        }

    finally:
        connection.close()

    # Count duplicate seats within each room
    seat_counts = Counter(
        (
            str(record.get("Room", "")).strip().casefold(),
            str(record.get("Seat Number", "")).strip().casefold()
        )
        for record in records
    )

    # Count assigned seats in each room
    room_counts = Counter(
        str(record.get("Room", "")).strip().casefold()
        for record in records
    )

    validated_records = []

    for record in records:

        prn = str(record.get("PRN", "")).strip()
        room_name = str(record.get("Room", "")).strip()
        seat_number = str(record.get("Seat Number", "")).strip()

        errors = []

        # Student validation
        student = student_lookup.get(prn)

        if not student:
            errors.append("PRN not registered")

        elif not student["is_active"]:
            errors.append("Student is inactive")

        # Student name comparison
        elif (
            record.get("Student Name", "").strip().casefold()
            != student["name"].strip().casefold()
        ):
            errors.append("Student name does not match registered name")

        # Duplicate PRN validation
        if prn_counts[prn] > 1:
            errors.append("Duplicate PRN in seating arrangement")

        # Room validation
        room_key = room_name.casefold()
        room = room_lookup.get(room_key)

        if not room:
            errors.append("Room not registered")

        # Seat validation
        seat_key = (room_key, seat_number.casefold())

        if seat_counts[seat_key] > 1:
            errors.append("Duplicate seat number in room")

        # Room capacity validation
        if room and room_counts[room_key] > room["capacity"]:
            errors.append("Room capacity exceeded")

        validated_records.append({
            "PRN": prn,
            "Student Name": record.get("Student Name", ""),
            "Room": room_name,
            "Seat Number": seat_number,
            "Validation Status": (
                "Valid" if not errors else "Invalid"
            ),
            "Errors": "; ".join(errors) if errors else "None"
        })

    valid_count = sum(
        1 for record in validated_records
        if record["Validation Status"] == "Valid"
    )

    invalid_count = len(validated_records) - valid_count

    return {
        "records": validated_records,
        "total": len(validated_records),
        "valid": valid_count,
        "invalid": invalid_count
    }
