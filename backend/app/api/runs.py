from fastapi import APIRouter, HTTPException
from app.db import repository

router = APIRouter()


@router.get("/runs")
def list_all_runs():
    return repository.list_runs()


@router.get("/runs/{run_id}")
def get_one_run(run_id: int):
    run = repository.get_run(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="run not found")
    run["step_runs"] = repository.get_step_runs(run_id)
    return run
