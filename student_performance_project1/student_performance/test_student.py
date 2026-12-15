import unittest

from models import SUBJECTS, Student, ValidationError, grade_for, validate_marks

GOOD = {s: 70 for s in SUBJECTS}


def make(**kw):
    args = dict(roll_no="R001", name="Asha Rao", department="cse", marks=dict(GOOD))
    args.update(kw)
    return Student(**args)


class StudentValidationTests(unittest.TestCase):
    def test_valid_student_is_normalised(self):
        s = make(roll_no=" r001 ", name="  Asha   Rao ")
        self.assertEqual((s.roll_no, s.name, s.department), ("R001", "Asha Rao", "CSE"))

    def test_blank_name_rejected(self):
        for bad in ("", "   ", None):
            with self.assertRaises(ValidationError):
                make(name=bad)

    def test_invalid_name_characters_rejected(self):
        with self.assertRaises(ValidationError):
            make(name="12345")

    def test_blank_roll_number_rejected(self):
        with self.assertRaises(ValidationError):
            make(roll_no="  ")

    def test_marks_outside_range_rejected(self):
        for bad in (-1, 100.5, 101, 1000):
            with self.subTest(marks=bad), self.assertRaises(ValidationError):
                validate_marks(bad)

    def test_marks_boundaries_accepted(self):
        self.assertEqual(validate_marks(0), 0.0)
        self.assertEqual(validate_marks(100), 100.0)
        self.assertEqual(validate_marks("55.567"), 55.57)

    def test_non_numeric_and_missing_marks_rejected(self):
        for bad in ("abc", "", None, float("nan"), True):
            with self.subTest(marks=bad), self.assertRaises(ValidationError):
                validate_marks(bad)

    def test_missing_subject_rejected(self):
        marks = dict(GOOD)
        del marks["Physics"]
        with self.assertRaises(ValidationError):
            make(marks=marks)


class StudentResultTests(unittest.TestCase):
    def test_total_average_grade(self):
        s = make(marks={s: m for s, m in zip(SUBJECTS, [90, 80, 70, 60, 50])})
        self.assertEqual(s.total, 350.0)
        self.assertEqual(s.average, 70.0)
        self.assertEqual(s.grade, "B")
        self.assertEqual(s.result, "Pass")

    def test_student_with_failed_subject(self):
        marks = dict(GOOD, Physics=35)
        s = make(marks=marks)
        self.assertEqual(s.failed_subjects, ["Physics"])
        self.assertEqual(s.result, "Fail")

    def test_pass_mark_boundary(self):
        self.assertEqual(make(marks=dict(GOOD, Maths=40)).result, "Pass")
        self.assertEqual(make(marks=dict(GOOD, Maths=39.99)).result, "Fail")

    def test_grade_boundaries(self):
        cases = {100: "A+", 90: "A+", 89.99: "A", 80: "A", 70: "B", 60: "C", 50: "D", 40: "E", 39.99: "F", 0: "F"}
        for avg, grade in cases.items():
            with self.subTest(avg=avg):
                self.assertEqual(grade_for(avg), grade)


if __name__ == "__main__":
    unittest.main()
