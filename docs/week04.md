# Week 04 – Full-Stack Web Application

Server-rendered pages (Jinja2 + Bootstrap) on the Week 03 backend and database.

## Run (Windows PowerShell)
```powershell
.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt
python -m uvicorn app.main:app --app-dir backend
```
Open http://127.0.0.1:8000 (Bootstrap loads from a CDN, so styling needs internet).

## Pages
- `/` issue list with search, status and priority filters
- `/new` create form
- `/view/{id}` details, edit form and status buttons

Choices: plain HTML forms instead of fetch; the server validates every request and reuses the API rules.

## Limitations
No login or CSRF protection yet, so run it locally only.

## Screenshots
![Create](screenshots/1-create.png)
![Edit](screenshots/2-edit.png)
![Status](screenshots/3-status.png)
![Filter](screenshots/4-filter.png)
![Error](screenshots/5-error.png)
![Mobile](screenshots/6-mobile.png)
