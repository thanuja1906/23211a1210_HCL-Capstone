"""Unit tests for cleaning.py.  Run:  python -m unittest test_cleaning -v"""
import unittest
from datetime import date
from pyspark.sql import SparkSession
from pyspark.sql.types import (StructType, StructField, StringType, DoubleType, IntegerType, DateType)
from cleaning import (normalize_department, dedupe_students, add_avg_score,
                      dedupe_applications, split_orphans, blank_to_null)

STUDENT_SCHEMA = StructType([StructField("student_id", StringType()), StructField("department", StringType()),
                             StructField("cgpa", DoubleType())])
ASSESS_SCHEMA = StructType([StructField(c, t) for c, t in [("student_id", StringType()),
                 ("aptitude_score", IntegerType()), ("coding_score", IntegerType()),
                 ("communication_score", IntegerType())]])
APP_SCHEMA = StructType([StructField("application_id", StringType()), StructField("student_id", StringType()),
                         StructField("company_id", StringType()), StructField("application_date", DateType())])


class CleaningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spark = (SparkSession.builder.master("local[1]").appName("tests")
                     .config("spark.sql.shuffle.partitions", "2").config("spark.ui.enabled", "false").getOrCreate())
        cls.spark.sparkContext.setLogLevel("ERROR")

    @classmethod
    def tearDownClass(cls):
        cls.spark.stop()

    # ---- department normalisation
    def test_department_variants_are_standardised(self):
        df = self.spark.createDataFrame([("S1", "cse", 7.0), ("S2", "Computer Science", 7.0),
                                         ("S3", "CSE ", 7.0), ("S4", "Electronics", 7.0)], STUDENT_SCHEMA)
        got = {r.student_id: r.department for r in normalize_department(df).collect()}
        self.assertEqual(got, {"S1": "CSE", "S2": "CSE", "S3": "CSE", "S4": "ECE"})

    def test_missing_or_unknown_department_becomes_unknown(self):
        df = self.spark.createDataFrame([("S1", None, 7.0), ("S2", "", 7.0), ("S3", "Biotech", 7.0)], STUDENT_SCHEMA)
        self.assertTrue(all(r.department == "UNKNOWN" for r in normalize_department(df).collect()))

    # ---- student de-duplication
    def test_duplicate_student_keeps_highest_cgpa(self):
        df = self.spark.createDataFrame([("S1", "CSE", 6.5), ("S1", "CSE", 8.1), ("S2", "IT", 7.0)], STUDENT_SCHEMA)
        out = {r.student_id: r.cgpa for r in dedupe_students(df).collect()}
        self.assertEqual(out, {"S1": 8.1, "S2": 7.0})

    def test_null_cgpa_row_is_kept_when_not_duplicated(self):
        df = self.spark.createDataFrame([("S1", "CSE", None)], STUDENT_SCHEMA)
        self.assertEqual(dedupe_students(df).count(), 1)

    def test_blank_id_becomes_null(self):
        df = self.spark.createDataFrame([("", "CSE", 7.0), ("S1", "CSE", 7.0)], STUDENT_SCHEMA)
        self.assertEqual(blank_to_null(df, "student_id").filter("student_id IS NULL").count(), 1)

    # ---- assessment scores
    def test_average_ignores_missing_scores_and_sets_flag(self):
        df = self.spark.createDataFrame([("S1", 60, None, 80), ("S2", 90, 60, 60)], ASSESS_SCHEMA)
        rows = {r.student_id: r for r in add_avg_score(df).collect()}
        self.assertEqual(rows["S1"].avg_score, 70.0)
        self.assertEqual(rows["S1"].missing_score_flag, 1)
        self.assertEqual(rows["S2"].avg_score, 70.0)
        self.assertEqual(rows["S2"].missing_score_flag, 0)

    def test_all_scores_missing_gives_null_average(self):
        df = self.spark.createDataFrame([("S1", None, None, None)], ASSESS_SCHEMA)
        self.assertIsNone(add_avg_score(df).collect()[0].avg_score)

    # ---- applications
    def test_duplicate_application_removed_keeps_earliest(self):
        df = self.spark.createDataFrame([("A1", "S1", "C1", date(2026, 9, 5)),
                                         ("A2", "S1", "C1", date(2026, 9, 1)),
                                         ("A3", "S1", "C2", date(2026, 9, 2))], APP_SCHEMA)
        out = {r.application_id for r in dedupe_applications(df).collect()}
        self.assertEqual(out, {"A2", "A3"})

    def test_orphan_applications_are_split_out(self):
        apps = self.spark.createDataFrame([("A1", "S1", "C1", None), ("A2", "S1", "C99", None),
                                           ("A3", "S9", "C1", None)], APP_SCHEMA)
        students = self.spark.createDataFrame([("S1",)], ["student_id"])
        companies = self.spark.createDataFrame([("C1",)], ["company_id"])
        valid, o_co, o_st = split_orphans(apps, companies, students)
        self.assertEqual([r.application_id for r in valid.collect()], ["A1"])
        self.assertEqual([r.application_id for r in o_co.collect()], ["A2"])
        self.assertEqual([r.application_id for r in o_st.collect()], ["A3"])

    # ---- empty input
    def test_empty_input_does_not_fail(self):
        empty = self.spark.createDataFrame([], STUDENT_SCHEMA)
        self.assertEqual(dedupe_students(normalize_department(empty)).count(), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
