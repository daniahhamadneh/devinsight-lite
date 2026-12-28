# DevInsight AI Lite – Week 01: Python Issue-Processing Utility

**Student:** Daniah Hamadneh  – GitHub: daniahhamadneh (https://github.com/daniahhamadneh) 

**This week's work:** https://github.com/daniahhamadneh/devinsight-lite01

**Week 02:** [Requirements and design](docs/week02/README.md)

**Week 03:** [Backend and database](docs/week03.md)

## Week 04 Screenshots

### 1. Create
![Create](docs/screenshots/1-create.png)

### 2. Edit
![Edit](docs/screenshots/2-edit.png)

### 3. Status update
![Status](docs/screenshots/3-status.png)

### 4. Filter
![Filter](docs/screenshots/4-filter.png)

### 5. Error message
![Error](docs/screenshots/5_error.png)

### 6. Mobile view
![Mobile](docs/screenshots/6-mobile.png)

### 7. Empty state
![Empty state](docs/screenshots/7-empty.png)

Reads software issue records from JSON, validates them, searches and sorts them, and prints a summary.
All records are fictional.

## Requirements
Python 3.10 or newer. No external packages.

## Setup (Windows PowerShell)
python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
In VS Code: Ctrl+Shift+P > Python: Select Interpreter > .venv.


## Run
```powershell
python src/main.py sample_data/issues.json
python src/main.py sample_data/issues.json --search login --sort title
python src/main.py sample_data/issues.json --id 103
python src/main.py sample_data/invalid_issues.json
python src/main.py sample_data/empty.json
python src/main.py sample_data/broken.json
python -m unittest discover tests -v
```
Sample output is in [docs/sample_output.txt](docs/sample_output.txt).

## Validation rules
| Field | Rule |
|---|---|
| id | positive integer, unique |
| title | non-empty text |
| priority | low, medium, high, critical |
| status | open, in_progress, closed |

Invalid records are reported and skipped. For a repeated ID, the first valid record is kept.

## Structure
| File | Responsibility |
|---|---|
| src/models.py | `Issue` data class and allowed values |
| src/loader.py | reading the JSON file, file errors |
| src/validator.py | validation rules, duplicate detection |
| src/repository.py | `IssueRepository`: lookup, search, sort, summary |
| src/main.py | command-line arguments and printing |

Collections: a **dict** for ID lookup, a **set** for duplicate detection, **lists** for ordered results,
**tuples** for fixed allowed values and a **Counter** for the summary.

## Big-O complexity: sorting
`IssueRepository.sort` uses Python's `sorted()` (Timsort). For `n` issues it takes **O(n log n)** time in the
average and worst case, and O(n) on already ordered input. It needs O(n) extra space for the new list.
For priority, id and status, each comparison is constant time and the key is computed once per issue.

For comparison: `find_by_id` is O(1) on average (dictionary), while `search` is O(n) in the number of issues
because it checks every title (the cost of each check also depends on the title length).
