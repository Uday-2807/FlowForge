import os
import threading
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.db.database import create_tables
from app.api import workflows, runs, webhooks, schedules, auth
from app.api.auth import require_login, auth_enabled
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
app.include_router(auth.router)
app.include_router(workflows.router, dependencies=[Depends(require_login)])
app.include_router(runs.router, dependencies=[Depends(require_login)])
app.include_router(schedules.router, dependencies=[Depends(require_login)])
app.include_router(webhooks.router)

if os.environ.get("REQUIRE_AUTH") == "1" and not auth_enabled():
    raise RuntimeError("REQUIRE_AUTH is on, but ADMIN_PASSWORD is not set")

if auth_enabled() and len(os.environ.get("JWT_SECRET", "")) < 32:
    raise RuntimeError("JWT_SECRET must be at least 32 characters long")

if os.environ.get("RUN_WORKER") == "1":
    threading.Thread(target=start_worker, daemon=True).start()


@app.api_route("/", methods=["GET", "HEAD"])
def home():
    return {"app": "FlowForge", "docs": "/docs"}