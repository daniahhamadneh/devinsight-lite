import os
import tempfile
import unittest
from pathlib import Path

folder = tempfile.mkdtemp()  # isolated database, set before the app is imported
os.environ["DATABASE_URL"] = f"sqlite:///{Path(folder, 'test.db').as_posix()}"

from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app


class ApiTests(unittest.TestCase):
    def setUp(self):
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
        self.client = TestClient(app)
        self.client.post("/users", json={"username": "rana", "role": "reporter"})
        self.client.post("/issues", json={"reporter_id": 1, "title": "Bug"})

    def test_crud(self):
        self.assertEqual(self.client.get("/issues/1").json()["status"], "open")
        self.client.patch("/issues/1", json={"priority": "high"})
        self.assertEqual(self.client.get("/issues/1").json()["priority"], "high")
        self.assertEqual(self.client.delete("/issues/1").status_code, 204)
        self.assertEqual(self.client.get("/issues/1").status_code, 404)

    def test_invalid_requests(self):
        for body in ({"reporter_id": 1, "title": " "}, {"reporter_id": 99, "title": "x"},
                     {"reporter_id": 1, "title": "x", "status": "closed"}):
            self.assertEqual(self.client.post("/issues", json=body).status_code, 422, body)
        self.assertEqual(len(self.client.get("/issues").json()), 1)

    def test_rules(self):
        self.assertEqual(self.client.patch("/issues/1", json={"status": "closed"}).status_code, 409)
        self.assertEqual(self.client.patch("/issues/1", json={"assignee_id": 1}).status_code, 422)
        self.assertEqual(self.client.patch("/issues/1", json={"title": None}).status_code, 422)
        duplicate = {"username": "rana", "role": "reporter"}
        self.assertEqual(self.client.post("/users", json=duplicate).status_code, 409)


if __name__ == "__main__":
    unittest.main()
