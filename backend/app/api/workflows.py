import secrets
from typing import Optional
from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel
from app.db import repository
from app.core.validate import check_steps

router = APIRouter()


class WorkflowIn(BaseModel):
    name: str
    steps: list[dict]


@router.post("/workflows", status_code=201)
def create_workflow(body: WorkflowIn):
    problem = check_steps(body.steps)
    if problem is not None:
        raise HTTPException(status_code=400, detail=problem)
    new_id = repository.save_workflow(body.name, {"steps": body.steps})
    return {"id": new_id, "name": body.name}


@router.get("/workflows")
def list_all_workflows():
    return repository.list_workflows()


@router.get("/workflows/{workflow_id}")
def get_one_workflow(workflow_id: int):
    workflow = repository.get_workflow(workflow_id)
    if workflow is None:
        raise HTTPException(status_code=404, detail="workflow not found")
    return workflow


@router.post("/workflows/{workflow_id}/run", status_code=202)
def run_now(workflow_id: int, data: Optional[dict] = Body(default=None)):
    if repository.get_workflow(workflow_id) is None:
        raise HTTPException(status_code=404, detail="workflow not found")
    run_id = repository.create_run(workflow_id, data, "manual")
    return {"run_id": run_id, "status": "pending"}


@router.post("/workflows/{workflow_id}/triggers", status_code=201)
def create_webhook(workflow_id: int):
    if repository.get_workflow(workflow_id) is None:
        raise HTTPException(status_code=404, detail="workflow not found")
    token = secrets.token_urlsafe(16)
    repository.create_trigger(workflow_id, token)
    return {"token": token, "url": "/hooks/" + token}
