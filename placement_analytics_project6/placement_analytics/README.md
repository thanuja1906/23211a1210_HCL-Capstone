# Placement and Recruitment Analytics using PySpark (HCL Capstone Project 6)

A PySpark pipeline that combines student, assessment, company and application data
and produces department-wise, company-wise and overall placement reports.
All data is **anonymized synthetic** (Student_0001 ... ; fictional companies).

## Quick start: Streamlit dashboard (recommended)
```
pip install -r requirements.txt
python generate_data.py          # once
streamlit run streamlit_app.py   # opens http://localhost:8501
```
If no reports exist, the dashboard offers a **Run pipeline** button (it runs the PySpark job for you).
Pages: Dashboard (KPIs, funnel, charts, insights), Departments, Companies (top-N slider), Student Explorer
(filters, profile, CSV download), Data Quality, SQL Console. Screenshots are in `ui_screenshots/`.

## Quick start: command-line menu app
```
pip install pyspark
python generate_data.py     # once: creates data/*.csv
python app.py               # menu; the first run builds the reports automatically
```
Menu options: overall / department / company summaries, top-N companies, top students per department,
month-wise trend, student search by ID or name, eligible students who never applied, data-quality
report, quarantined applications, a read-only Spark SQL console (tables: `students`, `applications`,
`companies`) and a refresh option that re-runs the pipeline.
Command-line shortcuts: `python app.py --refresh`, `--report department`, `--student S0023`.

## Setup
```
pip install pyspark        # needs Java 11/17/21
python generate_data.py    # (re)creates data/*.csv with deliberate data-quality issues
python placement_pipeline.py
```

## Files
| File | Purpose |
|---|---|
| generate_data.py | Creates the 4 sample CSVs |
| placement_pipeline.py | Load -> clean -> join -> metrics -> Spark SQL -> windows -> write |
| data/ | students, assessments, companies, applications (CSV) |
| output/csv/ | Final reports (CSV) |
| output/parquet/ | Joined, enriched applications, partitioned by department |
| cleaning.py | Reusable cleaning functions (imported by the pipeline and the tests) |
| test_cleaning.py | 10 unit tests; run `python -m unittest test_cleaning -v` |
| test_results.txt | Saved output of the unit tests |
| run_log.txt | Console output of a full run |
| screenshots/ | Images of schemas, cleaning, joins, aggregations, SQL, windows, tests |
| VALIDATION_NOTES.md | Row-count reconciliation, issues handled, cross-checks, limitations |
| VIVA_QA.md | 25 likely viva questions with answers |
| streamlit_app.py | Streamlit dashboard (charts, filters, SQL console) |
| requirements.txt, .streamlit/ | Dependencies and theme |
| app.py | Menu-driven application (reports, student search, SQL console) |

## Data dictionary
- **students**: student_id, name, department, cgpa, graduation_year, backlogs
- **assessments**: student_id, aptitude_score, coding_score, communication_score
- **companies**: company_id, company_name, job_role, package_lpa, min_cgpa, max_backlogs
- **applications**: application_id, student_id, company_id, status (Applied / Shortlisted / Selected / Rejected), application_date

## Cleaning rules
1. Trim strings; drop students with no `student_id`.
2. Normalize department names (`cse`, `Computer Science`, `CSE ` -> `CSE`); blanks -> `UNKNOWN`.
3. Duplicate `student_id`: keep the row with highest CGPA (`row_number` window).
4. Missing CGPA: row kept, student flagged not eligible.
5. Assessment: dedupe by student; average computed over available scores; missing-score flag added.
6. Applications: dedupe on (student, company); orphan applications (unknown company/student)
   are detected with `left_anti` joins and written to `quarantined_applications` instead of being silently lost.

## Definitions
- **Eligible student**: CGPA >= 6.0 and backlogs <= 1 (constants at top of the script).
- **Placed student**: has at least one application with status `Selected` (counted distinct).
- **Placement rate** = placed / total students in the department.
- **Company selection rate** = selected / applications.

## Test cases covered (from the brief)
| Case | Where handled |
|---|---|
| Student without an application | 50 such students -> `students_not_applied.csv` |
| Application with unknown company | quarantined (C99) |
| Duplicate application | removed (2 found) |
| Missing score | flagged, average uses available scores |
| No selections | company/dept rates use `coalesce` so zero counts show as 0, no nulls |

## Spark concepts demonstrated
Explicit schemas, PERMISSIVE read mode, `groupBy/agg`, joins (left, left_semi, left_anti),
`createOrReplaceTempView` + Spark SQL (incl. `NOT EXISTS`), window functions
(`row_number`, `dense_rank`, `partitionBy`), `cache()`, CSV and partitioned Parquet output.
Transformations (select, filter, join, groupBy) are lazy; actions (`count`, `show`, `write`) trigger execution.

## Optional enhancements included
- **Top-N company report** (`TOP_N = 3`, change at top of script): `output/csv/top_n_companies`.
- **Month-wise trend** with running total of offers: `output/csv/monthly_trend`
  (a year-wise comparison needs more than one graduation year, so months are used).
- **Unit tests** for the cleaning logic.

## Ideas for further extension
A larger generated dataset to compare run times, and a second graduation year for a true year-wise comparison.
