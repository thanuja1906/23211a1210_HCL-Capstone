"""SQLite storage for students and their marks."""
import sqlite3

import pandas as pd

from models import SUBJECTS, Student

COLUMNS = ["roll_no", "name", "department"] + SUBJECTS


class DuplicateRollNumber(Exception):
    pass


class StudentNotFound(Exception):
    pass


class StudentRepository:
    def __init__(self, db_path="students.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.execute("PRAGMA foreign_keys = ON")
        with self.conn:
            self.conn.execute("""CREATE TABLE IF NOT EXISTS students (
                roll_no TEXT PRIMARY KEY, name TEXT NOT NULL, department TEXT NOT NULL)""")
            self.conn.execute("""CREATE TABLE IF NOT EXISTS marks (
                roll_no TEXT NOT NULL, subject TEXT NOT NULL,
                marks REAL NOT NULL CHECK (marks BETWEEN 0 AND 100),
                PRIMARY KEY (roll_no, subject),
                FOREIGN KEY (roll_no) REFERENCES students(roll_no) ON DELETE CASCADE)""")

    # ---------------------------------------------------------------- create
    def add(self, student: Student):
        try:
            with self.conn:
                self.conn.execute("INSERT INTO students VALUES (?, ?, ?)",
                                  (student.roll_no, student.name, student.department))
                self.conn.executemany("INSERT INTO marks VALUES (?, ?, ?)",
                                      [(student.roll_no, s, m) for s, m in student.marks.items()])
        except sqlite3.IntegrityError:
            raise DuplicateRollNumber(f"Roll number {student.roll_no} already exists.") from None

    # ------------------------------------------------------------------ read
    def get(self, roll_no):
        row = self.conn.execute("SELECT roll_no, name, department FROM students WHERE roll_no = ?",
                                (str(roll_no).strip().upper(),)).fetchone()
        if row is None:
            raise StudentNotFound(f"No student with roll number {str(roll_no).strip().upper()}.")
        marks = dict(self.conn.execute("SELECT subject, marks FROM marks WHERE roll_no = ?", (row[0],)))
        return Student(row[0], row[1], row[2], marks)

    def exists(self, roll_no):
        return self.conn.execute("SELECT 1 FROM students WHERE roll_no = ?",
                                 (str(roll_no).strip().upper(),)).fetchone() is not None

    def all_students(self):
        marks = {}
        for roll, subject, value in self.conn.execute("SELECT roll_no, subject, marks FROM marks"):
            marks.setdefault(roll, {})[subject] = value
        rows = self.conn.execute("SELECT roll_no, name, department FROM students ORDER BY roll_no").fetchall()
        return [Student(r, n, d, marks.get(r, {})) for r, n, d in rows]

    def search(self, term):
        term = (term or "").strip().lower()
        if not term:
            return []
        like = f"%{term}%"
        rows = self.conn.execute(
            "SELECT roll_no FROM students WHERE lower(roll_no) LIKE ? OR lower(name) LIKE ? "
            "OR lower(department) LIKE ? ORDER BY roll_no", (like, like, like)).fetchall()
        return [self.get(r[0]) for r in rows]

    def count(self):
        return self.conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]

    def to_dataframe(self):
        rows = [s.to_row() for s in self.all_students()]
        return pd.DataFrame(rows, columns=COLUMNS)

    # ---------------------------------------------------------------- update
    def update(self, roll_no, name=None, department=None, marks=None):
        """Update any of name / department / some subject marks. Raises StudentNotFound."""
        current = self.get(roll_no)
        merged = Student(current.roll_no,
                         current.name if name is None else name,
                         current.department if department is None else department,
                         {**current.marks, **(marks or {})})      # re-validates everything
        with self.conn:
            self.conn.execute("UPDATE students SET name = ?, department = ? WHERE roll_no = ?",
                              (merged.name, merged.department, merged.roll_no))
            self.conn.executemany("UPDATE marks SET marks = ? WHERE roll_no = ? AND subject = ?",
                                  [(m, merged.roll_no, s) for s, m in merged.marks.items()])
        return merged

    # ---------------------------------------------------------------- delete
    def delete(self, roll_no):
        roll = str(roll_no).strip().upper()
        with self.conn:
            cur = self.conn.execute("DELETE FROM students WHERE roll_no = ?", (roll,))
        if cur.rowcount == 0:
            raise StudentNotFound(f"No student with roll number {roll}.")

    def close(self):
        self.conn.close()
