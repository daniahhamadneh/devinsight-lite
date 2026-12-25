# User stories and prioritized backlog

Priority: **P1** = smallest complete workflow, **P2** = important, **P3** = later.

| ID | Pri | User story | Acceptance criteria (visible result) | Requirements | Planned feature |
|---|---|---|---|---|---|
| US-01 | P1 | As a user, I want to log in so that my actions are protected. | Correct details open the issue list; wrong details show an error and no data. | FR-01, NFR-02 | Authentication |
| US-02 | P1 | As a reporter, I want to submit an issue so that the team knows about a problem. | A valid form creates an `open` issue with an ID; an empty title shows an error and saves nothing. | FR-02, FR-03 | Issue form |
| US-03 | P1 | As a user, I want to view issues so that I can follow progress. | The list shows ID, title, priority and status; a reporter sees only own issues. | FR-04, NFR-03 | Issue list and details |
| US-04 | P1 | As a maintainer, I want to set priority and assign issues so that urgent work is handled first. | The new priority and developer appear on the issue; other roles are refused. | FR-06, FR-07, NFR-03 | Triage |
| US-05 | P1 | As a developer, I want to update status so that others know the progress. | open → in_progress → closed works; open → closed is refused. | FR-08 | Status workflow |
| US-06 | P2 | As a user, I want to search and sort issues so that I find them quickly. | Searching "login" shows only matching titles; sorting puts critical first. | FR-05, NFR-01 | Search and filter |
| US-07 | P2 | As a user, I want to comment so that details stay with the issue. | The comment appears with author and time; an empty comment is refused. | FR-09 | Comments |
| US-08 | P2 | As a maintainer, I want a summary so that I see the workload. | Counts by status and priority match the list. | FR-10 | Dashboard |
| US-09 | P3 | As a maintainer, I want a suggested priority so that review is faster. | A suggestion is shown and can be changed; with the model off, saving still works. | FR-11, NFR-04 | AI suggestion |

NFR-05, NFR-06 and NFR-07 apply to all stories and are checked in testing.

**Assignee:** daniahhamadneh (all items).
