# DevInsight AI Lite – Software Requirements Specification

## 1. Purpose and scope
A small web system for reporting, reviewing and resolving software issues. It extends the Week 01
Python utility and reuses its validation rules. A model only *suggests* a priority; a person decides.

Out of scope: email notifications, file attachments, multiple organisations.

## 2. Users
| Role | Can do |
|---|---|
| Reporter | submit issues, view and comment on own issues |
| Developer | view all issues, comment, update the status of assigned issues |
| Maintainer | review issues, set priority, assign a developer, close and reopen |

## 3. Main journey
1. The reporter logs in and submits a title and description.
2. The system validates the input and saves the issue as `open`.
3. The model suggests a priority.
4. The maintainer accepts or changes the priority and assigns a developer.
5. The developer sets the issue to `in_progress` and adds comments.
6. The developer or maintainer sets it to `closed`. The maintainer may reopen it.

**Unsuccessful actions**
- Missing title: nothing is saved and an error names the field.
- Wrong password: access is refused with a general message.
- Action not allowed for the role: the request is rejected (HTTP 403).
- Model unavailable: the issue is still saved, with no suggestion.

## 4. Functional requirements
| ID | Requirement |
|---|---|
| FR-01 | A user can log in and log out. |
| FR-02 | A reporter can submit an issue with a title (1–120 characters) and a description (up to 2000). |
| FR-03 | The system rejects invalid input and names the invalid field. |
| FR-04 | Users can list issues they are allowed to see and open one by ID. |
| FR-05 | Users can search by title keyword, filter by status and sort by priority. |
| FR-06 | A maintainer can set the priority: low, medium, high, critical. |
| FR-07 | A maintainer can assign an issue to a developer. |
| FR-08 | Status changes follow: open → in_progress → closed, and closed → open (reopen). |
| FR-09 | Users who can see an issue can comment on it. |
| FR-10 | The system shows counts of issues by status and priority. |
| FR-11 | The system suggests a priority for a new issue; the maintainer can override it. |

## 5. Nonfunctional requirements
| ID | Quality | Measurable condition |
|---|---|---|
| NFR-01 | Performance | With 1,000 issues, the list and search respond within 2 seconds in 95% of requests. |
| NFR-02 | Security | Passwords are stored only as salted hashes. |
| NFR-03 | Authorisation | The backend checks the role on every protected request. |
| NFR-04 | Reliability | If the model does not answer within 3 seconds, the issue is saved without a suggestion. |
| NFR-05 | Usability | A new user can submit an issue in under 2 minutes without help. |
| NFR-06 | Maintainability | Validation, status rules and search have automated tests. |
| NFR-07 | Portability | The system runs on Windows with Python 3.10 or newer. |

## 6. Design decisions (planned, may change in later weeks)
- **Python backend (FastAPI):** reuses the Week 01 code.
- **SQLite:** one file, no server, enough for this project size.
- **Model behind the backend:** the browser never calls it, and it can be replaced or switched off.
