# Student Performance Analytics System (HCL Capstone Project 1)

A menu-driven application **and** a Streamlit interface that store student records, calculate subject-wise and
overall performance, and flag students who may need academic support.
Built with Python 3, OOP, SQLite, CSV, Pandas, Matplotlib and unittest. All sample data is synthetic.

## Quick start
```
pip install -r requirements.txt
python generate_sample.py            # optional: regenerates data/sample_students.csv (already included)

python main.py                       # menu application (login: admin / admin123)
python main.py --skip-login          # same, without login
streamlit run streamlit_app.py       # web interface (same login, same students.db)

python -m unittest -v                # 39 unit tests
```
Tip: in the menu choose **10** and enter `data/sample_students.csv` to load 40 sample students.
Change the default password by creating a new faculty user (`AuthStore.create_user`) - this is a learning project, not production security.

## Features (brief requirements -> where)
| Requirement | Implementation |
|---|---|
| `Student` class (roll no, name, department, marks) | `models.py` - validation in the constructor |
| Insert, update, search, display | `repository.py` (SQLite) + menu options 1-5 |
| Validate marks 0-100, handle missing/invalid input | `models.validate_marks`, re-prompt loops in `main.py` |
| Save to CSV and/or SQLite, read into Pandas | SQLite `students.db`; `to_dataframe()`; `csv_io.py` |
| Total, average, grade, pass %, subject-wise performance | `analytics.py` |
| Chart: grade distribution / subject averages | `charts.py` (Matplotlib) |
| Optional: faculty login | `auth.py` (salted PBKDF2 hashes) |
| Optional: department-wise report export | menu option 11 / Streamlit Import & Export |

## Rules used
- Subjects: Maths, Physics, Chemistry, English, Computer Science (edit `SUBJECTS` in `models.py`).
- **Pass mark = 40 in every subject.** A student with any subject below 40 has result **Fail**.
- Average = total / number of subjects. Grades: A+ >= 90, A >= 80, B >= 70, C >= 60, D >= 50, E >= 40, F < 40.
- **Pass percentage** = students with result Pass / all students x 100.
- **Needs support** = failed at least one subject **or** average below 50 (threshold adjustable in the web UI).

## Files
| File | Purpose |
|---|---|
| models.py | `Student` class, validators, grading |
| repository.py | SQLite storage (add, get, update, delete, search, DataFrame) |
| analytics.py | Pandas calculations |
| csv_io.py | CSV import with row-level error report, CSV export |
| charts.py | Matplotlib charts |
| auth.py | Faculty login |
| main.py | Menu-driven application |
| streamlit_app.py | Web interface |
| test_*.py | Unit tests (39) |
| data/sample_students.csv | 40 synthetic students |
| screenshots/ | Menu app, web UI, charts and test output |

## Test cases from the brief
| Case | Test |
|---|---|
| Duplicate roll number | `test_repository.test_duplicate_roll_number_rejected` (+ case-insensitive, CSV duplicate row) |
| Blank name | `test_student.test_blank_name_rejected` |
| Marks outside 0-100 | `test_student.test_marks_outside_range_rejected`, boundaries 0 and 100 accepted |
| Student with a failed subject | `test_student.test_student_with_failed_subject`, pass-mark boundary 40 / 39.99 |
| Empty input file | `test_csv_io.test_empty_file`, whitespace-only, header-only, missing file, missing columns |
Also covered: non-numeric/missing marks, update of a non-existent student, failed update changes nothing,
empty database analytics, login checks.

## Design notes
- Two tables: `students` and `marks` (one row per subject, `CHECK (marks BETWEEN 0 AND 100)`), so the database itself also refuses bad marks.
- Validation lives in one place (`models.py`) and is reused by the menu, CSV import and the web forms.
- CSV import never stops at the first bad row: good rows are saved, bad rows are listed with their line number.
- Not implemented (optional in the brief): comparing two semesters.
