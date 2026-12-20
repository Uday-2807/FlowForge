from app.db.database import create_tables
from app.db import repository
from app.core.executor import execute_run

create_tables()


def show(run_id):
    run = repository.get_run(run_id)
    print("Run status in DB:", run["status"])
    print("  started:", run["started_at"] is not None, "| finished:", run["finished_at"] is not None)
    print("  error:", run["error"])
    print("Step runs:")
    for s in repository.get_step_runs(run_id):
        print("  ", s["step_id"], "attempt", s["attempt"], s["status"], s["error"])


good = {
    "steps": [
        {"id": "fetch", "type": "http", "url": "https://example.com"},
        {"id": "wobbly", "type": "flaky", "succeed_on": 2, "depends_on": ["fetch"]},
        {"id": "report", "type": "log", "depends_on": ["fetch", "wobbly"],
         "message": "Status {{fetch.status}}, wobbly needed {{wobbly.attempts_needed}} attempts, hi {{trigger.name}}"},
    ]
}
workflow_id = repository.save_workflow("DB demo", good)
run_id = repository.create_run(workflow_id, {"name": "bro"})
print("Status before:", repository.get_run(run_id)["status"])
print("Result:", execute_run(run_id))
show(run_id)

print()

bad = {
    "steps": [
        {"id": "broken", "type": "flaky", "succeed_on": 99, "max_attempts": 2},
        {"id": "after", "type": "log", "message": "never", "depends_on": ["broken"]},
    ]
}
workflow_id = repository.save_workflow("DB failure demo", bad)
run_id = repository.create_run(workflow_id)
print("Result:", execute_run(run_id))
show(run_id)
