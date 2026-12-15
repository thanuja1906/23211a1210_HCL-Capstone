import unittest

from models import SUBJECTS, Student, ValidationError
from repository import DuplicateRollNumber, StudentNotFound, StudentRepository


def student(roll="R001", name="Asha Rao", dept="CSE", mark=70):
    return Student(roll, name, dept, {s: mark for s in SUBJECTS})


class RepositoryTests(unittest.TestCase):
    def setUp(self):
        self.repo = StudentRepository(":memory:")

    def tearDown(self):
        self.repo.close()

    def test_add_and_get(self):
        self.repo.add(student())
        got = self.repo.get("r001")
        self.assertEqual(got.name, "Asha Rao")
        self.assertEqual(got.marks["Maths"], 70.0)

    def test_duplicate_roll_number_rejected(self):
        self.repo.add(student())
        with self.assertRaises(DuplicateRollNumber):
            self.repo.add(student(name="Someone Else"))
        self.assertEqual(self.repo.count(), 1)
        self.assertEqual(self.repo.get("R001").name, "Asha Rao")      # original untouched

    def test_duplicate_roll_number_is_case_insensitive(self):
        self.repo.add(student("R001"))
        with self.assertRaises(DuplicateRollNumber):
            self.repo.add(student(" r001 "))

    def test_update_name_and_marks(self):
        self.repo.add(student())
        self.repo.update("R001", name="Asha K Rao", marks={"Maths": 95})
        got = self.repo.get("R001")
        self.assertEqual((got.name, got.marks["Maths"], got.marks["Physics"]), ("Asha K Rao", 95.0, 70.0))

    def test_update_non_existent_student(self):
        with self.assertRaises(StudentNotFound):
            self.repo.update("NOPE", name="X Y")

    def test_invalid_update_changes_nothing(self):
        self.repo.add(student())
        with self.assertRaises(ValidationError):
            self.repo.update("R001", marks={"Maths": 150})
        self.assertEqual(self.repo.get("R001").marks["Maths"], 70.0)

    def test_delete(self):
        self.repo.add(student())
        self.repo.delete("R001")
        self.assertFalse(self.repo.exists("R001"))
        with self.assertRaises(StudentNotFound):
            self.repo.delete("R001")

    def test_search_by_roll_name_department(self):
        self.repo.add(student("R001", "Asha Rao", "CSE"))
        self.repo.add(student("R002", "Kabir Khan", "ECE"))
        self.assertEqual([s.roll_no for s in self.repo.search("kabir")], ["R002"])
        self.assertEqual([s.roll_no for s in self.repo.search("r00")], ["R001", "R002"])
        self.assertEqual([s.roll_no for s in self.repo.search("ece")], ["R002"])
        self.assertEqual(self.repo.search("zzz"), [])
        self.assertEqual(self.repo.search("  "), [])

    def test_empty_repository_gives_empty_dataframe_with_columns(self):
        df = self.repo.to_dataframe()
        self.assertTrue(df.empty)
        self.assertIn("Maths", df.columns)


if __name__ == "__main__":
    unittest.main()
