"""
Student Performance Analytics System - menu-driven application.
  python main.py                 (login: admin / admin123 on first run)
  python main.py --skip-login    (for demos)
  python main.py --db other.db
"""
import argparse
import getpass
import os
import sys

from analytics import (department_report, grade_distribution, needs_support, subject_stats,
                       summary, with_results)
from auth import DEFAULT_PASSWORD, DEFAULT_USER, AuthStore
from charts import grade_distribution_chart, subject_average_chart
from csv_io import export_csv, import_csv
from models import (SUBJECTS, Student, ValidationError, validate_department, validate_marks,
                    validate_name, validate_roll_no)
from repository import DuplicateRollNumber, StudentNotFound, StudentRepository

SHORT = {"Computer Science": "CS"}
MENU = """
============ STUDENT PERFORMANCE ANALYTICS ============
 1. Add student                 7. Subject-wise performance
 2. Update student              8. Students needing support
 3. Delete student             9. Save charts (PNG)
 4. Search student             10. Import students from CSV
 5. View all students          11. Export reports (CSV)
 6. Performance summary         0. Exit
=======================================================
"""


# ------------------------------------------------------------------ helpers
def ask(prompt, validator=None, allow_blank=False):
    """Prompt until valid. Type 'cancel' to abort (returns None)."""
    while True:
        try:
            raw = input(f"{prompt} (or 'cancel'): ")
        except EOFError:
            return None
        if raw.strip().lower() == "cancel":
            return None
        if allow_blank and raw.strip() == "":
            return ""
        if validator is None:
            return raw
        try:
            return validator(raw)
        except ValidationError as e:
            print(f"  ! {e}")


def show(df, with_extra=True):
    if df.empty:
        print("(no records)")
        return
    out = with_results(df)[["roll_no", "name", "department"] + SUBJECTS + ["total", "average", "grade", "result"]] \
        if with_extra else df
    print(out.rename(columns=SHORT).to_string(index=False))


def print_student(s):
    print(f"\n  {s.roll_no} | {s.name} | {s.department}")
    for subject, m in s.marks.items():
        flag = "  <-- below pass mark" if m < 40 else ""
        print(f"    {subject:<17}{m:>6.1f}{flag}")
    print(f"    Total {s.total} | Average {s.average} | Grade {s.grade} | Result {s.result}")
    if s.failed_subjects:
        print("    Failed:", ", ".join(s.failed_subjects))


# ------------------------------------------------------------------ actions
def add_student(repo):
    roll = ask("Roll number", validate_roll_no)
    if roll is None:
        return
    if repo.exists(roll):
        print(f"  ! Roll number {roll} already exists.")
        return
    name = ask("Name", validate_name)
    if name is None:
        return
    dept = ask("Department", validate_department)
    if dept is None:
        return
    marks = {}
    for s in SUBJECTS:
        m = ask(f"{s} marks (0-100)", lambda v, s=s: validate_marks(v, s))
        if m is None:
            return
        marks[s] = m
    try:
        student = Student(roll, name, dept, marks)
        repo.add(student)
    except (ValidationError, DuplicateRollNumber) as e:
        print(f"  ! {e}")
        return
    print("  Student added.")
    print_student(student)


def update_student(repo):
    roll = ask("Roll number to update", validate_roll_no)
    if roll is None:
        return
    try:
        current = repo.get(roll)
    except StudentNotFound as e:
        print(f"  ! {e}")
        return
    print_student(current)
    print("Press Enter to keep the current value.")
    name = ask(f"Name [{current.name}]", validate_name, allow_blank=True)
    if name is None:
        return
    dept = ask(f"Department [{current.department}]", validate_department, allow_blank=True)
    if dept is None:
        return
    marks = {}
    for s in SUBJECTS:
        m = ask(f"{s} [{current.marks[s]}]", lambda v, s=s: validate_marks(v, s), allow_blank=True)
        if m is None:
            return
        if m != "":
            marks[s] = m
    updated = repo.update(roll, name or None, dept or None, marks)
    print("  Student updated.")
    print_student(updated)


def delete_student(repo):
    roll = ask("Roll number to delete", validate_roll_no)
    if roll is None:
        return
    try:
        s = repo.get(roll)
    except StudentNotFound as e:
        print(f"  ! {e}")
        return
    if input(f"Delete {s.roll_no} - {s.name}? type 'yes' to confirm: ").strip().lower() == "yes":
        repo.delete(roll)
        print("  Student deleted.")
    else:
        print("  Cancelled.")


def search_student(repo):
    term = ask("Search by roll number, name or department")
    if term is None:
        return
    hits = repo.search(term)
    if not hits:
        print("  No matching student found.")
    for s in hits[:10]:
        print_student(s)
    if len(hits) > 10:
        print(f"  ... {len(hits) - 10} more match(es); refine your search.")


def performance_summary(df):
    s = summary(df)
    if s["students"] == 0:
        print("  No data yet - add or import students first.")
        return
    print(f"\n  Students: {s['students']}   Passed: {s['passed']}   Failed: {s['failed']}")
    print(f"  Pass percentage: {s['pass_percentage']}%   Class average: {s['class_average']}")
    print(f"  Topper : {s['topper']['name']} ({s['topper']['roll_no']}) - {s['topper']['average']}")
    print(f"  Lowest : {s['lowest']['name']} ({s['lowest']['roll_no']}) - {s['lowest']['average']}")
    print("\n  Grade distribution:")
    for g, n in grade_distribution(df).items():
        print(f"    {g:<3} {'#' * int(n)} {int(n)}")
    print("\n  Department-wise:")
    print(department_report(df).to_string(index=False))


def subject_performance(df):
    if df.empty:
        print("  No data yet.")
        return
    print(subject_stats(df).to_string(index=False))


def support_list(df):
    n = needs_support(df)
    if n.empty:
        print("  No students currently need academic support.")
        return
    print(f"  {len(n)} student(s) need support:\n")
    print(n[["roll_no", "name", "department", "average", "reason"]].to_string(index=False))


def save_charts(df):
    if df.empty:
        print("  No data to chart.")
        return
    os.makedirs("charts", exist_ok=True)
    grade_distribution_chart(df, "charts/grade_distribution.png")
    subject_average_chart(df, "charts/subject_averages.png")
    print("  Saved charts/grade_distribution.png and charts/subject_averages.png")


def import_students(repo):
    path = ask("CSV path (e.g. data/sample_students.csv)")
    if path is None:
        return
    print(import_csv(path.strip().strip('"'), repo))


def export_reports(df):
    if df.empty:
        print("  No data to export.")
        return
    print(" 1. All students with results   2. Department-wise report   3. Students needing support")
    choice = input("Choose: ").strip()
    if choice == "1":
        print("  Saved", export_csv(df, "exports/students_report.csv"))
    elif choice == "2":
        print("  Saved", export_csv(department_report(df), "exports/department_report.csv", include_results=False))
    elif choice == "3":
        print("  Saved", export_csv(needs_support(df).drop(columns=[]), "exports/needs_support.csv", include_results=False))
    else:
        print("  Invalid choice.")


# ------------------------------------------------------------------ login + loop
def login(auth):
    print(f"Faculty login (first run: {DEFAULT_USER} / {DEFAULT_PASSWORD})")
    for _ in range(3):
        user = input("Username: ")
        pwd = getpass.getpass("Password: ")
        if auth.verify(user, pwd):
            print(f"Welcome, {user.strip().lower()}.")
            return True
        print("Invalid username or password.")
    return False


def run(repo):
    while True:
        print(MENU)
        try:
            choice = input("Choose an option: ").strip()
        except EOFError:
            break
        if choice == "0":
            print("Goodbye.")
            break
        actions = {"1": lambda: add_student(repo), "2": lambda: update_student(repo),
                   "3": lambda: delete_student(repo), "4": lambda: search_student(repo),
                   "5": lambda: show(repo.to_dataframe()), "6": lambda: performance_summary(repo.to_dataframe()),
                   "7": lambda: subject_performance(repo.to_dataframe()), "8": lambda: support_list(repo.to_dataframe()),
                   "9": lambda: save_charts(repo.to_dataframe()), "10": lambda: import_students(repo),
                   "11": lambda: export_reports(repo.to_dataframe())}
        if choice in actions:
            actions[choice]()
        else:
            print("Invalid choice. Please enter a number from the menu.")


def main():
    ap = argparse.ArgumentParser(description="Student Performance Analytics System")
    ap.add_argument("--db", default="students.db")
    ap.add_argument("--skip-login", action="store_true")
    args = ap.parse_args()
    repo = StudentRepository(args.db)
    if not args.skip_login and not login(AuthStore(args.db)):
        print("Too many failed attempts.")
        sys.exit(1)
    run(repo)


if __name__ == "__main__":
    main()
