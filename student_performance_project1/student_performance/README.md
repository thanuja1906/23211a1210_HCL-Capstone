
# Student Performance Analytics System
### HCL Capstone Project 1

A Python-based student performance management and analytics system featuring both a menu-driven CLI application and an interactive Streamlit web interface.

The application manages student records, calculates subject-wise and overall academic performance, generates visual reports, imports and exports CSV files, and identifies students who may require academic support.

**Tech Stack:** Python 3 | OOP | SQLite | Pandas | Streamlit | Matplotlib | CSV | Unittest

All included student data is synthetic.

---

## Key Features

- **Student Management:** Add, update, delete, search and view student records.
- **Academic Analytics:** Calculate total marks, averages, grades and pass percentages.
- **Performance Visualization:** Generate grade distribution and subject-wise average charts.
- **Academic Support Identification:** Flag students who fail a subject or have an average below 50.
- **CSV Import & Export:** Import student records with row-level validation and export reports.
- **SQLite Database:** Persistent student and subject-mark storage.
- **Faculty Authentication:** Login system using salted PBKDF2 password hashes.
- **Dual Interface:** Access functionality through CLI or Streamlit.
- **Unit Testing:** 39 unit tests covering core functionality and edge cases.

---

## Application Screenshots

### 1. Web Application

**Login Page**

![Login Page](screenshots/ui_00_login.png)

**Dashboard**

![Dashboard](screenshots/ui_01_dashboard.png)

**Add New Student**

![Add Student](screenshots/ui_03_add.png)

**Students Needing Academic Support**

![Academic Support](screenshots/ui_05_needs.png)

### 2. Analytics & Visualizations

**Grade Distribution**

![Grade Distribution](screenshots/chart_grade_distribution.png)

**Subject-wise Average Performance**

![Subject Averages](screenshots/chart_subject_averages.png)

### 3. Command-Line Application

**Validation and Student Search**

![CLI Validation and Search](screenshots/cli_2_validation_and_search.png)

### 4. Unit Testing

**39 Tests Passing**

![Test Results](screenshots/tests_39_passing.png)

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3 | Application development |
| Object-Oriented Programming | Student models and validation |
| SQLite | Persistent database storage |
| Pandas | Data processing and analytics |
| Streamlit | Interactive web interface |
| Matplotlib | Data visualization |
| CSV | Data import and export |
| Unittest | Automated testing |

---

## Project Structure

```text
student_performance/
│
├── .streamlit/
│   └── config.toml
│
├── data/
│   └── sample_students.csv
│
├── screenshots/
│   ├── chart_grade_distribution.png
│   ├── chart_subject_averages.png
│   ├── cli_1_import_summary_support.png
│   ├── cli_2_validation_and_search.png
│   ├── tests_39_passing.png
│   ├── ui_00_login.png
│   ├── ui_01_dashboard.png
│   ├── ui_02_students.png
│   ├── ui_03_add.png
│   ├── ui_04_import.png
│   └── ui_05_needs.png
│
├── analytics.py
├── auth.py
├── charts.py
├── csv_io.py
├── generate_sample.py
├── main.py
├── models.py
├── repository.py
├── streamlit_app.py
├── students.db
├── requirements.txt
│
├── test_analytics.py
├── test_auth.py
├── test_csv_io.py
├── test_repository.py
├── test_student.py
└── test_results.txt
```

---

## Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/thanuja1906/Student-Performance-Analytics.git
cd Student-Performance-Analytics
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Generate sample dataset (optional)

```bash
python generate_sample.py
```

The project already includes a sample dataset containing 40 synthetic student records.

### 4. Run the CLI application

```bash
python main.py
```

To bypass login:

```bash
python main.py --skip-login
```

### 5. Run the Streamlit application

```bash
streamlit run streamlit_app.py
```

**Default login credentials**

| Username | Password |
|---|---|
| admin | admin123 |

---

## Academic Evaluation Rules

- Subjects: Maths, Physics, Chemistry, English and Computer Science.
- Marks must be between 0 and 100.
- Minimum passing mark: 40 in every subject.
- A student failing any subject receives an overall result of Fail.

### Grading System

| Average Marks | Grade |
|---|---|
| 90 and above | A+ |
| 80–89.99 | A |
| 70–79.99 | B |
| 60–69.99 | C |
| 50–59.99 | D |
| 40–49.99 | E |
| Below 40 | F |

**Academic Support Criteria:** Students who fail at least one subject or have an average below 50 are flagged for academic support.

---

## Database Design

The application uses SQLite with two main tables:

- `students`: Stores student information.
- `marks`: Stores individual subject marks associated with students.

Database constraints ensure that marks remain within the valid range of 0–100.

---

## Testing

The project includes **39 unit tests** implemented using Python's `unittest` framework.

Run all tests:

```bash
python -m unittest -v
```

Test coverage includes:

- Student creation and validation.
- Duplicate roll number rejection.
- Marks boundary validation.
- SQLite CRUD operations.
- CSV import and export.
- Invalid and missing CSV values.
- Academic analytics.
- Authentication checks.
- Empty database handling.

---

## Design Highlights

- Centralized validation reused across CLI, CSV imports and web forms.
- Database-level constraints for data integrity.
- CSV imports continue processing valid rows while reporting invalid rows.
- Pandas-based analytics for academic performance calculations.
- Shared SQLite database between CLI and Streamlit interfaces.

---

## Future Enhancements

- Semester-wise performance comparison.
- Additional academic analytics and reporting.
- Role-based access control.

---

## Author

**Thanuja Apuri**

- GitHub: [@thanuja1906](https://github.com/thanuja1906)
- LinkedIn: [Thanuja Apuri](https://www.linkedin.com/in/thanuja-apuri/)

---

*Developed as part of HCL Capstone Project 1.*
'@ | Set-Content README.md -Encoding UTF8
