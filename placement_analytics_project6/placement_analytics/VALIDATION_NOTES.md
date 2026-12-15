# Validation Notes

## 1. Row counts: raw -> cleaned
| Dataset | Raw rows | Cleaned rows | What changed |
|---|---|---|---|
| students | 203 | 200 | 1 missing ID dropped, 2 duplicate IDs removed |
| assessments | 185 | 184 | 1 duplicate row removed |
| companies | 7 | 7 | none |
| applications | 298 | 294 | 2 duplicates removed, 1 unknown company and 1 unknown student quarantined |

Reconciliation: 298 raw - 2 duplicates - 1 unknown company - 1 unknown student = **294** joined applications (matches the pipeline output).

## 2. Data-quality issues deliberately planted and how they were handled
| Issue | Rows | Handling | Evidence |
|---|---|---|---|
| Student with no `student_id` | 1 | dropped | data_quality_report.csv |
| Department blank or spelt differently | 1 blank + many variants | standardised; blank -> `UNKNOWN` | department_summary.csv |
| Duplicate `student_id` | 2 | kept highest-CGPA row | data_quality_report.csv |
| Missing CGPA | 1 | kept, marked not eligible | eligible = false |
| Duplicate assessment row | 1 | dropped | data_quality_report.csv |
| Missing assessment score | 2 | average over available scores, flag column set | `missing_score_flag` |
| Duplicate application (same student + company) | 2 | earliest kept | data_quality_report.csv |
| Application to unknown company `C99` | 1 | quarantined | quarantined_applications.csv |
| Application from unknown student `S9999` | 1 | quarantined | quarantined_applications.csv |
| Student with no application | 50 | reported separately | students_not_applied.csv |

## 3. Cross-checks that should hold (all pass in the sample run)
- DataFrame-API department placement rates equal the Spark SQL department rates.
- Sum of `selected` across companies (50) equals the final `cumulative_selected` in the monthly trend (50).
- Placed students (45) is less than the number of selected applications (50) because some students received more than one offer (placed = distinct students).
- Total students 200 = sum of department totals (1 + 37 + 44 + 38 + 39 + 41).
- 150 students applied + 50 who did not = 200.

## 4. Unit tests
`python -m unittest test_cleaning -v` -> **10 tests, all passing** (department variants, unknown department, duplicate student, null CGPA, blank ID, average with missing scores, all-missing scores, duplicate applications, orphan split, empty input). See `screenshots/08_unit_tests.png`.

## 5. Known limitations
- Data is synthetic and random, so some students are selected by companies whose CGPA/backlog criteria they do not meet (counted in `applied_below_criteria`). Real data would normally not show this.
- A year-wise comparison is not possible with one graduation year, so a month-wise trend was built instead.
- Eligibility rule (CGPA >= 6.0, backlogs <= 1) is a configurable assumption, not a fixed institute policy.
