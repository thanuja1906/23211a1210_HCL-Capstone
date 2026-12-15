import os
import tempfile
import unittest

from csv_io import export_csv, import_csv
from repository import StudentRepository

HEADER = "roll_no,name,department,Maths,Physics,Chemistry,English,Computer Science\n"


class CsvTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.repo = StudentRepository(":memory:")

    def tearDown(self):
        self.dir.cleanup()

    def write(self, text, name="in.csv"):
        path = os.path.join(self.dir.name, name)
        with open(path, "w", newline="") as f:
            f.write(text)
        return path

    def test_empty_file(self):
        res = import_csv(self.write(""), self.repo)
        self.assertEqual(res.added, 0)
        self.assertIn("empty", res.errors[0].lower())

    def test_whitespace_only_file(self):
        self.assertIn("empty", import_csv(self.write("  \n\n"), self.repo).errors[0].lower())

    def test_header_only_file(self):
        res = import_csv(self.write(HEADER), self.repo)
        self.assertEqual(res.added, 0)
        self.assertIn("no data rows", res.errors[0])

    def test_missing_file(self):
        res = import_csv(os.path.join(self.dir.name, "nope.csv"), self.repo)
        self.assertIn("not found", res.errors[0].lower())

    def test_missing_columns(self):
        res = import_csv(self.write("roll_no,name\nR1,Asha Rao\n"), self.repo)
        self.assertEqual(res.added, 0)
        self.assertIn("Missing column", res.errors[0])

    def test_good_and_bad_rows_are_separated(self):
        text = HEADER + ("R1,Asha Rao,CSE,80,70,60,50,90\n"          # good
                         "R2,,CSE,80,70,60,50,90\n"                  # blank name
                         "R3,Kabir Khan,ECE,80,170,60,50,90\n"       # marks > 100
                         "R4,Meera Das,IT,80,abc,60,50,90\n"         # not a number
                         "R1,Asha Again,CSE,10,10,10,10,10\n"        # duplicate roll number
                         "R5,Rohan Iyer,IT,80,70,60,50\n")           # short row -> missing marks
        res = import_csv(self.write(text), self.repo)
        self.assertEqual(res.added, 1)
        self.assertEqual(res.duplicates, 1)
        self.assertEqual(len(res.errors), 5)
        self.assertEqual(self.repo.count(), 1)

    def test_case_insensitive_headers_and_bom(self):
        text = "\ufeffRoll_No,NAME,Department,maths,physics,chemistry,english,computer science\nR1,Asha Rao,CSE,1,2,3,4,5\n"
        self.assertEqual(import_csv(self.write(text), self.repo).added, 1)

    def test_export_round_trip(self):
        import_csv(self.write(HEADER + "R1,Asha Rao,CSE,80,70,60,50,90\n"), self.repo)
        out = export_csv(self.repo.to_dataframe(), os.path.join(self.dir.name, "x", "out.csv"))
        with open(out) as f:
            first = f.readline()
        self.assertIn("average", first)
        self.assertIn("grade", first)


if __name__ == "__main__":
    unittest.main()
