from app.core.executor import run_workflow

out_of_order = {
    "name": "Written out of order",
    "steps": [
        {"id": "send", "type": "log", "message": "Got: {{a.message}} and {{b.message}}", "depends_on": ["a", "b"]},
        {"id": "b", "type": "log", "message": "B is done"},
        {"id": "a", "type": "log", "message": "A is done"},
    ],
}

loop = {
    "name": "Loop",
    "steps": [
        {"id": "x", "type": "log", "message": "x", "depends_on": ["y"]},
        {"id": "y", "type": "log", "message": "y", "depends_on": ["x"]},
    ],
}

ghost = {
    "name": "Unknown dependency",
    "steps": [
        {"id": "a", "type": "log", "message": "a", "depends_on": ["ghost"]},
    ],
}

branches = {
    "name": "Failure only hurts its own branch",
    "steps": [
        {"id": "bad", "type": "flaky", "succeed_on": 99, "max_attempts": 1},
        {"id": "after_bad", "type": "log", "message": "YOU SHOULD NEVER SEE THIS", "depends_on": ["bad"]},
        {"id": "independent", "type": "log", "message": "I still run!"},
    ],
}

print("Result:", run_workflow(out_of_order))
print()
print("Result:", run_workflow(loop))
print()
print("Result:", run_workflow(ghost))
print()
print("Result:", run_workflow(branches))