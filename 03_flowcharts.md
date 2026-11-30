# 3. Flowcharts

## Add Student
```mermaid
flowchart TD
    A([Start]) --> B[/Read type, roll, name, department, semester/]
    B --> C[Create UndergraduateStudent or GraduateStudent object]
    C --> D{Constructor validation OK?}
    D -- No --> X[/Show error/] --> Z([End])
    D -- Yes --> E[Enroll default subjects]
    E --> F{Roll already in system?}
    F -- Yes --> X
    F -- No --> G[system.add_student] --> H[/Added/] --> Z
```

## Search Student
```mermaid
flowchart TD
    A([Start]) --> B[/Read roll/] --> C{In system?}
    C -- No --> D[/RecordNotFoundError message/] --> Z([End])
    C -- Yes --> E[student.report polymorphic] --> F[/Display/] --> Z
```

## Calculate Grades
```mermaid
flowchart TD
    A([Start]) --> B{Any marks entered?}
    B -- No --> C[average = 0]
    B -- Yes --> D[average = total marks x 100 / total maximum]
    C --> E
    D --> E{average >= 90, 80, 70, 60?}
    E -- Yes --> F[A+, A, B, C]
    E -- No --> G{average >= PASS_AVERAGE of this class?}
    G -- Yes --> H[D]
    G -- No --> I[F]
    F --> Z([Return grade])
    H --> Z
    I --> Z
```

## Attendance Tracking
```mermaid
flowchart TD
    A([Start]) --> B[/Read roll, subject code, present?/]
    B --> C{Student exists?}
    C -- No --> X[/Error/] --> Z([End])
    C -- Yes --> D[held += 1]
    D --> E{Present?}
    E -- Yes --> F[attended += 1] --> G
    E -- No --> G[percentage = attended x 100 / held]
    G --> H{percentage >= requirement of student type?}
    H -- Yes --> I[/Eligible/] --> Z
    H -- No --> J[/Not eligible/] --> Z
```
