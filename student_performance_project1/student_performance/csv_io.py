"""CSV import / export with row-by-row error reporting."""
import csv
import io
import os

from analytics import with_results
from models import SUBJECTS, ValidationError, Student
from repository import DuplicateRollNumber

BASE_COLUMNS = ["roll_no", "name", "department"]


def _key(text):
    return str(text).strip().lower().replace(" ", "_")


class ImportResult:
    def __init__(self):
        self.added = 0
        self.duplicates = 0
        self.errors = []

    def __str__(self):
        text = f"{self.added} student(s) imported, {self.duplicates} duplicate(s) skipped, {len(self.errors)} problem(s)."
        return text + ("\n  " + "\n  ".join(self.errors) if self.errors else "")


def import_csv(path, repo):
    result = ImportResult()
    if not os.path.isfile(path):
        result.errors.append(f"File not found: {path}")
        return result
    with open(path, newline="", encoding="utf-8-sig") as f:
        text = f.read()
    if not text.strip():
        result.errors.append("File is empty.")
        return result
    reader = csv.DictReader(io.StringIO(text))
    header = {_key(h): h for h in (reader.fieldnames or []) if h}
    needed = BASE_COLUMNS + [_key(s) for s in SUBJECTS]
    missing = [c for c in needed if c not in header]
    if missing:
        result.errors.append("Missing column(s): " + ", ".join(missing))
        return result
    seen_rows = 0
    for line_no, row in enumerate(reader, start=2):
        seen_rows += 1
        try:
            marks = {s: row.get(header[_key(s)]) for s in SUBJECTS}
            student = Student(row.get(header["roll_no"]), row.get(header["name"]),
                              row.get(header["department"]), marks)
            repo.add(student)
            result.added += 1
        except ValidationError as e:
            result.errors.append(f"Row {line_no}: {e}")
        except DuplicateRollNumber:
            result.duplicates += 1
            result.errors.append(f"Row {line_no}: duplicate roll number {str(row.get(header['roll_no'])).strip().upper()} skipped.")
    if seen_rows == 0:
        result.errors.append("File has a header but no data rows.")
    return result


def export_csv(df, path, include_results=True):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    out = with_results(df) if include_results else df
    out.to_csv(path, index=False)
    return path
