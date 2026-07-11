import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from app.extensions import db


class TestContainersAndOptimization(unittest.TestCase):

    def setUp(self):
        os.environ["DATABASE_URL"] = "sqlite:///:memory:"
        self.app = create_app("development")
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

        self.client.post("/api/auth/register", json={
            "name": "Container Tester", "email": "containers@example.com", "password": "secret123"
        })

    def tearDown(self):
        with self.app.app_context():
            db.drop_all()

    def _create_container(self, **overrides):
        payload = {
            "name": "Test Container",
            "length_cm": 100,
            "width_cm": 100,
            "height_cm": 100,
            "max_weight_kg": 1000,
        }
        payload.update(overrides)
        resp = self.client.post("/api/containers", json=payload)
        return resp

    def test_create_container(self):
        resp = self._create_container()
        self.assertEqual(resp.status_code, 201)
        self.assertEqual(resp.get_json()["container"]["name"], "Test Container")

    def test_create_container_requires_positive_dimensions(self):
        resp = self._create_container(length_cm=-5)
        self.assertEqual(resp.status_code, 400)

    def test_list_containers_scoped_to_user(self):
        self._create_container()
        resp = self.client.get("/api/containers")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.get_json()["containers"]), 1)

    def test_delete_container(self):
        create_resp = self._create_container()
        cid = create_resp.get_json()["container"]["id"]
        del_resp = self.client.delete(f"/api/containers/{cid}")
        self.assertEqual(del_resp.status_code, 200)
        get_resp = self.client.get(f"/api/containers/{cid}")
        self.assertEqual(get_resp.status_code, 404)

    def test_add_carton_and_run_optimization(self):
        cid = self._create_container(length_cm=200, width_cm=200, height_cm=200, max_weight_kg=5000)\
            .get_json()["container"]["id"]

        carton_resp = self.client.post(f"/api/containers/{cid}/cartons", json={
            "label": "Box A", "length_cm": 50, "width_cm": 40, "height_cm": 30,
            "weight_kg": 10, "quantity": 5,
        })
        self.assertEqual(carton_resp.status_code, 201)

        opt_resp = self.client.post(f"/api/optimize/{cid}")
        self.assertEqual(opt_resp.status_code, 201)
        result = opt_resp.get_json()["result"]
        self.assertEqual(result["total_cartons_placed"], 5)
        self.assertGreater(result["utilization_percent"], 0)

    def test_optimize_without_cartons_rejected(self):
        cid = self._create_container().get_json()["container"]["id"]
        resp = self.client.post(f"/api/optimize/{cid}")
        self.assertEqual(resp.status_code, 400)

    def test_cannot_access_other_users_container(self):
        cid = self._create_container().get_json()["container"]["id"]
        self.client.post("/api/auth/logout")
        self.client.post("/api/auth/register", json={
            "name": "Other User", "email": "other@example.com", "password": "secret123"
        })
        resp = self.client.get(f"/api/containers/{cid}")
        self.assertEqual(resp.status_code, 404)

    def test_export_pdf_after_optimization(self):
        cid = self._create_container(length_cm=200, width_cm=200, height_cm=200, max_weight_kg=5000)\
            .get_json()["container"]["id"]
        self.client.post(f"/api/containers/{cid}/cartons", json={
            "label": "Box A", "length_cm": 50, "width_cm": 40, "height_cm": 30,
            "weight_kg": 10, "quantity": 3,
        })
        result_id = self.client.post(f"/api/optimize/{cid}").get_json()["result"]["id"]
        pdf_resp = self.client.get(f"/api/results/{result_id}/export/pdf")
        self.assertEqual(pdf_resp.status_code, 200)
        self.assertEqual(pdf_resp.mimetype, "application/pdf")


if __name__ == "__main__":
    unittest.main()
