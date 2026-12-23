# FlowForge

A workflow automation engine, like a small Zapier or n8n, built from scratch. You describe a workflow as a list of steps, and FlowForge runs it for you: in the right order, with data passing between steps, automatic retries, and a full log of every attempt.

It can be started three ways: a **Run now** button, a **webhook** (another app calls a URL), or a **schedule**.

![Run detail page showing a step-by-step timeline with retries and a failed step](docs/run-detail.png)

## What it does

- **Dependency-aware execution.** Steps declare what they depend on, and FlowForge works out a valid order (topological sort), rejecting loops and unknown dependencies when the workflow is saved.
- **Data between steps.** Placeholders like `{{fetch.body.name}}` or `{{trigger.email}}` are filled from earlier step outputs or the webhook data.
- **Retries with exponential backoff.** A failing step retries (2s, 4s, 8s...) before it is marked failed. Mistakes that can never succeed, like a bad placeholder, are not retried.
- **Failure isolation.** If one step fails, only the steps that depend on it are skipped. Independent steps still run.
- **Complete run history.** Every attempt of every step is saved with its output or error, and shown as a timeline in the UI.
- **Three triggers:** manual, webhook (secret token URL) and interval schedules.
- **Real steps:** HTTP requests (GET, POST, headers, JSON body, parsed response) and email.

## Architecture

```mermaid
flowchart LR
    UI["React UI"] -->|"HTTP + JSON"| API["FastAPI API"]
    EXT["External apps"] -->|"POST /hooks/token"| API
    API -->|"writes pending runs"| DB[("PostgreSQL")]
    W["Worker"] -->|"claims runs, saves logs"| DB
    W -->|"creates runs for due schedules"| DB
    W --> STEPS["Step handlers: http, email, log, delay, condition"]
    STEPS --> OUT["External APIs and email provider"]
```

The API never runs a workflow. It only records a request, and a separate worker process does the work. That keeps the API fast, and nothing is lost if the worker is down, because pending runs wait safely in Postgres.

### Life of a run

```mermaid
sequenceDiagram
    participant C as Client
    participant A as API
    participant D as Postgres
    participant W as Worker
    C->>A: POST /hooks/{token}
    A->>D: insert run (pending)
    A-->>C: 202 Accepted
    W->>D: claim oldest pending run
    W->>W: sort steps, run each one with retries
    W->>D: save every attempt
    W->>D: mark run success, failed or stopped
    C->>A: GET /runs/{id}
    A-->>C: run with all step attempts
```

## Tech stack

| Part | Technology |
|---|---|
| API | Python, FastAPI |
| Database and job queue | PostgreSQL (the queue uses `FOR UPDATE SKIP LOCKED`) |
| Worker | Plain Python loop, separate process |
| Frontend | React (Vite), plain CSS |
| Email | Brevo HTTP API |
| Tests | pytest |

## Example workflow

```json
{
  "name": "Pickup requested",
  "steps": [
    {"id": "lookup", "type": "http", "method": "POST",
     "url": "https://example.com/api/pickups",
     "body": {"id": "{{trigger.pickup_id}}"}},
    {"id": "confirm", "type": "email", "depends_on": ["lookup"],
     "to": "{{trigger.email}}",
     "subject": "We got your request",
     "body": "Hi {{trigger.name}}, your pickup is booked."}
  ]
}
```

## Step types

| Type | What it does | Main fields |
|---|---|---|
| `log` | Prints a message | `message` |
| `delay` | Waits | `seconds` |
| `http` | Calls a URL, returns `status`, `size` and the parsed `body` | `url`, `method`, `headers`, `body` |
| `condition` | Stops the steps after it when false | `left`, `operator`, `right` |
| `email` | Sends an email through Brevo | `to`, `subject`, `body` |

Any step can also set `depends_on` (a list of step ids) and `max_attempts`.

## Running it locally

You need Python 3.10+, Node 20+ and PostgreSQL.

```bash
git clone https://github.com/Uday-2807/FlowForge.git
cd FlowForge

# 1. database
sudo -u postgres psql -c "CREATE USER flowforge WITH PASSWORD 'flowforge_dev';"
sudo -u postgres psql -c "CREATE DATABASE flowforge OWNER flowforge;"

# 2. backend setup
python3 -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt
cp backend/.env.example backend/.env      # then fill in your values
```

Then start three things, each in its own terminal (activate the venv in the first two):

```bash
cd backend && uvicorn app.main:app --reload        # API on port 8000
cd backend && python3 -m app.worker.worker         # worker
cd frontend && npm install && npm run dev          # UI on port 5173
```

Open http://localhost:5173. Interactive API docs are at http://127.0.0.1:8000/docs.

The email step needs a free Brevo account with a verified sender address. Everything else works without it.

## API overview

| Method | Path | What it does |
|---|---|---|
| POST | `/workflows` | Create a workflow (validated before saving) |
| GET | `/workflows`, `/workflows/{id}` | List or fetch workflows |
| POST | `/workflows/{id}/run` | Start a run now |
| POST | `/workflows/{id}/triggers` | Create a webhook token |
| POST | `/hooks/{token}` | Webhook: start a run with JSON data |
| GET | `/runs`, `/runs/{id}` | Run history, with every step attempt |
| POST, GET, DELETE | `/schedules` | Manage interval schedules |

Example webhook call:

```bash
curl -X POST http://127.0.0.1:8000/hooks/YOUR_TOKEN \
  -H "Content-Type: application/json" \
  -d '{"name": "Uday", "email": "me@example.com"}'
```

## Tests

```bash
cd backend
python3 -m pytest -v
```

The tests cover dependency ordering, loop detection, placeholder filling, workflow validation, and the executor (data passing, failure isolation, retries, the stopped status). They use fake steps, so they need no database and no internet.

## Project structure

```
backend/
  app/
    api/        HTTP routes (workflows, runs, webhooks, schedules)
    core/       engine logic: executor, graph, retry, context, validate
    steps/      step handlers and the registry that maps a type to a function
    db/         connection, tables, and every SQL query
    worker/     the loop that runs due schedules and pending runs
  tests/
frontend/
  src/          React pages: workflows, runs, run detail, schedules
```

## Design decisions

- **Postgres as the queue.** One less moving part than Redis, and `FOR UPDATE SKIP LOCKED` lets several workers claim jobs without ever taking the same one.
- **API and worker are separate processes.** Slow workflows never block requests.
- **Email over an HTTP API, not SMTP.** Many cloud hosts, including Render's free tier, block outbound SMTP ports.
- **Secrets stay in environment variables.** Workflow definitions are stored and returned by the API, so they must never contain keys.

## Known limitations

- No authentication or user accounts.
- Steps run one at a time, even when independent steps could run in parallel.
- If the worker is killed mid-run, that run stays in `running` and is not recovered.
- Webhook tokens are stored as plain text.
- Schedules are fixed intervals, not cron expressions.
- The API and database layers have no automated tests yet.

## Possible next steps

Authentication, parallel step execution, recovery of stuck runs, cron schedules, and a visual workflow builder.
