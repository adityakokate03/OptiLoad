import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from app.extensions import db


class TestAuth(unittest.TestCase):

    def setUp(self):
        os.environ["DATABASE_URL"] = "sqlite:///:memory:"
        self.app = create_app("development")
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.drop_all()

    def test_register_success(self):
        resp = self.client.post("/api/auth/register", json={
            "name": "Test User", "email": "test@example.com", "password": "secret123"
        })
        self.assertEqual(resp.status_code, 201)
        self.assertIn("user", resp.get_json())

    def test_register_duplicate_email_rejected(self):
        payload = {"name": "Test User", "email": "dup@example.com", "password": "secret123"}
        self.client.post("/api/auth/register", json=payload)
        resp = self.client.post("/api/auth/register", json=payload)
        self.assertEqual(resp.status_code, 400)

    def test_register_invalid_email_rejected(self):
        resp = self.client.post("/api/auth/register", json={
            "name": "Test", "email": "not-an-email", "password": "secret123"
        })
        self.assertEqual(resp.status_code, 400)

    def test_register_short_password_rejected(self):
        resp = self.client.post("/api/auth/register", json={
            "name": "Test", "email": "short@example.com", "password": "123"
        })
        self.assertEqual(resp.status_code, 400)

    def test_login_success(self):
        self.client.post("/api/auth/register", json={
            "name": "Login Test", "email": "login@example.com", "password": "secret123"
        })
        self.client.post("/api/auth/logout")
        resp = self.client.post("/api/auth/login", json={
            "email": "login@example.com", "password": "secret123"
        })
        self.assertEqual(resp.status_code, 200)

    def test_login_wrong_password_rejected(self):
        self.client.post("/api/auth/register", json={
            "name": "Login Test", "email": "login2@example.com", "password": "secret123"
        })
        resp = self.client.post("/api/auth/login", json={
            "email": "login2@example.com", "password": "wrongpass"
        })
        self.assertEqual(resp.status_code, 400)

    def test_me_requires_auth(self):
        resp = self.client.get("/api/auth/me")
        self.assertEqual(resp.status_code, 401)


if __name__ == "__main__":
    unittest.main()
