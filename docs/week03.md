# Week 03 – Issue-Management Backend and Database

FastAPI + SQLAlchemy + SQLite. Developed for Windows, Python 3.10 or newer.

## Setup and run (PowerShell, from the project folder)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
python -m uvicorn app.main:app --app-dir backend --reload
```
Interactive documentation: http://127.0.0.1:8000/docs

**Database:** `backend/devinsight.db` and its tables are created at first start. To use another location,
set the `DATABASE_URL` environment variable. To reset, stop the server and delete the file.

## Endpoints
| Method and path | Purpose | Success | Errors |
|---|---|---|---|
| POST /users | create a user | 201 | 409, 422 |
| POST /issues | create an issue | 201 | 422 |
| GET /issues?status=&q= | list, filter, search titles | 200 | 422 |
| GET /issues/{id} | one issue | 200 | 404, 422 |
| PATCH /issues/{id} | update | 200 | 404, 409, 422 |
| DELETE /issues/{id} | delete issue and its comments | 204 | 404, 422 |

## Client and server fields
- A client sets `reporter_id`, `title`, `description` on create, and may update `title`, `description`,
  `priority`, `status`, `assignee_id`.
- The server controls `id`, `created_at`, `updated_at` and `suggested_priority`.
- New issues start as `open` with `medium` priority.
- Status changes: open → in_progress → closed → open.

## Examples and tests
```powershell
python backend/demo.py
cd backend; python -m unittest discover -s tests -v; cd ..
```
`demo.py` creates an issue, restarts the server, reads it back and writes the responses to
[week03_sample_responses.txt](week03_sample_responses.txt).

## Current limitation
Login and role permissions (FR-01, NFR-03) are **not implemented yet**. Until then `reporter_id` is sent by
the client and anyone who can reach the API can change data, so run it locally only.
