import os
import tempfile
import unittest

from auth import DEFAULT_PASSWORD, DEFAULT_USER, AuthStore


class AuthTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.auth = AuthStore(os.path.join(self.dir.name, "t.db"))

    def tearDown(self):
        self.dir.cleanup()

    def test_default_user_can_login(self):
        self.assertTrue(self.auth.verify(DEFAULT_USER, DEFAULT_PASSWORD))
        self.assertTrue(self.auth.verify(" ADMIN ", DEFAULT_PASSWORD))

    def test_wrong_password_and_unknown_user(self):
        self.assertFalse(self.auth.verify(DEFAULT_USER, "wrong"))
        self.assertFalse(self.auth.verify("ghost", DEFAULT_PASSWORD))

    def test_new_user_and_duplicate(self):
        self.auth.create_user("faculty1", "secret123")
        self.assertTrue(self.auth.verify("faculty1", "secret123"))
        with self.assertRaises(ValueError):
            self.auth.create_user("faculty1", "secret123")
        with self.assertRaises(ValueError):
            self.auth.create_user("x", "123")


if __name__ == "__main__":
    unittest.main()
