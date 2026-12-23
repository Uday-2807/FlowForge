from typing import Optional
from fastapi import APIRouter, HTTPException, Body
from app.db import repository

router = APIRouter()


@router.post("/hooks/{token}", status_code=202)
def receive_webhook(token: str, data: Optional[dict] = Body(default=None)):
    workflow_id = repository.get_workflow_id_by_token(token)
    if workflow_id is None:
        raise HTTPException(status_code=404, detail="unknown webhook")
    run_id = repository.create_run(workflow_id, data, "webhook")
    return {"status": "accepted", "run_id": run_id}
