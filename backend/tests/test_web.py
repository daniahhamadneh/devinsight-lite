import unittest

import test_api  # sets up the isolated database first
from app.database import Base, engine
from app.main import app
from fastapi.testclient import TestClient


class WebTests(unittest.TestCase):
    def test_workflow(self):
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
        web = TestClient(app)
        bad = web.post("/new", data={"username": "rana", "title": " "})
        self.assertEqual(bad.status_code, 422)
        self.assertIn("Issue created", web.post("/new", data={"username": "rana", "title": "Login bug"}).text)
        edited = web.post("/view/1/edit", data={"title": "Login bug", "priority": "high", "new_developer": "sami"})
        self.assertIn("Changes saved", edited.text)
        self.assertIn("Status updated", web.post("/view/1/status", data={"status": "in_progress"}).text)
        self.assertIn("Login bug", web.get("/?q=login&status=in_progress&priority=high").text)
        self.assertIn("No issues found", web.get("/?q=zzz").text)
        self.assertEqual(web.get("/view/99").status_code, 404)
