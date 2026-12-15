import unittest

from analytics import (department_report, grade_distribution, needs_support, subject_stats,
                       summary, with_results)
from models import SUBJECTS, Student
from repository import StudentRepository


def build(rows):
    repo = StudentRepository(":memory:")
    for roll, dept, marks in rows:
        repo.add(Student(roll, "Test Student", dept, dict(zip(SUBJECTS, marks))))
    return repo.to_dataframe()


class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.df = build([
            ("R1", "CSE", [90, 90, 90, 90, 90]),     # A+, pass
            ("R2", "CSE", [60, 60, 60, 60, 60]),     # C, pass
            ("R3", "ECE", [80, 80, 80, 80, 30]),     # avg 70, FAIL (one failed subject)
            ("R4", "ECE", [45, 45, 45, 45, 45]),     # E, pass but average < 50
        ])

    def test_results_columns(self):
        r = with_results(self.df).set_index("roll_no")
        self.assertEqual(r.loc["R1", "total"], 450.0)
        self.assertEqual(r.loc["R2", "grade"], "C")
        self.assertEqual(r.loc["R3", "result"], "Fail")
        self.assertEqual(r.loc["R3", "failed_subjects"], "Computer Science")

    def test_summary_and_pass_percentage(self):
        s = summary(self.df)
        self.assertEqual((s["students"], s["passed"], s["failed"]), (4, 3, 1))
        self.assertEqual(s["pass_percentage"], 75.0)
        self.assertEqual(s["topper"]["roll_no"], "R1")
        self.assertEqual(s["lowest"]["roll_no"], "R4")

    def test_subject_stats(self):
        st = subject_stats(self.df).set_index("subject")
        self.assertEqual(st.loc["Maths", "average"], 68.75)
        self.assertEqual(st.loc["Computer Science", "pass_percentage"], 75.0)
        self.assertEqual(st.loc["Maths", "highest"], 90.0)

    def test_grade_distribution_includes_all_grades(self):
        d = grade_distribution(self.df)
        self.assertEqual(list(d.index), ["A+", "A", "B", "C", "D", "E", "F"])
        self.assertEqual(d["A+"], 1)
        self.assertEqual(d["B"], 1)
        self.assertEqual(int(d.sum()), 4)

    def test_department_report(self):
        rep = department_report(self.df).set_index("department")
        self.assertEqual(rep.loc["CSE", "pass_percentage"], 100.0)
        self.assertEqual(rep.loc["ECE", "pass_percentage"], 50.0)

    def test_needs_support_lists_failed_and_low_average(self):
        n = needs_support(self.df).set_index("roll_no")
        self.assertEqual(set(n.index), {"R3", "R4"})
        self.assertIn("failed", n.loc["R3", "reason"])
        self.assertIn("average below 50", n.loc["R4", "reason"])

    def test_empty_dataframe_is_handled(self):
        empty = StudentRepository(":memory:").to_dataframe()
        s = summary(empty)
        self.assertEqual((s["students"], s["pass_percentage"]), (0, 0.0))
        self.assertTrue(needs_support(empty).empty)
        self.assertTrue(department_report(empty).empty)
        self.assertEqual(int(grade_distribution(empty).sum()), 0)
        self.assertEqual(subject_stats(empty)["average"].sum(), 0.0)


if __name__ == "__main__":
    unittest.main()
