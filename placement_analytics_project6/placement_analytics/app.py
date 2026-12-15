"""
Placement Analytics Application (menu-driven, PySpark)
------------------------------------------------------
  python app.py                      -> interactive menu
  python app.py --refresh            -> re-run the pipeline, then exit
  python app.py --report department  -> print one report and exit
  python app.py --student S0023      -> search a student by ID or name
Reports: department, company, topn, trend, quality, notapplied, overall, quarantine
"""
import argparse, os, subprocess, sys

OUT = "output"
REPORTS = {
    "overall": ("overall_summary", "Overall placement summary"),
    "department": ("department_summary", "Department-wise placement summary"),
    "company": ("company_summary", "Company-wise summary (with selection rank)"),
    "topn": ("top_n_companies", "Top companies by selections"),
    "trend": ("monthly_trend", "Month-wise applications and offers"),
    "quality": ("data_quality_report", "Data-quality report"),
    "notapplied": ("students_not_applied", "Students who never applied"),
    "quarantine": ("quarantined_applications", "Quarantined (invalid) applications"),
    "toprank": ("top_students_by_dept", "Top-3 students per department by assessment score"),
}
_spark = None


def spark():
    """Start Spark lazily (it takes a few seconds, so only when needed)."""
    global _spark
    if _spark is None:
        from pyspark.sql import SparkSession
        _spark = (SparkSession.builder.appName("PlacementApp").master("local[*]")
                  .config("spark.sql.shuffle.partitions", "4").config("spark.ui.enabled", "false")
                  .config("spark.ui.showConsoleProgress", "false").getOrCreate())
        _spark.sparkContext.setLogLevel("ERROR")
    return _spark


def outputs_exist():
    return os.path.isdir(f"{OUT}/csv/student_profile")


def refresh():
    """Re-run the full pipeline (placement_pipeline.py) and save its log."""
    if not os.path.isdir("data"):
        print("data/ folder missing - run: python generate_data.py"); return False
    global _spark
    if _spark is not None:           # free the session before the pipeline starts its own
        _spark.stop(); _spark = None
    print("Running pipeline ... (about 30-60 seconds)")
    with open("run_log.txt", "w") as log:
        rc = subprocess.call([sys.executable, "placement_pipeline.py"], stdout=log, stderr=subprocess.STDOUT)
    print("Pipeline finished. Reports refreshed." if rc == 0 else "Pipeline FAILED - see run_log.txt")
    return rc == 0


def load_csv(name):
    return spark().read.csv(f"{OUT}/csv/{name}", header=True, inferSchema=True)


def show_report(key):
    folder, title = REPORTS[key]
    print(f"\n=== {title} ===")
    df = load_csv(folder)
    n = df.count()
    if n == 0:
        print("(no rows)")
    else:
        df.show(50, truncate=False)


def search_student(term):
    from pyspark.sql import functions as F
    term = term.strip()
    if not term:
        print("Enter a student ID or part of a name."); return
    prof = load_csv("student_profile")
    hits = prof.filter((F.upper("student_id") == term.upper()) | F.lower("name").contains(term.lower()))
    if hits.count() == 0:
        print(f"No student found for '{term}'."); return
    if hits.count() > 5:
        print(f"{hits.count()} matches, showing first 5 - be more specific for details.")
    hits.limit(5).show(truncate=False)
    ids = [r.student_id for r in hits.limit(5).collect()]
    apps = spark().read.parquet(f"{OUT}/parquet/applications_enriched")
    a = (apps.filter(F.col("student_id").isin(ids))
         .select("student_id", "company_name", "job_role", "package_lpa", "status",
                 "application_date", "meets_company_criteria").orderBy("student_id", "application_date"))
    if a.count() == 0:
        print("This student has no valid applications.")
    else:
        print("Applications:"); a.show(truncate=False)


def sql_console():
    print("\nSQL console. Tables: students, applications, companies. Type 'back' to return.")
    prof = load_csv("student_profile"); prof.createOrReplaceTempView("students")
    spark().read.parquet(f"{OUT}/parquet/applications_enriched").createOrReplaceTempView("applications")
    load_csv("company_summary").createOrReplaceTempView("companies")
    while True:
        try:
            q = input("sql> ").strip().rstrip(";")
        except EOFError:
            return
        if q.lower() in ("back", "exit", "quit", ""):
            return
        if not q.lower().startswith("select"):
            print("Only SELECT queries are allowed."); continue
        try:
            spark().sql(q).show(50, truncate=False)
        except Exception as e:
            print("Query error:", str(e).splitlines()[0][:200])


def topn_prompt():
    from pyspark.sql import functions as F
    raw = input("How many companies (N)? [3]: ").strip() or "3"
    if not raw.isdigit() or int(raw) < 1:
        print("Please enter a positive whole number."); return
    df = load_csv("company_summary").orderBy(F.desc("selected"), F.desc("selection_rate_pct"), F.desc("package_lpa"))
    print(f"\n=== Top {raw} companies ===")
    df.select("company_name", "job_role", "package_lpa", "applications", "selected", "selection_rate_pct") \
      .limit(int(raw)).show(truncate=False)


MENU = """
================ PLACEMENT ANALYTICS ================
 1. Overall summary             6. Month-wise trend
 2. Department-wise summary     7. Search student (ID or name)
 3. Company-wise summary        8. Eligible students not applied
 4. Top-N companies             9. Data-quality report
 5. Top students per department 10. Quarantined applications
 11. Run Spark SQL query        12. Refresh (re-run pipeline)
 0. Exit
======================================================"""
CHOICES = {"1": "overall", "2": "department", "3": "company", "5": "toprank", "6": "trend",
           "8": "notapplied", "9": "quality", "10": "quarantine"}


def menu():
    while True:
        print(MENU)
        try:
            c = input("Choose an option: ").strip()
        except EOFError:
            break
        if c == "0":
            break
        elif c in CHOICES:
            show_report(CHOICES[c])
        elif c == "4":
            topn_prompt()
        elif c == "7":
            search_student(input("Student ID or name: "))
        elif c == "11":
            sql_console()
        elif c == "12":
            refresh()
        else:
            print("Invalid choice, please enter a number from the menu.")


def main():
    ap = argparse.ArgumentParser(description="Placement Analytics (PySpark)")
    ap.add_argument("--refresh", action="store_true", help="re-run the pipeline")
    ap.add_argument("--report", choices=sorted(REPORTS), help="print one report")
    ap.add_argument("--student", help="search a student by ID or name")
    args = ap.parse_args()

    if args.refresh:
        sys.exit(0 if refresh() else 1)
    if not outputs_exist() and not refresh():
        sys.exit(1)
    if args.report:
        show_report(args.report)
    elif args.student:
        search_student(args.student)
    else:
        menu()
    if _spark is not None:
        _spark.stop()


if __name__ == "__main__":
    main()
