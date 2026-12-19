from app.core.executor import run_workflow

passing = {
    "name": "Data passing works",
    "steps": [
        {"id": "a", "type": "http", "url": "https://example.com"},
        {"id": "b", "type": "condition", "left": "{{a.status}}", "operator": "==", "right": 200},
        {"id": "c", "type": "log", "message": "Site returned {{a.status}}, page size {{a.size}} bytes"},
    ],
}

blocked = {
    "name": "Condition uses real data",
    "steps": [
        {"id": "a", "type": "http", "url": "https://example.com"},
        {"id": "b", "type": "condition", "left": "{{a.status}}", "operator": "!=", "right": 200},
        {"id": "c", "type": "log", "message": "YOU SHOULD NEVER SEE THIS"},
    ],
}

typo = {
    "name": "Typo in placeholder",
    "steps": [
        {"id": "a", "type": "log", "message": "hello"},
        {"id": "b", "type": "log", "message": "Using {{zzz.status}}"},
    ],
}

print("Result:", run_workflow(passing))
print()
print("Result:", run_workflow(blocked))
print()
print("Result:", run_workflow(typo))