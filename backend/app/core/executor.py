from app.steps.registry import STEP_TYPES
from app.core.context import fill_step
from app.core.retry import run_with_retry

def run_workflow(workflow):
    print("Starting workflow:", workflow["name"])
    results = {}

    for step in workflow["steps"]:
        step_id = step["id"]
        step_type = step["type"]

        if step_type not in STEP_TYPES:
            print("  ERROR: unknown step type:", step_type)
            return "failed"

        print("Running step:", step_id)
        handler = STEP_TYPES[step_type]

        try:
            filled_step = fill_step(step, results)
        except Exception as error:
            print("  ERROR: step", step_id, "has a bad placeholder:", error)
            return "failed"

        ok, output = run_with_retry(handler, filled_step)

        if not ok:
            print("  ERROR: step", step_id, "failed after all attempts:", output)
            return "failed"

        results[step_id] = output

        if "passed" in output and output["passed"] == False:
            print("  Condition not met, stopping workflow")
            return "stopped"

    print("Workflow finished!")
    return "success"