from app.steps.registry import STEP_TYPES
from app.core.context import fill_step
from app.core.retry import run_with_retry
from app.core.graph import topological_sort
from app.db import repository


def save_step(run_id, step_id, status, attempt, error=None):
    if run_id is not None:
        repository.save_step_run(run_id, step_id, status, attempt, error=error)


def finish_run(run_id, status, error=None):
    if run_id is not None:
        repository.set_run_status(run_id, status, error)


def run_workflow(workflow, trigger_data=None, run_id=None):
    print("Starting workflow:", workflow["name"])
    if run_id is not None:
        repository.set_run_status(run_id, "running")

    try:
        order = topological_sort(workflow["steps"])
    except Exception as error:
        print("  ERROR: invalid workflow:", error)
        finish_run(run_id, "failed", "invalid workflow: " + str(error))
        return "failed"

    steps_by_id = {}
    for step in workflow["steps"]:
        steps_by_id[step["id"]] = step

    results = {}
    if trigger_data is not None:
        results["trigger"] = trigger_data

    failed_steps = []
    skipped_steps = []
    errors = []

    for step_id in order:
        step = steps_by_id[step_id]
        step_type = step["type"]

        must_skip = False
        for parent in step.get("depends_on", []):
            if parent in failed_steps or parent in skipped_steps:
                must_skip = True

        if must_skip:
            print("Skipping step:", step_id, "(a step it depends on failed or was blocked)")
            skipped_steps.append(step_id)
            save_step(run_id, step_id, "skipped", 0)
            continue

        print("Running step:", step_id)

        if step_type not in STEP_TYPES:
            message = "unknown step type: " + step_type
            print("  ERROR:", message)
            failed_steps.append(step_id)
            errors.append("step " + step_id + ": " + message)
            save_step(run_id, step_id, "failed", 0, message)
            continue

        handler = STEP_TYPES[step_type]

        try:
            filled_step = fill_step(step, results)
        except Exception as error:
            message = "bad placeholder: " + str(error)
            print("  ERROR:", message)
            failed_steps.append(step_id)
            errors.append("step " + step_id + ": " + message)
            save_step(run_id, step_id, "failed", 0, message)
            continue

        ok, output = run_with_retry(handler, filled_step, run_id)

        if not ok:
            print("  ERROR: step", step_id, "failed after all attempts:", output)
            failed_steps.append(step_id)
            errors.append("step " + step_id + ": " + output)
            continue

        results[step_id] = output

        if "passed" in output and output["passed"] == False:
            print("  Condition not met, blocking the steps that depend on it")
            skipped_steps.append(step_id)

    if len(failed_steps) > 0:
        finish_run(run_id, "failed", "; ".join(errors))
        return "failed"
    if len(skipped_steps) > 0:
        finish_run(run_id, "stopped")
        return "stopped"
    finish_run(run_id, "success")
    return "success"


def execute_run(run_id):
    run = repository.get_run(run_id)
    if run is None:
        print("No run with id", run_id)
        return "failed"

    row = repository.get_workflow(run["workflow_id"])
    workflow = {"name": row["name"], "steps": row["definition"]["steps"]}

    try:
        return run_workflow(workflow, run["trigger_data"], run_id)
    except Exception as error:
        finish_run(run_id, "failed", "engine error: " + str(error))
        return "failed"