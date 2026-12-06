
import sqlite3
import random
import time
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "examease.db"

FIRST_NAMES = [
    "Aarav", "Ananya", "Rohan", "Priya", "Ishaan",
    "Sneha", "Aditya", "Kavya", "Arjun", "Neha",
    "Rahul", "Aditi", "Sahil", "Pooja", "Vihaan",
    "Meera", "Karan", "Ira", "Dev", "Sana",
    "Atharva", "Riya", "Om", "Tanvi", "Vedant",
    "Siddharth", "Shreya", "Nikhil", "Mihir", "Diya",
    "Aryan", "Isha", "Yash", "Pranav", "Anushka",
    "Akash", "Madhura", "Varun", "Avani", "Harsh",
    "Sakshi", "Saurabh", "Manasi", "Abhishek", "Gauri",
    "Tanish", "Rutuja", "Soham", "Pallavi", "Ayesha"
]

MIDDLE_NAMES = [
    "Raj", "Kumar", "Vijay", "Ashok", "Suresh",
    "Ramesh", "Anil", "Sunil", "Prakash", "Deepak",
    "Mohan", "Dilip", "Shankar", "Mahesh", "Nitin",
    "Ravi", "Ajay", "Santosh", "Madhav", "Ganesh",
    "Arun", "Milind", "Vikas", "Sachin", "Amit",
    "Kiran", "Vinay", "Pradeep", "Shiv", "Raghav",
    "Manoj", "Uday", "Abhay", "Nilesh", "Sameer",
    "Vivek", "Anand", "Chandrakant", "Dhananjay", "Sanjay",
    "Bharat", "Gopal", "Hemant", "Jayant", "Keshav",
    "Mukesh", "Narendra", "Rohit", "Tushar", "Yogesh"
]

LAST_NAMES = [
    "Patil", "Sharma", "Ronge", "Kulkarni", "Deshmukh",
    "Joshi", "Pawar", "Jadhav", "Shinde", "Gupta",
    "Kadam", "More", "Chavan", "Singh", "Verma",
    "Naik", "Mane", "Bhosale", "Kale", "Reddy",
    "Mishra", "Thakur", "Yadav", "Mehta", " Shah",
    "Nair", "Iyer", "Rao", "Pillai", "Kapoor",
    "Malhotra", "Saxena", "Bhat", "Shetty", "Gokhale",
    "Apte", "Ranade", "Sane", "Phadke", "Salunkhe",
    "Gaikwad", "Kamble", "Wagh", "Lokhande", "Sawant",
    "Desai", "Choudhary", "Bhandari", "Tripathi", "Mhatre"
]

def main():
    rng = random.Random(20261206)

    # Build and shuffle all possible full-name combinations.
    names = [
        f"{first} {middle} {last}"
        for first in FIRST_NAMES
        for middle in MIDDLE_NAMES
        for last in LAST_NAMES
    ]
    rng.shuffle(names)

    connection = sqlite3.connect(DB_PATH, timeout=60)

    try:
        rows = connection.execute(
            "SELECT id FROM students WHERE prn LIKE 'SYNTH26%' ORDER BY id"
        ).fetchall()

        total = len(rows)
        print(f"Synthetic students found: {total:,}")
        print(f"Available name combinations: {len(names):,}")

        updates = []
        for index, (student_id,) in enumerate(rows):
            name = names[index % len(names)]
            updates.append((name, student_id))

            if len(updates) >= 10000:
                connection.executemany(
                    "UPDATE students SET name=? WHERE id=?",
                    updates
                )
                connection.commit()
                print(f"Updated: {index + 1:,}/{total:,}")
                updates.clear()

        if updates:
            connection.executemany(
                "UPDATE students SET name=? WHERE id=?",
                updates
            )
            connection.commit()

        print("\nNAME UPDATE COMPLETED!")
        print(f"Students updated: {total:,}")

        sample = connection.execute(
            """
            SELECT prn, name, branch
            FROM students
            WHERE prn LIKE 'SYNTH26%'
            LIMIT 10
            """
        ).fetchall()

        print("\nSample updated records:")
        for row in sample:
            print(row)

    finally:
        connection.close()

if __name__ == "__main__":
    main()
