# 1. Problem Analysis Report

## Why object-oriented?
The procedural version used separate functions and dictionaries; rules such as "graduates need 80 % attendance" would be scattered across many `if` statements. In OOP each concept becomes a class that owns its data and behaviour, so a new student type means a new subclass instead of editing many functions.

## What must be understood
- **Student records:** roll, name, department, semester, enrolled subjects.
- **Marks management:** marks per subject, validated against the subject maximum; average and grade.
- **Attendance:** classes attended/held per subject; overall percentage; exam eligibility.
- **Academic reports:** per-student report, class statistics, attendance report.

## Class identification (nouns → classes)
`Student` · `Subject` · `Attendance` · `Examination` · `AcademicSystem` — plus `Person` (abstraction) and the two student subclasses.

## Class design
**Student** — attributes: roll, name, department, semester, subjects, exam, attendance.
Methods: `enroll`, `add_student` (via system), `search_student` (via system), `enter_marks`, `average`, `grade`, `eligible_for_exam`, `display_report` (`report`).
**AcademicSystem** — `add_student`, `search_student`, `update_student`, `delete_student`, `display_report`, `class_statistics`, `attendance_report`, `save_json`, `load_json`, `export_csv`.
