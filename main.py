"""Menu-driven front end for the OOP Student Academic Management System (Unit 4)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from academic import (AcademicError, AcademicSystem, GraduateStudent, Student, Subject,
                      UndergraduateStudent)

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_FILE = os.path.join(BASE, "data", "academic.json")
CSV_FILE = os.path.join(BASE, "data", "marks_export.csv")

DEFAULT_SUBJECTS = [Subject("MA101", "Mathematics"), Subject("PH101", "Physics"),
                    Subject("CS101", "Programming")]

MENU = """
===== Student Academic Management System (OOP) =====
 STUDENTS    1 Add   2 Update   3 Delete   4 Search
 MARKS       5 Enter marks
 ATTENDANCE  6 Record class   7 Set attendance totals
 REPORTS     8 Student report   9 All students   10 Class statistics   11 Attendance report
 FILES       12 Export CSV   13 Save and exit"""


def build_student(kind, roll, name, dept, sem):
    klass = GraduateStudent if kind == "g" else UndergraduateStudent
    student = klass(roll, name, dept, sem)
    for subject in DEFAULT_SUBJECTS:
        student.enroll(subject)
    return student


def main(path=DATA_FILE):
    system = AcademicSystem()
    try:
        print(f"Loaded {system.load_json(path)} student(s).")
    except AcademicError as err:
        print(f"Starting empty: {err}")

    while True:
        print(MENU)
        choice = input("Choice (1-13): ").strip()
        try:
            if choice == "1":
                kind = input("Type - (u)ndergraduate or (g)raduate: ").strip().lower()
                s = build_student(kind, input("Roll: "), input("Name: "), input("Department: "), input("Semester: "))
                system.add_student(s)
                print(f"  Added {s}.")
            elif choice == "2":
                roll = input("Roll: ")
                name, dept = input("New name (blank=keep): "), input("New department (blank=keep): ")
                system.update_student(roll, name or None, dept or None)
                print("  Updated.")
            elif choice == "3":
                print(f"  Deleted {system.delete_student(input('Roll: '))}.")
            elif choice == "4":
                print(system.search_student(input("Roll: ")).report())
            elif choice == "5":
                s = system.search_student(input("Roll: "))
                code = input(f"Subject code {[x.code for x in s.subjects]}: ").strip().upper()
                s.enter_marks(code, input("Marks: "))
                print("  Marks saved.")
            elif choice == "6":
                s = system.search_student(input("Roll: "))
                code = input("Subject code: ").strip().upper()
                s.attendance.record(code, input("Present? (y/n): ").strip().lower() == "y")
                print("  Attendance recorded.")
            elif choice == "7":
                s = system.search_student(input("Roll: "))
                code = input("Subject code: ").strip().upper()
                s.attendance.set_totals(code, int(input("Attended: ")), int(input("Held: ")))
                print("  Attendance totals set.")
            elif choice == "8":
                print(system.display_report(input("Roll: ")))
            elif choice == "9":
                print(system.display_report())
            elif choice == "10":
                st = system.class_statistics()
                if st is None:
                    print("  No records available.")
                else:
                    print(f"  Students {st['students']} | Class average {st['class_average']}% | "
                          f"Topper {st['topper'][0]} ({st['topper'][1]}%)")
                    print(f"  Not eligible for exams: {', '.join(st['not_eligible']) or 'none'}")
            elif choice == "11":
                print(system.attendance_report())
            elif choice == "12":
                system.export_csv(CSV_FILE)
                print(f"  Exported to data/{os.path.basename(CSV_FILE)}")
            elif choice == "13":
                system.save_json(path)
                print("Saved. Goodbye!")
                return system
            else:
                print("  ! Invalid choice. Enter 1-13.")
        except (AcademicError, ValueError, KeyError) as err:
            print(f"  ! {err.args[0] if err.args else err}")
        except OSError as err:
            print(f"  ! File error: {err}")


if __name__ == "__main__":
    main()
