from app.core.executor import run_workflow

send = {
    "name": "Send email",
    "steps": [
        {"id": "mail", "type": "email", "to": "{{trigger.email}}",
         "subject": "FlowForge test",
         "body": "Hi {{trigger.name}}, this email was sent by a FlowForge workflow.",
         "max_attempts": 1},
        {"id": "done", "type": "log", "depends_on": ["mail"],
         "message": "Email accepted, id {{mail.message_id}}"},
    ],
}

missing_field = {
    "name": "Missing subject",
    "steps": [
        {"id": "mail", "type": "email", "to": "someone@example.com", "body": "hi", "max_attempts": 1},
    ],
}

print("Result:", run_workflow(send, {"name": "Uday", "email": "udayk.tech10@gmail.com"}))
print()
print("Result:", run_workflow(missing_field))