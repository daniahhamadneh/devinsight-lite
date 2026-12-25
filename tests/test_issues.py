import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from loader import LoadError, load_records
from repository import IssueRepository
from validator import validate_all


def record(**changes):
    return {"id": 1, "title": "Bug", "priority": "low", "status": "open", **changes}


class IssueTests(unittest.TestCase):
    def test_empty_list(self):
        issues, errors = validate_all([])
        self.assertEqual((issues, errors), ([], []))
        self.assertEqual(IssueRepository(issues).summary()["total"], 0)

    def test_invalid_records_are_rejected(self):
        for bad in (record(title=" "), record(priority="urgent"), record(status=None),
                    record(id=True), record(id=-1), "text"):
            issues, errors = validate_all([bad])
            self.assertEqual((len(issues), len(errors)), (0, 1), bad)

    def test_repeated_id(self):
        issues, errors = validate_all([record(), record(title="Copy")])
        self.assertEqual(len(issues), 1)
        self.assertIn("repeated id", errors[0])

    def test_search_sort_and_lookup(self):
        issues, _ = validate_all([record(), record(id=2, title="Login crash", priority="critical")])
        repo = IssueRepository(issues)
        self.assertEqual([i.id for i in repo.search("LOGIN")], [2])
        self.assertEqual([i.id for i in repo.sort("priority")], [2, 1])
        self.assertIsNone(repo.find_by_id(99))

    def test_missing_file(self):
        with self.assertRaises(LoadError):
            load_records("no_such_file.json")


if __name__ == "__main__":
    unittest.main()
