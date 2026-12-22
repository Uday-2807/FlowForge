from fastapi import FastAPI
from app.db.database import create_tables
from fastapi.middleware.cors import CORSMiddleware
from app.api import workflows, runs, webhooks, schedules

create_tables()

app = FastAPI(title="FlowForge")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(workflows.router)
app.include_router(runs.router)
app.include_router(webhooks.router)
app.include_router(schedules.router)


@app.get("/")
def home():
    return {"app": "FlowForge", "docs": "/docs"}
