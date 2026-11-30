# 6. Exception Handling Report

All custom exceptions derive from `AcademicError`, so callers can catch one base class or a specific error.

| Exception | Raised when | Handling in `main.py` |
|-----------|-------------|-----------------------|
| `InvalidMarksError` (also a `ValueError`) | Marks not numeric or outside 0…max | Message shown, nothing stored |
| `InvalidAttendanceError` | Attended > held, negative, held = 0, no data for a subject | Message shown |
| `RecordNotFoundError` | Roll number not in system | "No student with roll number '999'." |
| `DuplicateRecordError` | Roll number already used | Message shown, existing record untouched |
| `ValueError` | Empty name, bad roll, semester outside 1–8 | Message shown |
| `KeyError` | Student not enrolled in the subject code | Message shown |
| `AcademicError` from `load_json` | File missing, corrupted or structurally invalid | "Starting empty: …"; program continues |
| `OSError` | Disk/permission problem while saving/exporting | "File error: …" |

Saving writes to a temporary file and then replaces the real file, so a failure cannot leave a partly written database.
