"""API endpoints."""
import logging
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Path, Query
from fastapi.responses import HTMLResponse, JSONResponse
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from . import models, schemas
from .database import Base, engine, get_session

# FR-08: allowed status changes
TRANSITIONS = {"open": {"in_progress"}, "in_progress": {"closed"}, "closed": {"open"}}


@asynccontextmanager
async def lifespan(_app):
    Base.metadata.create_all(engine)  # creates missing tables only
    yield


app = FastAPI(title="DevInsight AI Lite API", version="0.3", lifespan=lifespan)
DB = Annotated[Session, Depends(get_session)]
IssueId = Annotated[int, Path(gt=0, le=2**63 - 1)]


@app.exception_handler(SQLAlchemyError)
def database_error(request, error):
    logging.error("Database error: %s", error)  # details stay in the server log
    if "text/html" in request.headers.get("accept", ""):
        return HTMLResponse("<h1>Server error</h1><p>Please try again.</p><a href='/'>Home</a>", 500)
    return JSONResponse(status_code=500, content={"detail": "database error"})


def find_issue(session: Session, issue_id: int) -> models.Issue:
    issue = session.get(models.Issue, issue_id)
    if issue is None:
        raise HTTPException(404, "issue not found")
    return issue


@app.post("/users", response_model=schemas.UserOut, status_code=201)
def create_user(data: schemas.UserCreate, session: DB):
    user = models.User(**data.model_dump())
    session.add(user)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(409, "username already exists") from None
    return user


@app.post("/issues", response_model=schemas.IssueOut, status_code=201)
def create_issue(data: schemas.IssueCreate, session: DB):
    if session.get(models.User, data.reporter_id) is None:
        raise HTTPException(422, "reporter_id does not match a user")
    issue = models.Issue(**data.model_dump())
    session.add(issue)
    session.commit()
    return issue


@app.get("/issues", response_model=list[schemas.IssueOut])
def list_issues(
    session: DB,
    status: schemas.Status | None = None,
    q: Annotated[str | None, Query(max_length=120)] = None,
):
    query = select(models.Issue).order_by(models.Issue.id)
    if status:
        query = query.where(models.Issue.status == status)
    if q:
        query = query.where(models.Issue.title.icontains(q, autoescape=True))
    return session.scalars(query).all()


@app.get("/issues/{issue_id}", response_model=schemas.IssueOut)
def get_issue(issue_id: IssueId, session: DB):
    return find_issue(session, issue_id)


@app.patch("/issues/{issue_id}", response_model=schemas.IssueOut)
def update_issue(issue_id: IssueId, data: schemas.IssueUpdate, session: DB):
    issue = find_issue(session, issue_id)
    changes = data.model_dump(exclude_unset=True)

    new_status = changes.get("status")
    if new_status and new_status != issue.status and new_status not in TRANSITIONS[issue.status]:
        raise HTTPException(409, f"cannot change status from {issue.status} to {new_status}")

    if changes.get("assignee_id") is not None:
        assignee = session.get(models.User, changes["assignee_id"])
        if assignee is None or assignee.role != "developer":
            raise HTTPException(422, "assignee_id must be an existing developer")

    for field, value in changes.items():
        setattr(issue, field, value)
    session.commit()
    return issue


@app.delete("/issues/{issue_id}", status_code=204)
def delete_issue(issue_id: IssueId, session: DB):
    session.delete(find_issue(session, issue_id))
    session.commit()


from .web import router  # noqa: E402  (web pages reuse the functions above)

app.include_router(router)
