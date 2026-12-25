# Diagrams

## Use case view
```mermaid
flowchart LR
  R([Reporter])
  D([Developer])
  M([Maintainer])
  subgraph System[DevInsight AI Lite]
    L(Log in)
    S(Submit issue)
    V(View and search issues)
    C(Comment)
    U(Update status)
    T(Set priority and assign)
    B(View summary)
  end
  R --- L & S & V & C
  D --- L & V & C & U
  M --- L & V & C & U & T & B
```

## Entity-Relationship Diagram
```mermaid
erDiagram
  USER ||--o{ ISSUE : reports
  USER |o--o{ ISSUE : "is assigned"
  USER ||--o{ COMMENT : writes
  ISSUE ||--o{ COMMENT : has
  USER {
    int id PK
    string username UK
    string password_hash
    string role
  }
  ISSUE {
    int id PK
    int reporter_id FK
    int assignee_id FK "nullable"
    string title
    string description
    string priority
    string suggested_priority "nullable"
    string status
    datetime created_at
    datetime updated_at
  }
  COMMENT {
    int id PK
    int issue_id FK
    int author_id FK
    string body
    datetime created_at
  }
```
The suggestion is stored separately from `priority`, so the model never overwrites a human decision.

## System architecture
```mermaid
flowchart LR
  subgraph Client[Browser boundary]
    UI[Web pages]
  end
  subgraph Server[Backend boundary]
    API[API: login and role checks]
    SVC[Issue service: validation and status rules]
    AD[Model adapter]
  end
  subgraph Data[Database boundary]
    DB[(SQLite)]
  end
  subgraph AI[Model boundary]
    MODEL[Priority model]
  end
  UI -- "HTTP / JSON" --> API
  API --> SVC
  SVC -- SQL --> DB
  SVC --> AD
  AD -- "title and description, 3 s timeout" --> MODEL
  MODEL -- "suggested priority" --> AD
```
All rules are enforced in the backend, because browser checks can be bypassed.
