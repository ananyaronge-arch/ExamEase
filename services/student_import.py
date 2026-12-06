
import pandas as pd
from io import BytesIO
from database.db import get_connection


REQUIRED_COLUMNS = ["prn", "name", "branch", "semester"]


def import_students(file_bytes, file_name):
    # Read CSV or Excel file
    try:
        if file_name.lower().endswith(".csv"):
            df = pd.read_csv(BytesIO(file_bytes), dtype=str)
        elif file_name.lower().endswith((".xlsx", ".xlsm")):
            df = pd.read_excel(BytesIO(file_bytes), dtype=str)
        else:
            return {"success": 0, "failed": 0,
                    "errors": ["Unsupported file format. Use CSV or XLSX."]}

    except Exception as error:
        return {"success": 0, "failed": 0,
                "errors": [f"Could not read file: {error}"]}

    # Standardize column names
    df.columns = [
        str(column).strip().lower().replace(" ", "_")
        for column in df.columns
    ]

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        return {
            "success": 0,
            "failed": len(df),
            "errors": [
                "Missing required columns: " + ", ".join(missing_columns)
            ]
        }

    connection = get_connection()
    success = 0
    failed = 0
    errors = []
    seen_prns = set()

    try:
        for index, row in df.iterrows():
            row_number = index + 2

            def clean(value):
                if pd.isna(value):
                    return ""
                return str(value).strip()

            prn = clean(row["prn"])
            name = clean(row["name"])
            branch = clean(row["branch"])
            semester_text = clean(row["semester"])
            contact = clean(row["contact"]) if "contact" in df.columns else ""

            if not all([prn, name, branch, semester_text]):
                failed += 1
                errors.append(f"Row {row_number}: Required field is empty.")
                continue

            if prn in seen_prns:
                failed += 1
                errors.append(f"Row {row_number}: Duplicate PRN in uploaded file ({prn}).")
                continue

            seen_prns.add(prn)

            try:
                semester = int(float(semester_text))
                if semester < 1 or semester > 8:
                    raise ValueError
            except ValueError:
                failed += 1
                errors.append(f"Row {row_number}: Semester must be between 1 and 8.")
                continue

            try:
                connection.execute(
                    """
                    INSERT INTO students
                    (prn, name, branch, semester, registered_contact)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (prn, name, branch, semester, contact or None)
                )
                success += 1

            except Exception as error:
                failed += 1
                if "UNIQUE constraint failed" in str(error):
                    errors.append(f"Row {row_number}: PRN already exists ({prn}).")
                else:
                    errors.append(f"Row {row_number}: {error}")

        connection.commit()

    finally:
        connection.close()

    return {
        "success": success,
        "failed": failed,
        "errors": errors
    }
