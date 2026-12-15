"""Reusable cleaning functions (kept separate so they can be unit-tested)."""
from pyspark.sql import Window, DataFrame
from pyspark.sql import functions as F

DEPT_MAP = {"cse": "CSE", "computer science": "CSE", "ece": "ECE", "electronics": "ECE",
            "it": "IT", "information technology": "IT", "mech": "MECH", "mechanical": "MECH",
            "civil": "CIVIL"}
SCORE_COLS = ["aptitude_score", "coding_score", "communication_score"]


def trim_strings(df: DataFrame) -> DataFrame:
    """Trim whitespace on every string column."""
    return df.select([F.trim(F.col(c)).alias(c) if t == "string" else F.col(c) for c, t in df.dtypes])


def blank_to_null(df: DataFrame, col: str) -> DataFrame:
    return df.withColumn(col, F.when(F.trim(F.col(col)) == "", None).otherwise(F.col(col)))


def normalize_department(df: DataFrame) -> DataFrame:
    """Map spelling variants to a standard code; blank/unknown -> 'UNKNOWN'."""
    mapping = F.create_map([F.lit(x) for kv in DEPT_MAP.items() for x in kv])
    return df.withColumn("department",
                         F.coalesce(mapping[F.lower(F.trim(F.col("department")))], F.lit("UNKNOWN")))


def dedupe_students(df: DataFrame) -> DataFrame:
    """One row per student_id; keep the row with the highest CGPA."""
    w = Window.partitionBy("student_id").orderBy(F.col("cgpa").desc_nulls_last())
    return df.withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn")


def add_avg_score(df: DataFrame, cols=SCORE_COLS) -> DataFrame:
    """Add missing_score_flag and avg_score (average of the non-null scores only)."""
    present = sum(F.col(c).isNotNull().cast("int") for c in cols)
    total = sum(F.coalesce(F.col(c), F.lit(0)) for c in cols)
    return (df.withColumn("missing_score_flag", F.when(present < len(cols), 1).otherwise(0))
              .withColumn("avg_score", F.when(present > 0, F.round(total / present, 2))))


def dedupe_applications(df: DataFrame) -> DataFrame:
    """Remove repeated application_ids and repeated (student, company) pairs (keep earliest)."""
    df = df.dropDuplicates(["application_id"])
    w = Window.partitionBy("student_id", "company_id").orderBy("application_date")
    return df.withColumn("rn", F.row_number().over(w)).filter("rn = 1").drop("rn")


def split_orphans(apps: DataFrame, companies: DataFrame, students: DataFrame):
    """Return (valid_apps, orphans_unknown_company, orphans_unknown_student)."""
    orph_co = apps.join(companies.select("company_id"), "company_id", "left_anti")
    orph_st = apps.join(students.select("student_id"), "student_id", "left_anti")
    valid = (apps.join(companies.select("company_id"), "company_id", "left_semi")
                 .join(students.select("student_id"), "student_id", "left_semi"))
    return valid, orph_co, orph_st
