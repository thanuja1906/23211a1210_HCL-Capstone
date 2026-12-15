"""Domain model and input validation for the Student Performance Analytics System."""
import math
import re

SUBJECTS = ["Maths", "Physics", "Chemistry", "English", "Computer Science"]
PASS_MARK = 40.0
GRADE_BANDS = [(90, "A+"), (80, "A"), (70, "B"), (60, "C"), (50, "D"), (40, "E"), (0, "F")]
GRADE_ORDER = [g for _, g in GRADE_BANDS]

_NAME_RE = re.compile(r"^[A-Za-z][A-Za-z .'\-]*$")
_ROLL_RE = re.compile(r"^[A-Za-z0-9\-]+$")


class ValidationError(ValueError):
    """Raised when student data is invalid."""


def validate_roll_no(value):
    text = "" if value is None else str(value).strip().upper()
    if not text:
        raise ValidationError("Roll number cannot be blank.")
    if len(text) > 20 or not _ROLL_RE.match(text):
        raise ValidationError("Roll number may contain only letters, digits and hyphens (max 20 characters).")
    return text


def validate_name(value):
    text = "" if value is None else " ".join(str(value).split())
    if not text:
        raise ValidationError("Name cannot be blank.")
    if len(text) > 60 or not _NAME_RE.match(text):
        raise ValidationError("Name must start with a letter and contain only letters, spaces, . ' - (max 60 characters).")
    return text


def validate_department(value):
    text = "" if value is None else " ".join(str(value).split()).upper()
    if not text:
        raise ValidationError("Department cannot be blank.")
    if len(text) > 30:
        raise ValidationError("Department name is too long (max 30 characters).")
    return text


def validate_marks(value, subject="Marks"):
    """Return marks as a float rounded to 2 decimals, or raise ValidationError."""
    if value is None or isinstance(value, bool):
        raise ValidationError(f"{subject}: marks are missing or invalid.")
    if isinstance(value, str):
        value = value.strip()
        if value == "":
            raise ValidationError(f"{subject}: marks are missing.")
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{subject}: '{value}' is not a number.") from None
    if math.isnan(number) or math.isinf(number):
        raise ValidationError(f"{subject}: marks are missing or invalid.")
    if not 0 <= number <= 100:
        raise ValidationError(f"{subject}: marks must be between 0 and 100 (got {value}).")
    return round(number, 2)


def grade_for(average):
    for floor, grade in GRADE_BANDS:
        if average >= floor:
            return grade
    return "F"


class Student:
    """A validated student record with subject marks and derived results."""

    def __init__(self, roll_no, name, department, marks):
        self.roll_no = validate_roll_no(roll_no)
        self.name = validate_name(name)
        self.department = validate_department(department)
        if not isinstance(marks, dict):
            raise ValidationError("Marks must be provided for every subject.")
        missing = [s for s in SUBJECTS if s not in marks]
        if missing:
            raise ValidationError("Missing marks for: " + ", ".join(missing))
        self.marks = {s: validate_marks(marks[s], s) for s in SUBJECTS}

    @property
    def total(self):
        return round(sum(self.marks.values()), 2)

    @property
    def average(self):
        return round(self.total / len(SUBJECTS), 2)

    @property
    def grade(self):
        return grade_for(self.average)

    @property
    def failed_subjects(self):
        return [s for s, m in self.marks.items() if m < PASS_MARK]

    @property
    def result(self):
        return "Fail" if self.failed_subjects else "Pass"

    def to_row(self):
        return {"roll_no": self.roll_no, "name": self.name, "department": self.department, **self.marks}

    def __repr__(self):
        return f"Student({self.roll_no!r}, {self.name!r}, {self.department!r}, avg={self.average})"
