"""Simple faculty login (salted PBKDF2 password hashes stored in SQLite)."""
import hashlib
import hmac
import os
import sqlite3

DEFAULT_USER, DEFAULT_PASSWORD = "admin", "admin123"


def _hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 120_000)


class AuthStore:
    def __init__(self, db_path="students.db"):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        with self.conn:
            self.conn.execute("CREATE TABLE IF NOT EXISTS faculty (username TEXT PRIMARY KEY, salt BLOB, pwd BLOB)")
        if self.conn.execute("SELECT COUNT(*) FROM faculty").fetchone()[0] == 0:
            self.create_user(DEFAULT_USER, DEFAULT_PASSWORD)

    def create_user(self, username, password):
        username = username.strip().lower()
        if not username or len(password) < 6:
            raise ValueError("Username is required and password must be at least 6 characters.")
        salt = os.urandom(16)
        try:
            with self.conn:
                self.conn.execute("INSERT INTO faculty VALUES (?, ?, ?)", (username, salt, _hash(password, salt)))
        except sqlite3.IntegrityError:
            raise ValueError(f"User '{username}' already exists.") from None

    def verify(self, username, password):
        row = self.conn.execute("SELECT salt, pwd FROM faculty WHERE username = ?",
                                (username.strip().lower(),)).fetchone()
        return row is not None and hmac.compare_digest(_hash(password, row[0]), row[1])
