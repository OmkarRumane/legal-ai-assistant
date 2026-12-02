from fastapi import APIRouter, Depends, HTTPException

from apps.api.services.jobs import Job, JobManager, get_job_manager

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.get("/{job_id}", response_model=Job)
def get_job(job_id: str, jobs: JobManager = Depends(get_job_manager)):
    """Status and progress of a background review or redline job."""
    job = jobs.get(job_id)
    if job is None:
        raise HTTPException(
            status_code=404, detail="Job not found (it may have finished before an API restart)"
        )
    return job
