# Placement & Recruitment Analytics using PySpark

An end-to-end data engineering and analytics project that processes student, assessment, company, and placement application data using **Apache PySpark** and presents insights through an interactive **Streamlit dashboard**.

The project demonstrates data cleaning, validation, joins, aggregations, Spark SQL, window functions, CSV reports, and partitioned Parquet storage.

> **Dataset:** Anonymized synthetic data. Student names and company details are fictional.

---

## Key Features

- **Data Engineering:** End-to-end PySpark pipeline.
- **Data Cleaning:** Handles duplicates, missing values, invalid records, and inconsistent department names.
- **Data Integration:** Joins student, assessment, company, and application datasets.
- **Placement Analytics:** Overall, department-wise, and company-wise reports.
- **Student Explorer:** Search and filter student profiles and application history.
- **Company Analytics:** Top-N companies, packages, and selection rates.
- **Trend Analysis:** Monthly placement trends.
- **Data Quality:** Identifies quarantined applications and students who never applied.
- **Spark SQL Console:** Explore processed datasets using SQL.
- **Data Export:** CSV reports and department-partitioned Parquet output.
- **Unit Testing:** Automated tests for data-cleaning functions.

---

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Apache PySpark | Distributed data processing |
| Spark SQL | Analytical queries |
| Streamlit | Interactive dashboard |
| Pandas | Data handling |
| Plotly | Interactive visualizations |
| Parquet / CSV | Data storage |
| Unittest | Unit testing |

---

## Application Screenshots

### 1. Main Dashboard

Overview of placement KPIs, analytics, and visual insights.

![Placement Dashboard](placement_analytics/ui_screenshots/dashboard.png)

### 2. Department Analytics

Department-wise placement performance and comparisons.

![Department Analytics](placement_analytics/ui_screenshots/departments.png)


### 3. Student Explorer

Search student profiles, filter records, and inspect application details.

![Student Explorer](placement_analytics/ui_screenshots/student_explorer.png)


### 4. Spark SQL Console

Execute SQL queries against processed datasets.

![SQL Console](placement_analytics/ui_screenshots/sql_console.png)

---

## PySpark Pipeline Implementation

### 1. Schemas and Row Counts

![Schemas and Row Counts](placement_analytics/screenshots/01_schemas_and_row_counts.png)

### 2. Spark SQL Reports

![Spark SQL Reports](placement_analytics/screenshots/05_spark_sql_reports.png)

### 3. Window Functions and Rankings

![Window Rankings](placement_analytics/screenshots/06_window_rankings.png)

### 4. Top-N and Monthly Trend Enhancements

![Enhancements](placement_analytics/screenshots/07_enhancements_topn_trend.png)

---

## Project Structure

```text
placement_analytics/
|
|-- .streamlit/
|   |-- config.toml
|
|-- data/
|   |-- students.csv
|   |-- assessments.csv
|   |-- companies.csv
|   |-- applications.csv
|
|-- output/
|   |-- csv/
|   |   |-- applications_enriched/
|   |   |-- company_summary/
|   |   |-- data_quality_report/
|   |   |-- department_summary/
|   |   |-- monthly_trend/
|   |   |-- overall_summary/
|   |   |-- quarantined_applications/
|   |   |-- students_not_applied/
|   |   |-- student_profile/
|   |   |-- top_n_companies/
|   |   |-- top_students_by_dept/
|   |
|   |-- parquet/
|       |-- applications_enriched/
|           |-- department=...
|
|-- screenshots/
|   |-- 01_schemas_and_row_counts.png
|   |-- 02_data_quality_report.png
|   |-- 03_joins.png
|   |-- 04_dataframe_aggregations.png
|   |-- 05_spark_sql_reports.png
|   |-- 06_window_rankings.png
|   |-- 07_enhancements_topn_trend.png
|   |-- 08_unit_tests.png
|
|-- ui_screenshots/
|   |-- dashboard.png
|   |-- departments.png
|   |-- companies.png
|   |-- student_explorer.png
|   |-- data_quality.png
|   |-- sql_console.png
|
|-- app.py
|-- streamlit_app.py
|-- generate_data.py
|-- cleaning.py
|-- placement_pipeline.py
|-- test_cleaning.py
|-- requirements.txt
|-- VALIDATION_NOTES.md
|-- VIVA_QA.md
|-- test_results.txt
|-- README.md
```

---

## Getting Started

### Prerequisites

- Python 3.10 or later
- Java 11, 17, or 21
- pip

### 1. Clone the Repository

```bash
git clone https://github.com/thanuja1906/placement-analytics-pyspark.git
cd placement-analytics-pyspark/placement_analytics
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Generate Synthetic Datasets

```bash
python generate_data.py
```

### 4. Run the PySpark Pipeline

```bash
python placement_pipeline.py
```

### 5. Launch the Streamlit Dashboard

```bash
streamlit run streamlit_app.py
```

Open the local URL displayed in the terminal, usually:

`http://localhost:8501`

### Alternative: Command-Line Application

```bash
python app.py
```

---

## Data Cleaning and Validation

The pipeline applies the following rules:

1. Trims strings and removes students without a valid student ID.
2. Normalizes department names and assigns `UNKNOWN` to blank departments.
3. Resolves duplicate student IDs by retaining the record with the highest CGPA.
4. Retains students with missing CGPA but flags them as ineligible.
5. Deduplicates assessment records and computes averages from available scores.
6. Identifies duplicate and orphan application records.
7. Separates invalid applications into a quarantine report.

---

## Analytics and Business Rules

| Metric | Definition |
|---|---|
| Eligible Student | CGPA >= 6.0 and backlogs <= 1 |
| Placed Student | Student with at least one Selected application |
| Placement Rate | Placed students / total students |
| Company Selection Rate | Selected applications / total applications |

The pipeline also produces department rankings, top-N company reports, monthly trends, student profiles, and data-quality summaries.

---

## Run Unit Tests

```bash
python -m unittest test_cleaning -v
```

The test suite validates reusable data-cleaning functions.

---

## Generated Outputs

- **CSV reports:** `output/csv/`
- **Enriched Parquet dataset:** `output/parquet/applications_enriched/`
- **Partitioning:** Department-wise Parquet partitions.
- **Validation notes:** `VALIDATION_NOTES.md`
- **Viva preparation:** `VIVA_QA.md`

---

## Learning Outcomes

- Building an end-to-end data engineering pipeline.
- Processing structured datasets using Apache Spark.
- Applying distributed joins, aggregations, and window functions.
- Writing analytical queries using Spark SQL.
- Designing interactive analytics dashboards.
- Validating data quality and testing transformation logic.
- Storing analytics outputs in CSV and partitioned Parquet formats.

---

## Author

**Thanuja Apuri**

- GitHub: [thanuja1906](https://github.com/thanuja1906)
- LinkedIn: [thanuja-apuri](https://www.linkedin.com/in/thanuja-apuri/)

---

*Placement and Recruitment Analytics - PySpark Data Engineering Project*
