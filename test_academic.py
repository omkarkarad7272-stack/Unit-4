import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from academic import (AcademicError, AcademicSystem, Attendance, DuplicateRecordError, Examination,
                      GraduateStudent, InvalidAttendanceError, InvalidMarksError, Person,
                      RecordNotFoundError, Student, Subject, UndergraduateStudent)

MA, PH = Subject("MA101", "Mathematics"), Subject("PH101", "Physics")


def ug(roll="1", name="aarav patil"):
    s = UndergraduateStudent(roll, name, "cse", 3)
    s.enroll(MA); s.enroll(PH)
    return s


class TestSubjectAttendanceExam(unittest.TestCase):
    def test_subject_equality(self):
        self.assertEqual(Subject("A", "x"), Subject("A", "y"))
        self.assertEqual(len({Subject("A", "x"), Subject("A", "y")}), 1)
        with self.assertRaises(ValueError):
            Subject("", "x")

    def test_attendance(self):
        a = Attendance()
        for p in (True, True, False, True):
            a.record("MA", p)
        self.assertEqual(a.percentage("MA"), 75.0)
        a.set_totals("PH", 5, 10)
        self.assertEqual(a.percentage(), round(8 * 100 / 14, 2))
        self.assertEqual(Attendance().percentage(), 0.0)
        for args in ((11, 10), (-1, 10), (0, 0)):
            with self.assertRaises(InvalidAttendanceError):
                a.set_totals("X", *args)
        with self.assertRaises(InvalidAttendanceError):
            a.percentage("NOPE")

    def test_attendance_encapsulated(self):
        a = Attendance()
        self.assertFalse(hasattr(a, "records"))
        with self.assertRaises(AttributeError):
            a.__records                      # name-mangled, not directly reachable

    def test_exam_boundaries_and_copy(self):
        e = Examination()
        for ok in (0, 100, "55.5"):
            e.enter_marks(MA, ok)
        for bad in (-1, 100.5, "abc", None):
            with self.assertRaises(InvalidMarksError):
                e.enter_marks(MA, bad)
        e.marks["MA101"] = 999                # modifying the copy must not change the exam
        self.assertEqual(e.marks["MA101"], 55.5)


class TestStudentAndInheritance(unittest.TestCase):
    def test_abstract_person(self):
        with self.assertRaises(TypeError):
            Person("x")

    def test_constructor_validation(self):
        for args in (("1", "", "cse", 1), ("a b", "x", "cse", 1), ("1", "x", "cse", 0), ("1", "x", "cse", 9)):
            with self.assertRaises(ValueError):
                Student(*args)

    def test_name_property(self):
        s = ug(); s.name = "  riya  "
        self.assertEqual(s.name, "Riya")
        with self.assertRaises(ValueError):
            s.name = " "

    def test_average_and_grade(self):
        s = ug()
        self.assertEqual(s.average(), 0.0)
        s.enter_marks("MA101", 90); s.enter_marks("PH101", 80)
        self.assertEqual(s.average(), 85.0)
        self.assertEqual(s.grade(), "A")
        with self.assertRaises(KeyError):
            s.enter_marks("XX", 50)

    def test_polymorphism(self):
        u, g = ug("1"), GraduateStudent("2", "x", "cse", 1)
        self.assertEqual((u.role(), g.role()), ("Undergraduate Student", "Graduate Student"))
        self.assertEqual((u.attendance_requirement(), g.attendance_requirement()), (75, 80))
        for s in (u, g):
            s.attendance.set_totals("MA101", 78, 100)
        self.assertTrue(u.eligible_for_exam())
        self.assertFalse(g.eligible_for_exam())

    def test_graduate_pass_mark_override(self):
        u = ug("1"); g = GraduateStudent("2", "x", "cse", 1); g.enroll(MA); g.enroll(PH)
        for s in (u, g):
            s.enter_marks("MA101", 55); s.enter_marks("PH101", 55)
        self.assertEqual((u.grade(), g.grade()), ("D", "F"))

    def test_report_text(self):
        s = ug(); s.enter_marks("MA101", 70); s.attendance.set_totals("MA101", 9, 10)
        text = s.report()
        self.assertIn("Undergraduate: Aarav Patil", text)
        self.assertIn("eligible", text)
        self.assertIn("-", text)                           # PH101 has no marks yet

    def test_str(self):
        self.assertEqual(str(ug()), "Aarav Patil (Undergraduate Student)")


class TestSystem(unittest.TestCase):
    def setUp(self):
        self.sys = AcademicSystem()
        self.sys.add_student(ug("1", "aarav"))
        self.sys.add_student(ug("2", "diya"))

    def test_crud(self):
        self.assertEqual(len(self.sys), 2)
        with self.assertRaises(DuplicateRecordError):
            self.sys.add_student(ug("1"))
        self.assertEqual(self.sys.search_student(" 2 ").name, "Diya")
        self.sys.update_student("2", name="diya joshi", department="it", semester=4)
        s = self.sys.search_student("2")
        self.assertEqual((s.name, s.department, s.semester), ("Diya Joshi", "IT", 4))
        with self.assertRaises(ValueError):
            self.sys.update_student("2", semester=9)
        self.sys.delete_student("2")
        with self.assertRaises(RecordNotFoundError):
            self.sys.search_student("2")
        with self.assertRaises(RecordNotFoundError):
            self.sys.delete_student("2")

    def test_statistics(self):
        self.assertIsNone(AcademicSystem().class_statistics())
        self.assertEqual(AcademicSystem().display_report(), "No records available.")
        self.sys.search_student("1").enter_marks("MA101", 100)
        self.sys.search_student("1").attendance.set_totals("MA101", 9, 10)
        st = self.sys.class_statistics()
        self.assertEqual(st["topper"][0], "Aarav")
        self.assertEqual(st["not_eligible"], ["Diya"])
        self.assertIn("Diya", self.sys.attendance_report())

    def test_persistence_round_trip_keeps_subclasses(self):
        g = GraduateStudent("9", "meera", "it", 1); g.enroll(MA)
        g.enter_marks("MA101", 77); g.attendance.set_totals("MA101", 40, 50)
        self.sys.add_student(g)
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "x", "a.json")
            self.sys.save_json(path)
            new = AcademicSystem()
            self.assertEqual(new.load_json(path), 3)
            self.assertIsInstance(new.search_student("9"), GraduateStudent)
            self.assertEqual(new.search_student("9").exam.marks, {"MA101": 77.0})
            self.assertEqual(new.search_student("9").attendance.percentage(), 80.0)
            self.assertEqual(sorted(os.listdir(os.path.dirname(path))), ["a.json"])

    def test_file_errors(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(AcademicError):
                AcademicSystem().load_json(os.path.join(d, "missing.json"))
            bad = os.path.join(d, "bad.json")
            with open(bad, "w") as f:
                f.write("{oops")
            with self.assertRaises(AcademicError):
                AcademicSystem().load_json(bad)
            odd = os.path.join(d, "odd.json")
            with open(odd, "w") as f:
                json.dump([{"type": "Student"}], f)
            with self.assertRaises(AcademicError):
                AcademicSystem().load_json(odd)

    def test_csv_export(self):
        self.sys.search_student("1").enter_marks("MA101", 88)
        self.sys.search_student("1").attendance.set_totals("MA101", 8, 10)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "o.csv")
            self.sys.export_csv(p)
            with open(p) as f:
                lines = f.read().strip().split("\n")
        self.assertEqual(len(lines), 5)                    # header + 2 students x 2 subjects
        self.assertIn("1,Aarav,CSE,3,Undergraduate,MA101,Mathematics,88.0,100,80.0", lines)


class TestMenuIntegration(unittest.TestCase):
    def test_flow(self):
        import builtins, contextlib, io
        import main as app
        answers = iter(["99", "1", "u", "7", "Meera Naik", "IT", "2", "5", "7", "CS101", "88",
                        "5", "7", "CS101", "150", "5", "8", "CS101", "1", "3", "4", "4", "55",
                        "7", "7", "CS101", "9", "10", "11", "13"])
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "a.json")
            old = builtins.input
            builtins.input = lambda p="": next(answers)
            try:
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    system = app.main(path)
            finally:
                builtins.input = old
            text = out.getvalue()
            for expected in ("Invalid choice", "Added Meera Naik", "between 0 and 100",
                             "No student with roll number", "Saved"):
                self.assertIn(expected, text)
            self.assertEqual(system.search_student("7").exam.marks, {"CS101": 88.0})
            self.assertTrue(os.path.exists(path))


if __name__ == "__main__":
    unittest.main()
