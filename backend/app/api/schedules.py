from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.db import repository

router = APIRouter()


class ScheduleIn(BaseModel):
    workflow_id: int
    every_seconds: int


@router.post("/schedules", status_code=201)
def create_new_schedule(body: ScheduleIn):
    if body.every_seconds < 5:
        raise HTTPException(status_code=400, detail="every_seconds must be at least 5")
    if repository.get_workflow(body.workflow_id) is None:
        raise HTTPException(status_code=404, detail="workflow not found")
    new_id = repository.create_schedule(body.workflow_id, body.every_seconds)
    return {"id": new_id, "workflow_id": body.workflow_id, "every_seconds": body.every_seconds}


@router.get("/schedules")
def list_all_schedules():
    return repository.list_schedules()


@router.delete("/schedules/{schedule_id}")
def delete_one_schedule(schedule_id: int):
    deleted = repository.delete_schedule(schedule_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="schedule not found")
    return {"deleted": schedule_id}
