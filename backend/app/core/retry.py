import time

def run_with_retry(handler, step):
    max_attempts = step.get("max_attempts", 3)
    wait_seconds = 2
    last_error = ""

    for attempt in range(1, max_attempts + 1):
        try:
            output = handler(step)
            return True, output
        except Exception as error:
            last_error = str(error)
            print("  attempt", attempt, "of", max_attempts, "failed:", last_error)

            if attempt < max_attempts:
                print("  waiting", wait_seconds, "seconds before retrying")
                time.sleep(wait_seconds)
                wait_seconds = wait_seconds * 2

    return False, last_error
