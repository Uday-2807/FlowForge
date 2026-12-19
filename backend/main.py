from app.core.executor import run_workflow

recovers = {
    "name": "Recovers after failures",
    "steps": [
        {"id": "f1", "type": "flaky", "succeed_on": 3},
        {"id": "b", "type": "log", "message": "Needed {{f1.attempts_needed}} attempts"},
    ],
}

gives_up = {
    "name": "Gives up",
    "steps": [
        {"id": "f2", "type": "flaky", "succeed_on": 99, "max_attempts": 2},
        {"id": "b", "type": "log", "message": "YOU SHOULD NEVER SEE THIS"},
    ],
}

typo = {
    "name": "Typo is not retried",
    "steps": [
        {"id": "a", "type": "log", "message": "Using {{zzz.status}}"},
    ],
}

print("Result:", run_workflow(recovers))
print()
print("Result:", run_workflow(gives_up))
print()
print("Result:", run_workflow(typo))