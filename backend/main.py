from app.core.executor import run_workflow

read_json = {
    "name": "Read JSON",
    "steps": [
        {"id": "user", "type": "http", "url": "https://jsonplaceholder.typicode.com/users/1"},
        {"id": "say", "type": "log", "depends_on": ["user"],
         "message": "User is {{user.body.name}} from {{user.body.address.city}}"},
    ],
}

send_json = {
    "name": "Send JSON",
    "steps": [
        {"id": "create", "type": "http", "method": "POST",
         "url": "https://jsonplaceholder.typicode.com/posts",
         "body": {"title": "Pickup {{trigger.pickup_id}}", "body": "for {{trigger.email}}", "userId": 1}},
        {"id": "say", "type": "log", "depends_on": ["create"],
         "message": "Created post {{create.body.id}}, status {{create.status}}, title {{create.body.title}}"},
    ],
}

not_found = {
    "name": "Server says 404",
    "steps": [
        {"id": "x", "type": "http", "url": "https://jsonplaceholder.typicode.com/nothing-here", "max_attempts": 1},
    ],
}

bad_path = {
    "name": "Bad placeholder path",
    "steps": [
        {"id": "user", "type": "http", "url": "https://jsonplaceholder.typicode.com/users/1"},
        {"id": "say", "type": "log", "depends_on": ["user"], "message": "{{user.body.nope}}"},
    ],
}

print("Result:", run_workflow(read_json))
print()
print("Result:", run_workflow(send_json, {"pickup_id": 42, "email": "a@b.com"}))
print()
print("Result:", run_workflow(not_found))
print()
print("Result:", run_workflow(bad_path))