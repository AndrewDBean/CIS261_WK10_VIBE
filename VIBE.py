#Andrew Bean
#CIS261
#WK10 VIBE Coding

import os
import sys
from typing import TypedDict


FILE_NAME = "student_grades.txt"
SECTION_WIDTH = 44


def print_section(title: str) -> None:
    border = "=" * SECTION_WIDTH
    print(f"\n{border}\n{title.center(SECTION_WIDTH)}\n{border}")


class Student(TypedDict):
    name: str
    id: str
    test1: float
    test2: float
    test3: float
    average: float
    grade: str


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


def load_students() -> list[Student]:
    students: list[Student] = []
    try:
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                fields = line.rstrip("\n").split("|")
                if len(fields) != 7:
                    print(f"Skipping invalid record on line {line_number}.")
                    continue

                name, student_id = fields[0].strip(), fields[1].strip()
                try:
                    scores = [float(fields[index]) for index in range(2, 5)]
                    if not name or not student_id or any(
                        score < 0 or score > 100 for score in scores
                    ):
                        raise ValueError
                except ValueError:
                    print(f"Skipping invalid record on line {line_number}.")
                    continue

                average = sum(scores) / len(scores)
                students.append(
                    {
                        "name": name,
                        "id": student_id,
                        "test1": scores[0],
                        "test2": scores[1],
                        "test3": scores[2],
                        "average": average,
                        "grade": calculate_grade(average),
                    }
                )
    except FileNotFoundError:
        return students
    except OSError as error:
        print(f"Could not load student records: {error}")
    return students


def save_students(students: list[Student]) -> int | None:
    try:
        with open(FILE_NAME, "w", encoding="utf-8") as file:
            for student in students:
                file.write(
                    f"{student['name']}|{student['id']}|"
                    f"{student['test1']:.2f}|{student['test2']:.2f}|"
                    f"{student['test3']:.2f}|{student['average']:.2f}|"
                    f"{student['grade']}\n"
                )
        return len(students)
    except OSError as error:
        print(f"Could not save student records: {error}")
        return None


def prompt_text(prompt: str, field_name: str) -> str:
    while True:
        value = input(prompt).strip()
        if not value:
            print(f"{field_name} cannot be blank.")
        elif "|" in value:
            print(f"{field_name} cannot contain the | character.")
        else:
            return value


def prompt_score(test_number: int) -> float:
    while True:
        try:
            score = float(input(f"Enter Test {test_number} score (0-100): "))
            if 0 <= score <= 100:
                return score
            print("Score must be between 0 and 100.")
        except ValueError:
            print("Please enter a valid number.")


def add_student(students: list[Student]) -> None:
    print_section("ADD STUDENT RECORD")
    print("Enter the student's information and three test scores.")
    name = prompt_text("  Student name : ", "Name")
    student_id = prompt_text("  Student ID   : ", "Student ID")
    scores = [prompt_score(number) for number in range(1, 4)]
    average = sum(scores) / len(scores)
    students.append(
        {
            "name": name,
            "id": student_id,
            "test1": scores[0],
            "test2": scores[1],
            "test3": scores[2],
            "average": average,
            "grade": calculate_grade(average),
        }
    )
    print(f"\nRecord added for {name}.")


def display_students(students: list[Student]) -> None:
    if not students:
        print("No student records to display.")
        return

    print_section("STUDENT RECORDS")
    name_width = max(4, *(len(student["name"]) for student in students))
    id_width = max(2, *(len(student["id"]) for student in students))
    heading = (
        f"{'Name':<{name_width}}  {'ID':<{id_width}}  "
        f"{'Test 1':>7}  {'Test 2':>7}  {'Test 3':>7}  "
        f"{'Average':>7}  Grade"
    )
    print(heading)
    print("-" * len(heading))
    for student in students:
        print(
            f"{student['name']:<{name_width}}  {student['id']:<{id_width}}  "
            f"{student['test1']:>7.2f}  {student['test2']:>7.2f}  "
            f"{student['test3']:>7.2f}  {student['average']:>7.2f}  "
            f"{student['grade']}"
        )


def display_statistics(students: list[Student]) -> None:
    print_section("CLASS STATISTICS")
    if not students:
        print("Class statistics are unavailable: no student records.")
        return

    highest = max(students, key=lambda student: student["average"])
    lowest = min(students, key=lambda student: student["average"])
    class_average = sum(student["average"] for student in students) / len(students)
    print(f"Highest average: {highest['name']} ({highest['average']:.2f})")
    print(f"Lowest average:  {lowest['name']} ({lowest['average']:.2f})")
    print(f"Class average:   {class_average:.2f}")


def search_student(students: list[Student]) -> None:
    print_section("SEARCH FOR A STUDENT")
    if not students:
        print("No student records to search.")
        return

    search_name = input("  Student name: ").strip().casefold()
    matches = [
        student for student in students
        if student["name"].casefold() == search_name
    ]
    if matches:
        display_students(matches)
    else:
        print(f"No student found with the name '{search_name}'.")


def get_menu_choice() -> str | None:
    prompt = (
        f"\n{'=' * SECTION_WIDTH}\n"
        f"{'MAIN MENU'.center(SECTION_WIDTH)}\n"
        f"{'=' * SECTION_WIDTH}\n"
        "  1. Add student\n"
        "  2. Display all students\n"
        "  3. Search by name\n"
        "  4. Class statistics\n"
        "  5. Save and exit\n"
        "Select 1-5 or press ESC to save and exit: "
    )
    if not sys.stdin.isatty():
        choice = input(prompt).strip()
        return None if choice.casefold() in {"esc", "escape"} else choice

    if os.name == "nt":
        import msvcrt

        print(prompt, end="", flush=True)
        characters: list[str] = []
        while True:
            character = msvcrt.getwch()
            if character == "\x1b":
                print()
                return None
            if character in ("\r", "\n"):
                print()
                return "".join(characters).strip()
            if character == "\b":
                if characters:
                    characters.pop()
                    print("\b \b", end="", flush=True)
            elif character == "\x03":
                raise KeyboardInterrupt
            elif character.isprintable():
                characters.append(character)
                print(character, end="", flush=True)
    else:
        import termios
        import tty

        print(prompt, end="", flush=True)
        characters = []
        file_descriptor = sys.stdin.fileno()
        previous_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setraw(file_descriptor)
            while True:
                character = sys.stdin.read(1)
                if character == "\x1b":
                    print("\r")
                    return None
                if character in ("\r", "\n"):
                    print("\r")
                    return "".join(characters).strip()
                if character in ("\x7f", "\b"):
                    if characters:
                        characters.pop()
                        print("\b \b", end="", flush=True)
                elif character == "\x03":
                    raise KeyboardInterrupt
                elif character.isprintable():
                    characters.append(character)
                    print(character, end="", flush=True)
        finally:
            termios.tcsetattr(file_descriptor, termios.TCSADRAIN, previous_settings)


def main() -> None:
    students = load_students()
    print_section("STUDENT GRADE CALCULATOR")
    print(f"Loaded {len(students)} student record(s).")

    while True:
        choice = get_menu_choice()
        if choice is None or choice == "5":
            print("Saving records...")
            saved_count = save_students(students)
            if saved_count is not None:
                print(f"Saved {saved_count} student record(s).")
            else:
                print("Student records could not be saved.")
            print("Goodbye!")
            return
        if choice == "1":
            add_student(students)
            save_students(students)
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            search_student(students)
        elif choice == "4":
            display_statistics(students)
        else:
            print("Please select 1, 2, 3, 4, or 5.")


if __name__ == "__main__":
    main()
