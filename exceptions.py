"""Custom exception hierarchy."""


class AcademicError(Exception):
    """Base class for all application errors."""


class InvalidMarksError(AcademicError, ValueError):
    pass


class InvalidAttendanceError(AcademicError, ValueError):
    pass


class RecordNotFoundError(AcademicError, KeyError):
    def __str__(self):
        return str(self.args[0]) if self.args else "Record not found"


class DuplicateRecordError(AcademicError):
    pass
