from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from langgraph.checkpoint.postgres import PostgresSaver

from api.schemas import (
    ResearchRequest,
    ResearchJobResponse,
    ResearchStatusResponse
)

from db.jobs import create_job, get_job
from agents.checkpoint import get_connection_string
from agents.graph import build_graph


router = APIRouter(
    prefix="/research",
    tags=["Research"]
)


# Submit an asynchronous research job
@router.post(
    "",
    response_model=ResearchJobResponse,
    status_code=202
)
def submit_research(request: ResearchRequest):
    try:
        job = create_job(request.query, request.limit)

        return {
            "id": job["id"],
            "status": job["status"]
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )


# Retrieve research job status and report
@router.get(
    "/{job_id}",
    response_model=ResearchStatusResponse
)
def research_status(job_id: str):
    try:
        job = get_job(job_id)

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )

    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Research job not found"
        )

    report = None

    # Retrieve the completed report from LangGraph
    if job["status"] == "completed":
        config = {
            "configurable": {
                "thread_id": job_id
            }
        }

        with PostgresSaver.from_conn_string(
            get_connection_string()
        ) as checkpointer:

            graph = build_graph(checkpointer)
            snapshot = graph.get_state(config)
            report = snapshot.values.get("report")

        if report is None:
            raise HTTPException(
                status_code=500,
                detail="Completed research report unavailable"
            )

    return {
        **job,
        "report": report
    }