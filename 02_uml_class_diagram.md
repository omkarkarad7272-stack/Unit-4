# 2. UML Design

## Class diagram
```mermaid
classDiagram
    class Person {
        <<abstract>>
        -_name
        +name
        +role()* str
    }
    class Student {
        +roll
        +department
        +semester
        +subjects : list~Subject~
        +exam : Examination
        +attendance : Attendance
        +PASS_AVERAGE
        +enroll(subject)
        +enter_marks(code, marks)
        +average() float
        +grade() str
        +attendance_requirement() int
        +eligible_for_exam() bool
        +report() str
        +to_dict()
        +from_dict(d)
    }
    class UndergraduateStudent {
        +role()
        +attendance_requirement() 75
    }
    class GraduateStudent {
        +PASS_AVERAGE = 60
        +role()
        +attendance_requirement() 80
    }
    class Subject {
        +code
        +name
        +max_marks
    }
    class Examination {
        -__marks
        +enter_marks(subject, marks)
        +marks
    }
    class Attendance {
        -__records
        +record(code, present)
        +set_totals(code, attended, held)
        +percentage(code)
    }
    class AcademicSystem {
        -_students : dict
        +add_student(s)
        +search_student(roll)
        +update_student(roll, ...)
        +delete_student(roll)
        +display_report(roll)
        +class_statistics()
        +attendance_report()
        +save_json(path)
        +load_json(path)
        +export_csv(path)
    }
    class AcademicError
    Person <|-- Student
    Student <|-- UndergraduateStudent
    Student <|-- GraduateStudent
    Student "1" *-- "1" Examination
    Student "1" *-- "1" Attendance
    Student "1" o-- "*" Subject : enrolled in
    AcademicSystem "1" o-- "*" Student
    AcademicError <|-- InvalidMarksError
    AcademicError <|-- InvalidAttendanceError
    AcademicError <|-- RecordNotFoundError
    AcademicError <|-- DuplicateRecordError
```

## Object relationships
- **Inheritance (is-a):** `UndergraduateStudent` / `GraduateStudent` *is a* `Student`, which *is a* `Person`.
- **Composition (owns):** a `Student` owns exactly one `Examination` and one `Attendance`; they do not exist without the student.
- **Aggregation (has):** a `Student` has many `Subject`s (subjects are shared); `AcademicSystem` has many `Student`s.
- **Dependency:** `Examination.enter_marks` uses a `Subject` to know the maximum marks.

## Object diagram (sample)
```mermaid
flowchart LR
    sys[":AcademicSystem"] --> s1[":UndergraduateStudent roll=101"]
    sys --> s2[":UndergraduateStudent roll=102"]
    sys --> s3[":GraduateStudent roll=103"]
    s1 --> e1[":Examination"]
    s1 --> a1[":Attendance"]
    s1 -.-> sub1[":Subject MA101"]
    s2 -.-> sub1
    s3 -.-> sub1
```
