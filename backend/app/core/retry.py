import time
from app.db import repository


def run_with_retry(handler, step, run_id=None):
    max_attempts = step.get("max_attempts", 3)
    wait_seconds = 2
    last_error = ""

    for attempt in range(1, max_attempts + 1):
        output = None
        error_text = None

        try:
            output = handler(step)
        except Exception as error:
            error_text = str(error)

        if error_text is None:
            if run_id is not None:
                repository.save_step_run(run_id, step["id"], "success", attempt, output=output)
            return True, output

        last_error = error_text
        if run_id is not None:
            repository.save_step_run(run_id, step["id"], "failed", attempt, error=error_text)
        print("  attempt", attempt, "of", max_attempts, "failed:", error_text)

        if attempt < max_attempts:
            print("  waiting", wait_seconds, "seconds before retrying")
            time.sleep(wait_seconds)
            wait_seconds = wait_seconds * 2

    return False, last_error