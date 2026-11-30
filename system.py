"""AcademicSystem: manages many students, persistence and reports."""
import csv
import json
import os

from .exceptions import AcademicError, DuplicateRecordError, RecordNotFoundError
from .models import Student


class AcademicSystem:
    def __init__(self):
        self._students = {}

    def __len__(self):
        return len(self._students)

    def __iter__(self):
        return iter(sorted(self._students.values(), key=lambda s: s.roll))

    # --- student management
    def add_student(self, student):
        if student.roll in self._students:
            raise DuplicateRecordError(f"Roll number {student.roll} already exists.")
        self._students[student.roll] = student
        return student

    def search_student(self, roll):
        roll = str(roll).strip()
        if roll not in self._students:
            raise RecordNotFoundError(f"No student with roll number {roll!r}.")
        return self._students[roll]

    def update_student(self, roll, name=None, department=None, semester=None):
        s = self.search_student(roll)
        if name is not None:
            s.name = name
        if department is not None:
            s.department = department.strip().upper()
        if semester is not None:
            if not 1 <= int(semester) <= 8:
                raise ValueError("Semester must be between 1 and 8.")
            s.semester = int(semester)
        return s

    def delete_student(self, roll):
        s = self.search_student(roll)
        del self._students[s.roll]
        return s

    # --- reports (polymorphic: each student formats itself)
    def display_report(self, roll=None):
        if roll is not None:
            return self.search_student(roll).report()
        if not len(self):
            return "No records available."
        return "\n\n".join(s.report() for s in self)

    def class_statistics(self):
        if not len(self):
            return None
        avgs = [s.average() for s in self]
        top = max(self, key=lambda s: s.average())
        return {"students": len(self), "class_average": round(sum(avgs) / len(avgs), 2),
                "topper": (top.name, top.average()),
                "not_eligible": [s.name for s in self if not s.eligible_for_exam()]}

    def attendance_report(self):
        rows = [f"{'Roll':<7}{'Name':<18}{'Type':<15}{'Att %':>7}  Eligible"]
        for s in self:
            rows.append(f"{s.roll:<7}{s.name:<18}{s.kind:<15}{s.attendance.percentage():>7.2f}  "
                        f"{'Yes' if s.eligible_for_exam() else 'No'}")
        return "\n".join(rows) if len(self) else "No records available."

    # --- persistence
    def save_json(self, path):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump([s.to_dict() for s in self], f, indent=2)
        os.replace(tmp, path)

    def load_json(self, path):
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            students = [Student.from_dict(d) for d in data]
        except FileNotFoundError:
            raise AcademicError(f"File {path!r} not found.")
        except (json.JSONDecodeError, KeyError, TypeError, ValueError) as err:
            raise AcademicError(f"File {path!r} is corrupted or invalid ({type(err).__name__}).")
        self._students = {s.roll: s for s in students}
        return len(students)

    def export_csv(self, path):
        """Flat CSV: one row per student-subject (marks) - readable in Excel and in Unit 5."""
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["roll", "name", "department", "semester", "type", "subject_code",
                        "subject", "marks", "max_marks", "attendance_%"])
            for s in self:
                for sub in s.subjects:
                    try:
                        att = s.attendance.percentage(sub.code)
                    except AcademicError:
                        att = ""                      # no attendance recorded yet
                    w.writerow([s.roll, s.name, s.department, s.semester, s.kind, sub.code, sub.name,
                                s.exam.marks.get(sub.code, ""), sub.max_marks, att])
