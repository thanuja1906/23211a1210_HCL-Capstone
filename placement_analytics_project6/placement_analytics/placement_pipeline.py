"""
Placement and Recruitment Analytics using PySpark
-------------------------------------------------
Stages: 1 Load -> 2 Clean/validate -> 3 Join -> 4 Metrics (DataFrame API)
        -> 5 Spark SQL reports -> 6 Window rankings -> 7 Write CSV/Parquet
Run:  python placement_pipeline.py
"""
import os, shutil
from cleaning import (trim_strings, blank_to_null, normalize_department, dedupe_students,
                      add_avg_score, dedupe_applications, split_orphans)
from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F
from pyspark.sql.types import (StructType, StructField, StringType,
                               DoubleType, IntegerType)

DATA_DIR, OUT_DIR = "data", "output"
ELIGIBLE_MIN_CGPA = 6.0      # institute-level eligibility rule
ELIGIBLE_MAX_BACKLOGS = 1
TOP_N = 3                    # size of the top-N company report

spark = (SparkSession.builder.appName("PlacementAnalytics")
         .master("local[*]").config("spark.sql.shuffle.partitions", "4")
         .config("spark.ui.showConsoleProgress", "false").getOrCreate())
spark.sparkContext.setLogLevel("ERROR")

def banner(t): print(f"\n{'=' * 70}\n{t}\n{'=' * 70}")

# ------------------------------------------------------------------ 1. LOAD
banner("1. LOAD DATASETS (explicit schemas)")
schemas = {
    "students": StructType([
        StructField("student_id", StringType()), StructField("name", StringType()),
        StructField("department", StringType()), StructField("cgpa", DoubleType()),
        StructField("graduation_year", IntegerType()), StructField("backlogs", IntegerType())]),
    "assessments": StructType([
        StructField("student_id", StringType()), StructField("aptitude_score", IntegerType()),
        StructField("coding_score", IntegerType()), StructField("communication_score", IntegerType())]),
    "companies": StructType([
        StructField("company_id", StringType()), StructField("company_name", StringType()),
        StructField("job_role", StringType()), StructField("package_lpa", DoubleType()),
        StructField("min_cgpa", DoubleType()), StructField("max_backlogs", IntegerType())]),
    "applications": StructType([
        StructField("application_id", StringType()), StructField("student_id", StringType()),
        StructField("company_id", StringType()), StructField("status", StringType()),
        StructField("application_date", StringType())]),
}
raw = {n: spark.read.csv(f"{DATA_DIR}/{n}.csv", header=True, schema=s, mode="PERMISSIVE")
       for n, s in schemas.items()}
for n, df in raw.items():
    print(f"{n}: {df.count()} rows"); df.printSchema()

# ----------------------------------------------------------------- 2. CLEAN
banner("2. CLEAN AND VALIDATE")
dq = []   # data-quality log: (dataset, issue, rows_affected)

# --- students
st = blank_to_null(trim_strings(raw["students"]), "student_id")
n_noid = st.filter(F.col("student_id").isNull()).count()
st = st.dropna(subset=["student_id"])
dq.append(("students", "missing student_id (dropped)", n_noid))
st = normalize_department(st)
dq.append(("students", "missing/unknown department -> 'UNKNOWN'",
           st.filter(F.col("department") == "UNKNOWN").count()))
before = st.count()
st = dedupe_students(st)
dq.append(("students", "duplicate student_id (kept highest-CGPA row)", before - st.count()))
dq.append(("students", "missing cgpa (kept, flagged ineligible)", st.filter(F.col("cgpa").isNull()).count()))
st = st.withColumn("backlogs", F.coalesce("backlogs", F.lit(0)))

# --- assessments
a = raw["assessments"]
before = a.count()
a = a.dropna(subset=["student_id"]).dropDuplicates(["student_id"])
dq.append(("assessments", "duplicate student rows", before - a.count()))
a = add_avg_score(a)
dq.append(("assessments", "rows with a missing score (avg uses available scores)", a.filter("missing_score_flag = 1").count()))

# --- companies
co = raw["companies"].dropna(subset=["company_id"]).dropDuplicates(["company_id"])

# --- applications
ap = raw["applications"].dropna(subset=["student_id", "company_id"])
ap = ap.withColumn("status", F.initcap(F.trim("status"))) \
       .withColumn("application_date", F.to_date("application_date"))
before = ap.count()
ap = dedupe_applications(ap)
dq.append(("applications", "duplicate applications (same student+company)", before - ap.count()))
ap, orph_co, orph_st = split_orphans(ap, co, st)
dq.append(("applications", "unknown company_id (quarantined)", orph_co.count()))
dq.append(("applications", "unknown student_id (quarantined)", orph_st.count()))

dq_df = spark.createDataFrame(dq, ["dataset", "issue", "rows_affected"])
dq_df.show(truncate=False)

# ------------------------------------------------------------------ 3. JOIN
banner("3. JOIN STUDENT + ASSESSMENT + APPLICATION + COMPANY")
student_profile = (st.join(a.select("student_id", "avg_score", "missing_score_flag"), "student_id", "left")
    .withColumn("assessment_taken", F.col("avg_score").isNotNull())
    .withColumn("eligible", (F.col("cgpa") >= ELIGIBLE_MIN_CGPA) & (F.col("backlogs") <= ELIGIBLE_MAX_BACKLOGS)
                & F.col("cgpa").isNotNull()))
student_profile.cache()

app_full = (ap.join(student_profile.select("student_id", "department", "cgpa", "backlogs", "avg_score"), "student_id")
              .join(co, "company_id")
              .withColumn("meets_company_criteria",
                          (F.col("cgpa") >= F.col("min_cgpa")) & (F.col("backlogs") <= F.col("max_backlogs"))))
app_full.cache()
print("Joined application rows:", app_full.count())
app_full.select("application_id", "student_id", "department", "company_name", "status",
                "meets_company_criteria").show(8, truncate=False)

stu_no_app = student_profile.join(ap.select("student_id").distinct(), "student_id", "left_anti")
print("Students with no application:", stu_no_app.count())

# ----------------------------------------------- 4. DATAFRAME API METRICS
banner("4. METRICS (DataFrame API)")
total_students = student_profile.count()
eligible_students = student_profile.filter("eligible").count()
placed_ids = app_full.filter(F.col("status") == "Selected").select("student_id").distinct()
placed = placed_ids.count()
overall = spark.createDataFrame([(
    total_students, eligible_students, ap.select("student_id").distinct().count(),
    ap.count(), placed, round(100 * placed / total_students, 2),
    round(100 * placed / eligible_students, 2) if eligible_students else 0.0)],
    ["total_students", "eligible_students", "students_applied", "total_applications",
     "students_placed", "placement_pct_of_all", "placement_pct_of_eligible"])
overall.show(truncate=False)

placed_flag = placed_ids.withColumn("placed", F.lit(1))
dept_df = (student_profile.join(placed_flag, "student_id", "left")
    .groupBy("department").agg(
        F.count("*").alias("total_students"),
        F.sum(F.col("eligible").cast("int")).alias("eligible"),
        F.sum(F.coalesce("placed", F.lit(0))).alias("placed"),
        F.round(F.avg("cgpa"), 2).alias("avg_cgpa"),
        F.round(F.avg("avg_score"), 2).alias("avg_assessment"))
    .withColumn("placement_rate_pct", F.round(100 * F.col("placed") / F.col("total_students"), 2))
    .orderBy(F.desc("placement_rate_pct")))
dept_df.show()

company_df = (app_full.groupBy("company_name", "job_role", "package_lpa").agg(
        F.count("*").alias("applications"),
        F.sum((F.col("status") == "Shortlisted").cast("int")).alias("shortlisted"),
        F.sum((F.col("status") == "Selected").cast("int")).alias("selected"),
        F.sum((~F.col("meets_company_criteria")).cast("int")).alias("applied_below_criteria"))
    .withColumn("selection_rate_pct", F.round(100 * F.col("selected") / F.col("applications"), 2))
    .orderBy(F.desc("selected")))
company_df.show(truncate=False)

# ------------------------------------------------------------- 5. SPARK SQL
banner("5. SPARK SQL REPORTS")
student_profile.createOrReplaceTempView("students")
app_full.createOrReplaceTempView("applications")
company_df.createOrReplaceTempView("company_summary")

sql_dept = spark.sql("""
    SELECT s.department,
           COUNT(DISTINCT s.student_id)                                   AS total_students,
           COUNT(DISTINCT CASE WHEN a.status='Selected' THEN s.student_id END) AS placed,
           ROUND(100.0 * COUNT(DISTINCT CASE WHEN a.status='Selected' THEN s.student_id END)
                 / COUNT(DISTINCT s.student_id), 2)                       AS placement_rate_pct
    FROM students s LEFT JOIN applications a ON s.student_id = a.student_id
    GROUP BY s.department ORDER BY placement_rate_pct DESC""")
print("-- Department-wise selection rate (SQL)"); sql_dept.show()

sql_top = spark.sql("""
    SELECT company_name, selected, applications, selection_rate_pct
    FROM company_summary WHERE selected > 0 ORDER BY selected DESC, selection_rate_pct DESC LIMIT 5""")
print("-- Top 5 companies by selections (SQL)"); sql_top.show(truncate=False)

sql_pkg = spark.sql("""
    SELECT department, ROUND(AVG(package_lpa), 2) AS avg_package_lpa, MAX(package_lpa) AS max_package_lpa,
           COUNT(*) AS offers
    FROM applications WHERE status='Selected' GROUP BY department ORDER BY avg_package_lpa DESC""")
print("-- Package statistics of selected students (SQL)"); sql_pkg.show()

sql_noapp = spark.sql("""
    SELECT department, COUNT(*) AS eligible_but_not_applied FROM students s
    WHERE eligible AND NOT EXISTS (SELECT 1 FROM applications a WHERE a.student_id = s.student_id)
    GROUP BY department ORDER BY eligible_but_not_applied DESC""")
print("-- Eligible students who never applied (SQL)"); sql_noapp.show()

# ------------------------------------------------------------ 6. WINDOW FUNCS
banner("6. WINDOW FUNCTION RANKINGS")
company_rank = company_df.withColumn(
    "selection_rank", F.dense_rank().over(Window.orderBy(F.desc("selected"))))
company_rank.select("selection_rank", "company_name", "selected", "applications").show(truncate=False)

w_dept = Window.partitionBy("department").orderBy(F.desc("avg_score"))
top_students = (student_profile.filter(F.col("avg_score").isNotNull())
    .withColumn("rank_in_dept", F.dense_rank().over(w_dept))
    .filter("rank_in_dept <= 3").select("department", "rank_in_dept", "student_id", "name", "cgpa", "avg_score")
    .orderBy("department", "rank_in_dept"))
print("Top-3 students by assessment score in each department"); top_students.show(20)

# ------------------------------------------------- 6b. OPTIONAL ENHANCEMENTS
banner(f"6b. ENHANCEMENTS: TOP-{TOP_N} COMPANIES AND MONTHLY TREND")
# Top-N companies: best by selections, then selection rate, then package (window + filter)
w_top = Window.orderBy(F.desc("selected"), F.desc("selection_rate_pct"), F.desc("package_lpa"))
top_n_companies = (company_df.withColumn("rank", F.row_number().over(w_top))
                   .filter(F.col("rank") <= TOP_N)
                   .select("rank", "company_name", "job_role", "package_lpa", "applications",
                           "selected", "selection_rate_pct"))
top_n_companies.show(truncate=False)

# Month-wise trend of applications and selections, with a running total of offers
monthly = (app_full.withColumn("month", F.date_format("application_date", "yyyy-MM"))
    .groupBy("month").agg(F.count("*").alias("applications"),
                          F.sum((F.col("status") == "Selected").cast("int")).alias("selected"))
    .withColumn("cumulative_selected", F.sum("selected").over(Window.orderBy("month")
                .rowsBetween(Window.unboundedPreceding, Window.currentRow)))
    .orderBy("month"))
monthly.show()

# -------------------------------------------------------------- 7. WRITE OUT
banner("7. WRITE REPORTS")
if os.path.exists(OUT_DIR): shutil.rmtree(OUT_DIR)
reports = {"overall_summary": overall, "department_summary": dept_df, "company_summary": company_rank,
           "top_students_by_dept": top_students, "data_quality_report": dq_df,
           "student_profile": student_profile.select("student_id", "name", "department", "cgpa", "backlogs",
                                              "avg_score", "assessment_taken", "eligible"),
           "applications_enriched": app_full.select("application_id", "student_id", "department", "company_id",
                                                "company_name", "job_role", "package_lpa", "status",
                                                "application_date", "cgpa", "backlogs", "avg_score",
                                                "meets_company_criteria"),
           "top_n_companies": top_n_companies, "monthly_trend": monthly,
           "students_not_applied": stu_no_app.select("student_id", "department", "cgpa", "eligible"),
           "quarantined_applications": orph_co.unionByName(orph_st)}
for name, df in reports.items():
    df.coalesce(1).write.mode("overwrite").option("header", True).csv(f"{OUT_DIR}/csv/{name}")
    print("wrote", f"{OUT_DIR}/csv/{name}")
# partitioned Parquet of the full joined dataset for further analysis
app_full.write.mode("overwrite").partitionBy("department").parquet(f"{OUT_DIR}/parquet/applications_enriched")
print("wrote", f"{OUT_DIR}/parquet/applications_enriched (partitioned by department)")

spark.stop()
