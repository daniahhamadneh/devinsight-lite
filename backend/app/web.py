"""Browser pages. Validation and business rules are shared with the API in main.py."""
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError
from sqlalchemy import select

from . import models, schemas
from .main import DB, TRANSITIONS, IssueId, create_issue, create_user, update_issue

router = APIRouter(include_in_schema=False)
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")
PRIORITIES = ["low", "medium", "high", "critical"]
STATUSES = ["open", "in_progress", "closed"]


def page(request, name, status_code=200, **context):
    context.update(priorities=PRIORITIES, statuses=STATUSES)
    return templates.TemplateResponse(request, name, context, status_code=status_code)


def explain(error) -> str:
    if isinstance(error, HTTPException):
        return str(error.detail)
    return "; ".join(f"{e['loc'][-1] if e['loc'] else 'form'}: {e['msg']}" for e in error.errors())


def back(issue_id, message):
    return RedirectResponse(f"/view/{issue_id}?message={message}", status_code=303)


def users_by_id(session):
    return {u.id: u for u in session.scalars(select(models.User))}


def get_or_add(session, username, role):
    user = session.scalar(select(models.User).where(models.User.username == username.strip()))
    return user or create_user(schemas.UserCreate(username=username, role=role), session)


@router.get("/")
def home(request: Request, session: DB, q: str = "", status: str = "", priority: str = ""):
    query = select(models.Issue).order_by(models.Issue.id.desc())
    if q.strip():
        query = query.where(models.Issue.title.icontains(q.strip(), autoescape=True))
    if status:
        query = query.where(models.Issue.status == status)
    if priority:
        query = query.where(models.Issue.priority == priority)
    return page(request, "list.html", issues=session.scalars(query).all(),
                q=q, status=status, priority=priority)


@router.get("/new")
def new_form(request: Request):
    return page(request, "new.html", form={})


@router.post("/new")
async def new_issue(request: Request, session: DB):
    form = dict(await request.form())
    try:
        # validate the issue first, so an invalid form does not leave a new user behind
        schemas.IssueCreate(reporter_id=1, title=form.get("title"), description=form.get("description", ""))
        reporter = get_or_add(session, form.get("username", ""), "reporter")
        issue = create_issue(schemas.IssueCreate(
            reporter_id=reporter.id, title=form["title"], description=form.get("description", "")), session)
    except (ValidationError, HTTPException) as error:
        return page(request, "new.html", 422, form=form, error=explain(error))
    return back(issue.id, "Issue created")


def detail(request, session, issue_id, error=None, message=None, status_code=200):
    issue = session.get(models.Issue, issue_id)
    if issue is None:
        return page(request, "base.html", 404, error="Issue not found")
    return page(request, "detail.html", status_code, issue=issue, users=users_by_id(session),
                next_statuses=sorted(TRANSITIONS[issue.status]), error=error, message=message)


@router.get("/view/{issue_id}")
def view(request: Request, issue_id: IssueId, session: DB, message: str = ""):
    allowed = {"Issue created", "Changes saved", "Status updated"}  # never echo other text
    return detail(request, session, issue_id, message=message if message in allowed else None)


@router.post("/view/{issue_id}/edit")
async def edit(request: Request, issue_id: IssueId, session: DB):
    form = dict(await request.form())
    try:
        assignee = form.get("assignee_id") or None
        if form.get("new_developer", "").strip():
            user = get_or_add(session, form["new_developer"], "developer")
            assignee = user.id
        update_issue(issue_id, schemas.IssueUpdate(
            title=form.get("title"), description=form.get("description", ""),
            priority=form.get("priority"), assignee_id=assignee), session)
    except (ValidationError, HTTPException) as error:
        return detail(request, session, issue_id, error=explain(error), status_code=422)
    return back(issue_id, "Changes saved")


@router.post("/view/{issue_id}/status")
async def change_status(request: Request, issue_id: IssueId, session: DB):
    form = dict(await request.form())
    try:
        update_issue(issue_id, schemas.IssueUpdate(status=form.get("status")), session)
    except (ValidationError, HTTPException) as error:
        return detail(request, session, issue_id, error=explain(error), status_code=409)
    return back(issue_id, "Status updated")
