import os
import threading
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.db.database import create_tables
from app.api import workflows, runs, webhooks, schedules
from app.worker.worker import start_worker

create_tables()

origins = ["http://localhost:5173", "http://127.0.0.1:5173"]
for origin in os.environ.get("CORS_ORIGINS", "").split(","):
    if origin.strip() != "":
        origins.append(origin.strip())

app = FastAPI(title="FlowForge")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(workflows.router)
app.include_router(runs.router)
app.include_router(webhooks.router)
app.include_router(schedules.router)

if os.environ.get("RUN_WORKER") == "1":
    threading.Thread(target=start_worker, daemon=True).start()


@app.get("/")
def home():
    return {"app": "FlowForge", "docs": "/docs"}