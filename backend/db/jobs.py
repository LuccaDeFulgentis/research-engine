from datetime import datetime, timedelta, timezone
from sqlalchemy import select, or_, and_
from db.database import SessionLocal
from db.models import ResearchJob


MAX_JOB_ATTEMPTS = 3
LEASE_SECONDS = 120


# Convert a research job into a dictionary
def serialize_job(job):
    return {
        "id": job.id,
        "query": job.query,
        "limit": job.limit,
        "status": job.status,
        "attempts": job.attempts,
        "error": job.error,
        "worker_id": job.worker_id,
        "lease_expires_at": job.lease_expires_at,
        "created_at": job.created_at,
        "updated_at": job.updated_at
    }


# Create a research job
def create_job(query: str, limit: int = 5):
    with SessionLocal() as session:
        job = ResearchJob(
            query=query,
            limit=limit
        )

        session.add(job)
        session.commit()
        session.refresh(job)

        return serialize_job(job)


# Retrieve a research job
def get_job(job_id: str):
    with SessionLocal() as session:
        job = session.get(ResearchJob, job_id)

        if job is None:
            return None

        return serialize_job(job)

# Claim a pending or abandoned research job
def claim_job(worker_id: str):
    now = datetime.now(timezone.utc)

    with SessionLocal() as session:
        statement = (
            select(ResearchJob)
            .where(
                ResearchJob.attempts < MAX_JOB_ATTEMPTS,
                or_(
                    ResearchJob.status == "pending",
                    and_(
                        ResearchJob.status == "running",
                        ResearchJob.lease_expires_at <= now
                    )
                )
            )
            .order_by(ResearchJob.created_at)
            .limit(1)
            .with_for_update(skip_locked=True)
        )

        job = session.scalars(statement).first()

        if job is None:
            return None

        job.status = "running"
        job.worker_id = worker_id
        job.attempts += 1
        job.lease_expires_at = now + timedelta(
            seconds=LEASE_SECONDS
        )

        session.commit()
        session.refresh(job)

        return serialize_job(job)

# Retrieve a job owned by an active worker
def get_owned_job(session, job_id: str, worker_id: str, attempt: int):
    statement = (
        select(ResearchJob)
        .where(
            ResearchJob.id == job_id,
            ResearchJob.worker_id == worker_id,
            ResearchJob.attempts == attempt,
            ResearchJob.status == "running",
            ResearchJob.lease_expires_at > datetime.now(timezone.utc)
        )
        .with_for_update()
    )

    return session.scalars(statement).first()

# Extend the lease of an active job
def renew_lease(job_id: str, worker_id: str, attempt: int):
    with SessionLocal() as session:
        job = get_owned_job(session, job_id, worker_id, attempt)

        if job is None:
            return False

        job.lease_expires_at = (
            datetime.now(timezone.utc)
            + timedelta(seconds=LEASE_SECONDS)
        )

        session.commit()

        return True

# Record a terminal workflow result
def complete_job(
    job_id: str,
    worker_id: str,
    attempt: int,
    status: str = "completed",
    error: str | None = None
):
    if status not in {
        "completed",
        "insufficient_evidence",
        "failed"
    }:
        raise ValueError("Invalid terminal status")

    with SessionLocal() as session:
        job = get_owned_job(session, job_id, worker_id, attempt)

        if job is None:
            return False

        job.status = status
        job.error = error
        job.worker_id = None
        job.lease_expires_at = None

        session.commit()

        return True

# Retry or permanently fail a research job
def fail_job(
    job_id: str,
    worker_id: str,
    attempt: int,
    error: str
):
    with SessionLocal() as session:
        job = get_owned_job(session, job_id, worker_id, attempt)

        if job is None:
            return False

        job.error = error

        if job.attempts >= MAX_JOB_ATTEMPTS:
            job.status = "failed"
        else:
            job.status = "pending"

        job.worker_id = None
        job.lease_expires_at = None

        session.commit()

        return True

# Mark expired jobs that cannot be retried as failed
def expire_jobs():
    now = datetime.now(timezone.utc)

    with SessionLocal() as session:
        statement = (
            select(ResearchJob)
            .where(
                ResearchJob.status == "running",
                ResearchJob.lease_expires_at <= now,
                ResearchJob.attempts >= MAX_JOB_ATTEMPTS
            )
            .with_for_update(skip_locked=True)
        )

        jobs = session.scalars(statement).all()

        for job in jobs:
            job.status = "failed"
            job.error = "Worker lease expired after maximum attempts"
            job.worker_id = None
            job.lease_expires_at = None

        session.commit()

        return len(jobs)