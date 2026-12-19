from app.core.executor import run_workflow

happy = {
    "name": "Happy path",
    "steps": [
        {"id": "a", "type": "log", "message": "Checking a website"},
        {"id": "b", "type": "http", "url": "https://example.com"},
        {"id": "c", "type": "log", "message": "Website is up"},
    ],
}

blocked = {
    "name": "Condition blocks it",
    "steps": [
        {"id": "a", "type": "condition", "left": 5, "operator": ">", "right": 10},
        {"id": "b", "type": "log", "message": "YOU SHOULD NEVER SEE THIS"},
    ],
}

broken = {
    "name": "Broken website",
    "steps": [
        {"id": "a", "type": "http", "url": "http://localhost:9999"},
        {"id": "b", "type": "log", "message": "YOU SHOULD NEVER SEE THIS EITHER"},
    ],
}

print("Result:", run_workflow(happy))
print()
print("Result:", run_workflow(blocked))
print()
print("Result:", run_workflow(broken))