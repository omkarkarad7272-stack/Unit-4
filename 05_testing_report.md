# 5. Testing Report

`python -m unittest discover -s tests -v` → **18 tests, all passing.**

## Functional testing
| ID | Test | Expected | Result |
|----|------|----------|--------|
| F1 | Add, search, update, delete a student | Operations succeed; counts change | Pass |
| F2 | Enter marks 90 and 80 | Average 85.0, grade A | Pass |
| F3 | Student with no marks | Average 0.0 | Pass |
| F4 | Attendance 3 of 4 present | 75.0 % | Pass |
| F5 | Overall attendance 8 of 14 | 57.14 % | Pass |
| F6 | Undergraduate vs graduate with 78 % attendance | Eligible vs not eligible | Pass |
| F7 | Marks 55, 55 for both types | UG grade D, graduate grade F (polymorphic pass mark) | Pass |
| F8 | Class statistics | Topper and not-eligible list correct | Pass |
| F9 | Save and reload JSON | Subclass types, marks, attendance preserved | Pass |
| F10 | CSV export | Header + one row per student-subject; correct values | Pass |
| F11 | Abstract class `Person("x")` | `TypeError` | Pass |
| F12 | Encapsulation: `Attendance().__records`; `exam.marks[...] = 999` | AttributeError; value unchanged | Pass |

## Exception testing
| ID | Input | Expected |
|----|-------|----------|
| E1 | Marks −1, 100.5, `abc`, `None` | `InvalidMarksError` |
| E2 | Boundary marks 0, 100, "55.5" | Accepted |
| E3 | Attendance (11, 10), (−1, 10), (0, 0) | `InvalidAttendanceError` |
| E4 | Duplicate roll | `DuplicateRecordError` |
| E5 | Missing roll on search/delete | `RecordNotFoundError` |
| E6 | Invalid roll `10 1`, empty name, semester 0 or 9 | `ValueError` |
| E7 | Missing file / corrupt JSON / wrong structure | `AcademicError`, program continues |
All pass.

## User (menu) testing
`TestMenuIntegration` and the screenshots run the whole menu: invalid choices, bad marks, unknown student, saving on exit and reloading. The program never crashed.

## Defect found by testing
`Attendance.percentage("CODE")` raised a raw `KeyError` for a subject with no attendance because the lookup ran before the existence check. Fixed by checking first and raising `InvalidAttendanceError`; covered by `test_attendance` and the CSV export test.
