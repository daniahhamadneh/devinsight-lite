"""Issue record definition and the allowed values."""
from dataclasses import dataclass

PRIORITIES = ("low", "medium", "high", "critical")
STATUSES = ("open", "in_progress", "closed")


@dataclass(frozen=True)
class Issue:
    id: int
    title: str
    priority: str
    status: str

    def __str__(self) -> str:
        return f"#{self.id:<4} [{self.priority:<8}] [{self.status:<11}] {self.title}"
