from fastapi import FastAPI
from app.db.database import create_tables
from app.api import workflows, runs, webhooks, schedules

create_tables()

app = FastAPI(title="FlowForge")
app.include_router(workflows.router)
app.include_router(runs.router)
app.include_router(webhooks.router)
app.include_router(schedules.router)


@app.get("/")
def home():
    return {"app": "FlowForge", "docs": "/docs"}
