import time
from app.db.database import create_tables
from app.db import repository
from app.core.executor import execute_run


def start_worker():
    print("Worker started, waiting for pending runs...")
    try:
        while True:
            created = repository.create_runs_for_due_schedules()
            if created > 0:
                print("Scheduler created", created, "run(s)")

            run_id = repository.claim_pending_run()
            if run_id is None:
                time.sleep(1)
            else:
                print("Worker picked up run", run_id)
                result = execute_run(run_id)
                print("Run", run_id, "finished with result:", result)
    except KeyboardInterrupt:
        print("Worker stopped")


if __name__ == "__main__":
    create_tables()
    start_worker()