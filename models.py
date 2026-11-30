"""Domain classes: Person (abstract), Student and subclasses, Subject, Attendance, Examination."""
from abc import ABC, abstractmethod

from .exceptions import InvalidAttendanceError, InvalidMarksError


class Subject:
    """A subject with a code, name and maximum marks."""

    def __init__(self, code, name, max_marks=100):
        if not code or not name:
            raise ValueError("Subject code and name are required.")
        self.code, self.name, self.max_marks = code, name, max_marks

    def to_dict(self):
        return {"code": self.code, "name": self.name, "max_marks": self.max_marks}

    @classmethod
    def from_dict(cls, d):
        return cls(d["code"], d["name"], d.get("max_marks", 100))

    def __repr__(self):
        return f"Subject({self.code!r}, {self.name!r})"

    def __eq__(self, other):
        return isinstance(other, Subject) and self.code == other.code

    def __hash__(self):
        return hash(self.code)


class Attendance:
    """Tracks classes held / attended per subject code. Counters are encapsulated."""

    def __init__(self):
        self.__records = {}          # code -> [attended, held]  (private)

    def record(self, code, present):
        entry = self.__records.setdefault(code, [0, 0])
        entry[1] += 1
        if present:
            entry[0] += 1

    def set_totals(self, code, attended, held):
        if held <= 0 or not 0 <= attended <= held:
            raise InvalidAttendanceError("Need 0 <= attended <= held and held > 0.")
        self.__records[code] = [attended, held]

    def percentage(self, code=None):
        """Percentage for one subject, or overall when `code` is None."""
        if code and code not in self.__records:
            raise InvalidAttendanceError(f"No attendance recorded for {code}.")
        items = [self.__records[code]] if code else list(self.__records.values())
        held = sum(h for _, h in items)
        return round(sum(a for a, _ in items) * 100 / held, 2) if held else 0.0

    def to_dict(self):
        return {c: list(v) for c, v in self.__records.items()}

    @classmethod
    def from_dict(cls, d):
        obj = cls()
        for code, (a, h) in d.items():
            obj.set_totals(code, a, h)
        return obj


class Examination:
    """Holds marks per subject code; validates against the subject's maximum."""

    def __init__(self, name="Semester Exam"):
        self.name = name
        self.__marks = {}

    def enter_marks(self, subject, marks):
        try:
            marks = float(marks)
        except (TypeError, ValueError):
            raise InvalidMarksError(f"Marks must be a number, got {marks!r}.")
        if not 0 <= marks <= subject.max_marks:
            raise InvalidMarksError(f"Marks for {subject.name} must be between 0 and {subject.max_marks}, got {marks:g}.")
        self.__marks[subject.code] = marks

    @property
    def marks(self):
        return dict(self.__marks)          # copy: callers cannot bypass validation

    def to_dict(self):
        return {"name": self.name, "marks": self.marks}

    @classmethod
    def from_dict(cls, d, subjects):
        exam = cls(d.get("name", "Semester Exam"))
        by_code = {s.code: s for s in subjects}
        for code, m in d["marks"].items():
            exam.enter_marks(by_code[code], m)
        return exam


class Person(ABC):
    """Abstract base class: anything with a name that can describe itself."""

    def __init__(self, name):
        self._name = None
        self.name = name

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        if not str(value).strip():
            raise ValueError("Name cannot be empty.")
        self._name = str(value).strip().title()

    @abstractmethod
    def role(self):
        """Return the role description (polymorphism)."""

    def __str__(self):
        return f"{self.name} ({self.role()})"


class Student(Person):
    """A student with subjects, examination marks and attendance."""

    PASS_AVERAGE = 50
    kind = "Student"

    def __init__(self, roll, name, department, semester=1):
        super().__init__(name)
        if not str(roll).strip().isalnum():
            raise ValueError("Roll number must be letters/digits only.")
        if not 1 <= int(semester) <= 8:
            raise ValueError("Semester must be between 1 and 8.")
        self.roll = str(roll).strip()
        self.department = department.strip().upper()
        self.semester = int(semester)
        self.subjects = []
        self.exam = Examination()
        self.attendance = Attendance()

    def role(self):
        return "Student"

    def enroll(self, subject):
        if subject not in self.subjects:
            self.subjects.append(subject)

    def enter_marks(self, code, marks):
        subject = next((s for s in self.subjects if s.code == code), None)
        if subject is None:
            raise KeyError(f"{self.name} is not enrolled in {code}.")
        self.exam.enter_marks(subject, marks)

    def average(self):
        marks = self.exam.marks
        if not marks:
            return 0.0
        max_total = sum(s.max_marks for s in self.subjects if s.code in marks)
        return round(sum(marks.values()) * 100 / max_total, 2)

    def grade(self):
        avg = self.average()
        for limit, g in ((90, "A+"), (80, "A"), (70, "B"), (60, "C"), (self.PASS_AVERAGE, "D")):
            if avg >= limit:
                return g
        return "F"

    def attendance_requirement(self):
        return 75                            # overridden by subclasses

    def eligible_for_exam(self):
        return self.attendance.percentage() >= self.attendance_requirement()

    def report(self):
        lines = [f"{self.kind}: {self.name} | Roll {self.roll} | {self.department} | Sem {self.semester}"]
        for s in self.subjects:
            m = self.exam.marks.get(s.code)
            lines.append(f"  {s.code:<7}{s.name:<18}" + (f"{m:>6.1f}/{s.max_marks}" if m is not None else "  -"))
        lines.append(f"  Average {self.average():.2f}% | Grade {self.grade()} | "
                     f"Attendance {self.attendance.percentage():.2f}% "
                     f"({'eligible' if self.eligible_for_exam() else 'NOT eligible'}, needs {self.attendance_requirement()}%)")
        return "\n".join(lines)

    def to_dict(self):
        return {"type": type(self).__name__, "roll": self.roll, "name": self.name,
                "department": self.department, "semester": self.semester,
                "subjects": [s.to_dict() for s in self.subjects],
                "exam": self.exam.to_dict(), "attendance": self.attendance.to_dict()}

    def _restore(self, d):
        self.subjects = [Subject.from_dict(s) for s in d["subjects"]]
        self.exam = Examination.from_dict(d["exam"], self.subjects)
        self.attendance = Attendance.from_dict(d["attendance"])
        return self

    @classmethod
    def from_dict(cls, d):
        klass = {"Student": Student, "UndergraduateStudent": UndergraduateStudent,
                 "GraduateStudent": GraduateStudent}[d["type"]]
        return klass(d["roll"], d["name"], d["department"], d["semester"])._restore(d)

    def __repr__(self):
        return f"{type(self).__name__}(roll={self.roll!r}, name={self.name!r})"


class UndergraduateStudent(Student):
    kind = "Undergraduate"

    def role(self):
        return "Undergraduate Student"

    def attendance_requirement(self):
        return 75


class GraduateStudent(Student):
    """Stricter rules: higher pass mark and attendance requirement."""
    kind = "Graduate"
    PASS_AVERAGE = 60

    def role(self):
        return "Graduate Student"

    def attendance_requirement(self):
        return 80
