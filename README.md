# Student Academic Management System — Unit 4

**Object-Oriented Software Development**

The procedural Student Management System is redesigned with **classes and objects** — encapsulation, inheritance, polymorphism and abstraction — so the code is reusable, maintainable and scalable. Data is stored in JSON and exported to CSV.

- **Author:** Omkar Maruti Karad (Roll No.15)
- **Language:** Python 3.8+ (standard library only)

## Class overview
| Class | Role |
|-------|------|
| `Person` *(abstract)* | Base class with a validated `name` property and abstract `role()` |
| `Student(Person)` | Roll, department, semester, subjects, exam, attendance; average, grade, report |
| `UndergraduateStudent`, `GraduateStudent` | Subclasses overriding `role()`, `attendance_requirement()` (75 % / 80 %) and the pass mark (50 / 60) |
| `Subject` | Code, name, maximum marks |
| `Examination` | Validated marks per subject (private storage) |
| `Attendance` | Classes attended/held per subject (private storage) |
| `AcademicSystem` | Collection of students: add/search/update/delete, reports, JSON/CSV |
| `AcademicError` family | `InvalidMarksError`, `InvalidAttendanceError`, `RecordNotFoundError`, `DuplicateRecordError` |

## OOP concepts demonstrated
| Concept | Where |
|---------|-------|
| Classes / objects / constructors | `Student.__init__`, `Subject.__init__`, … |
| Encapsulation | `Attendance.__records` and `Examination.__marks` are private; `Examination.marks` returns a copy; `Person.name` is a validated property |
| Inheritance | `Undergraduate/GraduateStudent → Student → Person`; exceptions inherit `AcademicError` |
| Polymorphism | `role()`, `attendance_requirement()`, `PASS_AVERAGE` behave differently per subclass; `AcademicSystem` calls `student.report()` without checking the type |
| Abstraction | `Person` is an `ABC` with an abstract method; users call `student.grade()` without knowing the maths |

## Run
```bash
python src/main.py
python -m unittest discover -s tests -v      # 18 tests
```
Sample data is in `data/academic.json`; `data/marks_export.csv` is the CSV export.

## Structure
```
.
├── src/
│   ├── main.py                    # menu application
│   └── academic/
│       ├── exceptions.py  models.py  system.py  __init__.py
├── data/                          # academic.json, marks_export.csv
├── tests/test_academic.py
├── docs/                          # analysis, UML, flowcharts, pseudocode, reports
└── screenshots/
```

## Screenshots
![Add students](screenshots/01_add_students_marks_attendance.png)
![Reports](screenshots/02_reports_polymorphism.png)
![Update, search, delete](screenshots/03_update_search_delete.png)
![Exceptions](screenshots/04_exception_handling.png)
![Corrupt file](screenshots/05_corrupt_file.png)
