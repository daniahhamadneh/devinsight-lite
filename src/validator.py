"""Turns raw records into Issue objects and reports the invalid ones."""
from models import PRIORITIES, STATUSES, Issue


class ValidationError(ValueError):
    """Raised when a raw record breaks a validation rule."""


def _choice(record: dict, field: str, allowed: tuple) -> str:
    value = record.get(field)
    if not isinstance(value, str) or value.strip().lower() not in allowed:
        raise ValidationError(f"invalid {field} {value!r} (allowed: {', '.join(allowed)})")
    return value.strip().lower()


def validate_record(record) -> Issue:
    if not isinstance(record, dict):
        raise ValidationError("record must be a JSON object")

    issue_id = record.get("id")
    # bool is a subclass of int, so it is rejected explicitly
    if not isinstance(issue_id, int) or isinstance(issue_id, bool) or issue_id <= 0:
        raise ValidationError(f"id must be a positive integer, got {issue_id!r}")

    title = record.get("title")
    if not isinstance(title, str) or not title.strip():
        raise ValidationError("title is missing or empty")

    return Issue(
        id=issue_id,
        title=title.strip(),
        priority=_choice(record, "priority", PRIORITIES),
        status=_choice(record, "status", STATUSES),
    )


def validate_all(records: list) -> tuple[list[Issue], list[str]]:
    """Return (valid issues, error messages). One bad record does not stop the rest."""
    issues, errors, seen_ids = [], [], set()
    for number, record in enumerate(records, start=1):
        try:
            issue = validate_record(record)
            if issue.id in seen_ids:
                raise ValidationError(f"repeated id {issue.id}")
        except ValidationError as error:
            errors.append(f"Record {number}: {error}")
        else:
            seen_ids.add(issue.id)
            issues.append(issue)
    return issues, errors
