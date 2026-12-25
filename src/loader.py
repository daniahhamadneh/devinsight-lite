"""File input, kept separate from processing."""
import json


class LoadError(Exception):
    """Raised when the input file cannot be used."""


def load_records(path: str) -> list:
    try:
        with open(path, encoding="utf-8-sig") as file:
            data = json.load(file)
    except FileNotFoundError:
        raise LoadError(f"file not found: {path}") from None
    except json.JSONDecodeError as error:
        raise LoadError(f"invalid JSON in {path} (line {error.lineno}): {error.msg}") from None
    except (OSError, UnicodeDecodeError) as error:
        raise LoadError(f"cannot read {path}: {error}") from None

    if not isinstance(data, list):
        raise LoadError("the file must contain a JSON list of records")
    return data
