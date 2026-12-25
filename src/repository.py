"""Search, sort and summarise a collection of valid issues."""
from collections import Counter

from models import PRIORITIES, Issue

PRIORITY_RANK = {name: rank for rank, name in enumerate(PRIORITIES)}


class IssueRepository:
    def __init__(self, issues: list[Issue]):
        self._by_id = {issue.id: issue for issue in issues}

    def all(self) -> list[Issue]:
        return list(self._by_id.values())

    def find_by_id(self, issue_id: int) -> Issue | None:
        return self._by_id.get(issue_id)

    def search(self, keyword: str) -> list[Issue]:
        keyword = keyword.strip().lower()
        return [issue for issue in self.all() if keyword in issue.title.lower()]

    def sort(self, key: str = "priority") -> list[Issue]:
        keys = {
            # most urgent first, then by id
            "priority": lambda i: (-PRIORITY_RANK[i.priority], i.id),
            "id": lambda i: i.id,
            "title": lambda i: i.title.lower(),
            "status": lambda i: (i.status, i.id),
        }
        if key not in keys:
            raise ValueError(f"unknown sort key: {key}")
        return sorted(self.all(), key=keys[key])

    def summary(self) -> dict:
        issues = self.all()
        return {
            "total": len(issues),
            "by_priority": Counter(i.priority for i in issues),
            "by_status": Counter(i.status for i in issues),
            "urgent_open": sum(
                i.priority in ("high", "critical") and i.status != "closed" for i in issues
            ),
        }
