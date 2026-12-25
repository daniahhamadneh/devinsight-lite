"""Command-line entry point: all printing happens here."""
import argparse
import sys

from loader import LoadError, load_records
from models import PRIORITIES, STATUSES
from repository import IssueRepository
from validator import validate_all


def print_issues(heading: str, issues: list) -> None:
    print(f"\n== {heading} ==")
    if not issues:
        print("No issues found.")
    for issue in issues:
        print(issue)


def print_summary(summary: dict) -> None:
    print("\n== Summary ==")
    print(f"Valid issues: {summary['total']}")
    print("By priority:  " + ", ".join(f"{p}={summary['by_priority'][p]}" for p in PRIORITIES))
    print("By status:    " + ", ".join(f"{s}={summary['by_status'][s]}" for s in STATUSES))
    print(f"High/critical not closed: {summary['urgent_open']}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="DevInsight AI Lite - issue processing utility")
    parser.add_argument("file", help="path to a JSON file of issue records")
    parser.add_argument("--search", help="keyword to look for in titles")
    parser.add_argument("--id", type=int, help="look up one issue by id")
    parser.add_argument("--sort", default="priority", choices=["priority", "id", "title", "status"])
    args = parser.parse_args(argv)

    try:
        records = load_records(args.file)
    except LoadError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    issues, errors = validate_all(records)
    repository = IssueRepository(issues)

    if errors:
        print("== Rejected records ==")
        for message in errors:
            print(message)

    if args.id is not None:
        found = repository.find_by_id(args.id)
        print_issues(f"Lookup id {args.id}", [found] if found else [])
    if args.search is not None:
        print_issues(f"Search '{args.search}'", repository.search(args.search))

    print_issues(f"Issues sorted by {args.sort}", repository.sort(args.sort))
    print_summary(repository.summary())
    return 0


if __name__ == "__main__":
    sys.exit(main())
