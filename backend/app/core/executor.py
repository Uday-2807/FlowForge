from app.steps.registry import STEP_TYPES
from app.core.context import fill_step
from app.core.retry import run_with_retry
from app.core.graph import topological_sort

def run_workflow(workflow, trigger_data=None):
    print("Starting workflow:", workflow["name"])

    try:
        order = topological_sort(workflow["steps"])
    except Exception as error:
        print("  ERROR: invalid workflow:", error)
        return "failed"

    steps_by_id = {}
    for step in workflow["steps"]:
        steps_by_id[step["id"]] = step

    results = {}
    if trigger_data is not None:
        results["trigger"] = trigger_data
    failed_steps = []
    skipped_steps = []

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
            continue

        if step_type not in STEP_TYPES:
            print("Running step:", step_id)
            print("  ERROR: unknown step type:", step_type)
            failed_steps.append(step_id)
            continue

        print("Running step:", step_id)
        handler = STEP_TYPES[step_type]

        try:
            filled_step = fill_step(step, results)
        except Exception as error:
            print("  ERROR: step", step_id, "has a bad placeholder:", error)
            failed_steps.append(step_id)
            continue

        ok, output = run_with_retry(handler, filled_step)

        if not ok:
            print("  ERROR: step", step_id, "failed after all attempts:", output)
            failed_steps.append(step_id)
            continue

        results[step_id] = output

        if "passed" in output and output["passed"] == False:
            print("  Condition not met, blocking the steps that depend on it")
            skipped_steps.append(step_id)

    if len(failed_steps) > 0:
        return "failed"
    if len(skipped_steps) > 0:
        return "stopped"
    return "success"