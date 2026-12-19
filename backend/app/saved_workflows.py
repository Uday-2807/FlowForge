WORKFLOWS = {
    "greet": {
        "name": "Greet",
        "steps": [
            {"id": "hello", "type": "log", "message": "Webhook says hello to {{trigger.name}}"},
        ],
    },
    "uptime": {
        "name": "Uptime check",
        "steps": [
            {"id": "check", "type": "http", "url": "https://example.com"},
            {"id": "report", "type": "log", "message": "Site status is {{check.status}}", "depends_on": ["check"]},
        ],
    },
}

# secret token in the URL -> which workflow it starts
WEBHOOKS = {
    "abc123": "greet",
}

# which workflow to run, and how often
SCHEDULES = [
    {"workflow": "uptime", "every_seconds": 15},
]
