"""
Research API Routes

Endpoints for initiating and tracking research operations.
"""

import asyncio
from typing import Any

from fastapi import APIRouter, BackgroundTasks, HTTPException
from pydantic import BaseModel, Field

from agents.orchestrator import get_orchestrator, ResearchJob

router = APIRouter()


class ResearchRequest(BaseModel):
    """Request to initiate a research operation."""

    topic: str = Field(..., min_length=3, max_length=500, description="Research topic")
    classification: str = Field(
        default="flash",
        pattern="^(flash|priority|deep-cover)$",
        description="Research depth tier",
    )


class ResearchResponse(BaseModel):
    """Response after initiating research."""

    job_id: str
    topic: str
    classification: str
    status: str
    message: str


class JobStatusResponse(BaseModel):
    """Response with job status details."""

    job_id: str
    topic: str
    classification: str
    status: str
    progress: int
    current_phase: str
    started_at: str
    completed_at: str | None = None
    brief_id: int | None = None
    error: str | None = None


# Store for active WebSocket connections for progress updates
# In production, use Redis pub/sub or similar
_progress_callbacks: dict[str, Any] = {}


@router.post("", response_model=ResearchResponse)
async def initiate_research(
    request: ResearchRequest,
    background_tasks: BackgroundTasks,
) -> ResearchResponse:
    """
    Initiate a new research operation.

    This starts the research process in the background and returns
    a job ID that can be used to track progress.
    """
    orchestrator = get_orchestrator()

    # Create the job
    job_id = orchestrator.create_job(
        topic=request.topic,
        classification=request.classification,
    )

    # Start the research in the background
    background_tasks.add_task(
        _run_research,
        job_id=job_id,
    )

    return ResearchResponse(
        job_id=job_id,
        topic=request.topic,
        classification=request.classification,
        status="pending",
        message=f"Research operation initiated. Track progress at /api/research/{job_id}/status",
    )


async def _run_research(job_id: str) -> None:
    """Background task to run research."""
    orchestrator = get_orchestrator()

    def progress_callback(jid: str, phase: str, detail: str, percent: int) -> None:
        """Progress callback - could broadcast to WebSockets."""
        print(f"[RESEARCH {jid}] {phase}: {detail} ({percent}%)")

    await orchestrator.execute(
        job_id=job_id,
        progress_callback=progress_callback,
    )


@router.get("/{job_id}/status", response_model=JobStatusResponse)
async def get_job_status(job_id: str) -> JobStatusResponse:
    """
    Get the status of a research job.

    Use this to poll for progress or check if the job is complete.
    """
    orchestrator = get_orchestrator()
    job = orchestrator.get_job(job_id)

    if not job:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    return JobStatusResponse(
        job_id=job.job_id,
        topic=job.topic,
        classification=job.classification.value,
        status=job.status,
        progress=job.progress,
        current_phase=job.current_phase,
        started_at=job.started_at.isoformat(),
        completed_at=job.completed_at.isoformat() if job.completed_at else None,
        brief_id=job.brief_id,
        error=job.error,
    )


@router.get("", response_model=list[JobStatusResponse])
async def list_jobs() -> list[JobStatusResponse]:
    """
    List all research jobs.

    Returns all jobs (pending, running, completed, failed).
    """
    orchestrator = get_orchestrator()

    return [
        JobStatusResponse(
            job_id=job.job_id,
            topic=job.topic,
            classification=job.classification.value,
            status=job.status,
            progress=job.progress,
            current_phase=job.current_phase,
            started_at=job.started_at.isoformat(),
            completed_at=job.completed_at.isoformat() if job.completed_at else None,
            brief_id=job.brief_id,
            error=job.error,
        )
        for job in orchestrator.jobs.values()
    ]


@router.delete("/{job_id}")
async def cancel_job(job_id: str) -> dict[str, str]:
    """
    Cancel a research job.

    Note: This marks the job as cancelled but cannot stop
    in-progress API calls to Claude.
    """
    orchestrator = get_orchestrator()
    job = orchestrator.get_job(job_id)

    if not job:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    if job.status == "completed":
        raise HTTPException(status_code=400, detail="Cannot cancel completed job")

    job.status = "cancelled"
    job.error = "Cancelled by user"

    return {"message": f"Job {job_id} cancelled"}
