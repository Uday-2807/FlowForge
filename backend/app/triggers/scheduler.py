import time
import threading
from app.core.executor import run_workflow
from app.saved_workflows import WORKFLOWS, SCHEDULES


def start_scheduler():
    last_run = {}
    for index in range(len(SCHEDULES)):
        last_run[index] = time.time()

    print("Scheduler started with", len(SCHEDULES), "schedule(s)")

    while True:
        now = time.time()
        for index in range(len(SCHEDULES)):
            schedule = SCHEDULES[index]
            if now - last_run[index] >= schedule["every_seconds"]:
                last_run[index] = now
                workflow = WORKFLOWS[schedule["workflow"]]
                print("Scheduler: starting", workflow["name"])
                thread = threading.Thread(target=run_workflow, args=(workflow,))
                thread.start()
        time.sleep(1)
