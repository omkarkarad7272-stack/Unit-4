# 7. Technical Documentation

## Persistence format (`data/academic.json`)
List of student objects. The `type` field (`UndergraduateStudent` / `GraduateStudent` / `Student`) tells `Student.from_dict` which subclass to rebuild.
```json
{"type": "UndergraduateStudent", "roll": "101", "name": "Aarav Patil", "department": "CSE", "semester": 3,
 "subjects": [{"code": "MA101", "name": "Mathematics", "max_marks": 100}],
 "exam": {"name": "Semester Exam", "marks": {"MA101": 88.0}},
 "attendance": {"MA101": [46, 50]}}
```

## CSV export (`data/marks_export.csv`)
`roll,name,department,semester,type,subject_code,subject,marks,max_marks,attendance_%` — one row per student per subject.

## Extending the system
- **New student type:** subclass `Student`, override `role()`, `attendance_requirement()` and optionally `PASS_AVERAGE`; register it in `Student.from_dict`.
- **New subject:** create a `Subject(code, name, max_marks)` and call `student.enroll(subject)`.

## Design decisions
- Composition for `Examination`/`Attendance` keeps `Student` small.
- Validation lives inside the classes, so no caller can store invalid data.
- `AcademicSystem` works only through the `Student` interface (`report()`, `average()`, …), so adding subclasses needs no changes there.
