from app.db.database import create_tables
from app.db import repository

create_tables()

workflow_id = repository.save_workflow("Test workflow", {"steps": [{"id": "a", "type": "log", "message": "hi"}]})
print("Saved workflow with id:", workflow_id)

run_id = repository.create_run(workflow_id, {"name": "bro"})
print("Created run with id:", run_id)
print("Run right after creating:", repository.get_run(run_id)["status"])

repository.set_run_status(run_id, "running")
repository.save_step_run(run_id, "a", "failed", 1, error="simulated failure")
repository.save_step_run(run_id, "a", "success", 2, output={"message": "hi"})
repository.set_run_status(run_id, "success")

print("Run at the end:", repository.get_run(run_id)["status"])
print("Step runs:")
for step_run in repository.get_step_runs(run_id):
    print("  ", step_run["step_id"], "attempt", step_run["attempt"], step_run["status"], step_run["output"], step_run["error"])

print("All workflows:", repository.list_workflows())