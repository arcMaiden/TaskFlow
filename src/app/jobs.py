from fastapi import APIRouter, BackgroundTasks, HTTPException, Response
from pydantic import Field

from src.app.checks import RULE, TableRequest, check_table

router = APIRouter(prefix="/api/v1/jobs")
jobs = {}
batches = {}


class Batch(TableRequest):
    batch_id: str = Field(pattern=r"\S")


def process(job):
    job["status"] = "running"
    log = job["log"]
    try:
        result = check_table(job["filename"])
        log["accepted"] = result["accepted"]
        log["rejected"] = result["rejected"]
        if result["rejected"]:
            log["error"] = {"code": "DUPLICATE_ID"}
    except HTTPException as exc:
        code = "NOT_FOUND" if exc.status_code == 404 else "INVALID_CSV"
        log["error"] = {"code": code}
    job["status"] = "failed" if log["error"] else "succeeded"


@router.post("", status_code=202)
async def create_job(payload: Batch, background: BackgroundTasks, response: Response):
    if payload.batch_id in batches:
        response.status_code = 200
        return jobs[batches[payload.batch_id]]

    job_id = len(jobs) + 1
    job = {
        "id": job_id, "batch_id": payload.batch_id, "filename": payload.filename,
        "status": "queued",
        "log": {"accepted": 0, "rejected": 0, "rule_version": RULE, "error": None},
    }
    jobs[job_id] = job
    batches[payload.batch_id] = job_id
    background.add_task(process, job)
    return job


@router.get("/{job_id}")
def get_job(job_id: int):
    if job_id not in jobs:
        raise HTTPException(404, "Партия не найдена.")
    return jobs[job_id]


@router.get("/{job_id}/log")
def get_log(job_id: int):
    return get_job(job_id)["log"]
