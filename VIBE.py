# Jimmy Russ
# CIS261
# WK10 VIBE Coding

import os
import sys
from pathlib import Path
from typing import TypedDict


DATA_FILE = Path("student_grades.txt")


class Student(TypedDict):
    name: str
    id: str
    test1: float
    test2: float
    test3: float
    average: float
    grade: str


def calculate_average(test1: float, test2: float, test3: float) -> float:
    return (test1 + test2 + test3) / 3


def calculate_grade(average: float) -> str:
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def make_student(
    name: str, student_id: str, test1: float, test2: float, test3: float
) -> Student:
    average = calculate_average(test1, test2, test3)
    return {
        "name": name,
        "id": student_id,
        "test1": test1,
        "test2": test2,
        "test3": test3,
        "average": average,
        "grade": calculate_grade(average),
    }


def load_students(file_path: Path = DATA_FILE) -> list[Student]:
    students: list[Student] = []
    try:
        with file_path.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                fields = line.rstrip("\n").split("|")
                try:
                    if len(fields) != 7:
                        raise ValueError("expected seven pipe-delimited fields")

                    name, student_id = fields[:2]
                    test1, test2, test3 = (float(value) for value in fields[2:5])
                    float(fields[5])  # Validate the saved average field.
                    if fields[6] not in {"A", "B", "C", "D", "F"}:
                        raise ValueError("invalid saved letter grade")
                    if not name.strip() or not student_id.strip():
                        raise ValueError("student name and ID cannot be empty")
                    if any(not 0 <= score <= 100 for score in (test1, test2, test3)):
                        raise ValueError("test scores must be from 0 to 100")
                    if any(student["id"] == student_id for student in students):
                        raise ValueError(f"duplicate student ID {student_id!r}")

                    # Recompute derived values so loaded data stays consistent.
                    students.append(make_student(name, student_id, test1, test2, test3))
                except ValueError as error:
                    print(f"Skipping line {line_number} in {file_path}: {error}.")
    except FileNotFoundError:
        print(f"No saved records found at {file_path}; starting with an empty class.")
    except OSError as error:
        print(f"Could not load student records from {file_path}: {error}")

    return students


def save_students(students: list[Student], file_path: Path = DATA_FILE) -> bool:
    try:
        with file_path.open("w", encoding="utf-8") as file:
            for student in students:
                file.write(
                    f"{student['name']}|{student['id']}|"
                    f"{student['test1']:.2f}|{student['test2']:.2f}|"
                    f"{student['test3']:.2f}|{student['average']:.2f}|"
                    f"{student['grade']}\n"
                )
    except OSError as error:
        print(f"Could not save student records to {file_path}: {error}")
        return False

    print(f"Saved {len(students)} student record(s) to {file_path}.")
    return True


def display_students(students: list[Student]) -> None:
    if not students:
        print("There are no student records to display.")
        return

    print(
        f"{'Name':<22} {'Student ID':<14} {'Test 1':>8} {'Test 2':>8} "
        f"{'Test 3':>8} {'Average':>9} {'Grade':>5}"
    )
    print("-" * 80)
    for student in students:
        print(
            f"{student['name']:<22} {student['id']:<14} "
            f"{student['test1']:>8.2f} {student['test2']:>8.2f} "
            f"{student['test3']:>8.2f} {student['average']:>9.2f} "
            f"{student['grade']:>5}"
        )


def add_student(students: list[Student]) -> None:
    name = input("Student name: ").strip()
    student_id = input("Student ID: ").strip()
    if not name or not student_id:
        print("Name and student ID cannot be empty.")
        return
    if "|" in name or "|" in student_id:
        print("Name and student ID cannot contain the | character.")
        return
    if any(student["id"] == student_id for student in students):
        print(f"A student with ID {student_id!r} already exists.")
        return

    scores: list[float] = []
    for test_number in range(1, 4):
        while True:
            entered_score = input(f"Test {test_number} score (0-100): ").strip()
            try:
                score = float(entered_score)
            except ValueError:
                print("Enter a number between 0 and 100.")
                continue
            if not 0 <= score <= 100:
                print("Score must be between 0 and 100.")
                continue
            scores.append(score)
            break

    student = make_student(name, student_id, scores[0], scores[1], scores[2])
    students.append(student)
    print(
        f"Added {student['name']}: average {student['average']:.2f}, "
        f"grade {student['grade']}."
    )
    save_students(students)


def show_statistics(students: list[Student]) -> None:
    if not students:
        print("Class statistics are unavailable because there are no student records.")
        return

    averages = [student["average"] for student in students]
    print(f"Highest average: {max(averages):.2f}")
    print(f"Lowest average:  {min(averages):.2f}")
    print(f"Class average:   {sum(averages) / len(averages):.2f}")


def search_students(students: list[Student]) -> None:
    search_name = input("Enter all or part of the student name: ").strip().casefold()
    if not search_name:
        print("Enter a name to search for.")
        return
    matches = [
        student for student in students
        if search_name in student["name"].casefold()
    ]
    if not matches:
        print(f"No student named {search_name!r} was found.")
        return
    display_students(matches)


def show_menu() -> None:
    print("\nStudent Grade Calculator")
    print("1. Add a student")
    print("2. Display all students")
    print("3. Show class statistics")
    print("4. Search by student name")
    print("5. Save student records")
    print("Press ESC to save and exit.")


def read_menu_choice() -> str:
    if not sys.stdin.isatty():
        try:
            return input("Select an option (or type ESC to exit): ").strip().casefold()
        except EOFError:
            return "\x1b"

    if os.name == "nt":
        import msvcrt

        choice = msvcrt.getwch()
    else:
        import termios
        import tty

        file_descriptor = sys.stdin.fileno()
        previous_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setraw(file_descriptor)
            choice = sys.stdin.read(1)
        finally:
            termios.tcsetattr(
                file_descriptor, termios.TCSADRAIN, previous_settings
            )

    print("ESC" if choice == "\x1b" else choice)
    return choice.casefold()


def main() -> None:
    print("Student Grade Calculator (Option A: list of dictionaries)")
    students = load_students()

    while True:
        show_menu()
        choice = read_menu_choice()
        if choice in {"\x1b", "esc"}:
            save_students(students)
            print("Goodbye!")
            break
        if choice == "1":
            add_student(students)
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            show_statistics(students)
        elif choice == "4":
            search_students(students)
        elif choice == "5":
            save_students(students)
        else:
            print("Invalid option. Choose 1-5 or press ESC to exit.")


if __name__ == "__main__":
    main()
