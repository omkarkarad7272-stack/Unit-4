# 4. Pseudocode

```
ABSTRACT CLASS Person
    PROPERTY name (setter: reject empty, store title-cased)
    ABSTRACT METHOD role()

CLASS Student EXTENDS Person
    CONSTRUCTOR(roll, name, department, semester)
        validate roll is alphanumeric and semester in 1..8
        subjects <- []; exam <- NEW Examination; attendance <- NEW Attendance
    METHOD average()
        IF no marks THEN RETURN 0
        RETURN SUM(marks) * 100 / SUM(max marks of marked subjects)
    METHOD grade()
        FOR (limit, g) IN [(90,A+),(80,A),(70,B),(60,C),(PASS_AVERAGE,D)]
            IF average() >= limit THEN RETURN g
        RETURN F
    METHOD eligible_for_exam()
        RETURN attendance.percentage() >= attendance_requirement()   // polymorphic call

CLASS UndergraduateStudent EXTENDS Student: attendance_requirement() RETURNS 75
CLASS GraduateStudent EXTENDS Student:      attendance_requirement() RETURNS 80; PASS_AVERAGE <- 60

CLASS Examination
    PRIVATE marks
    METHOD enter_marks(subject, value)
        convert to number or RAISE InvalidMarksError
        IF value < 0 OR value > subject.max_marks THEN RAISE InvalidMarksError
        marks[subject.code] <- value

CLASS Attendance
    PRIVATE records: code -> [attended, held]
    METHOD record(code, present): held += 1; IF present THEN attended += 1
    METHOD percentage(code?)
        IF code given AND not recorded THEN RAISE InvalidAttendanceError
        RETURN ROUND(attended * 100 / held, 2)   // 0 when nothing recorded

CLASS AcademicSystem
    METHOD add_student(s): IF s.roll EXISTS THEN RAISE DuplicateRecordError; store
    METHOD search_student(roll): IF missing THEN RAISE RecordNotFoundError; RETURN student
    METHOD display_report(): JOIN student.report() FOR EACH student sorted by roll
    METHOD save_json(path): write list of student.to_dict() to temp file; replace
    METHOD load_json(path): rebuild students with Student.from_dict (type field picks the subclass)
```
