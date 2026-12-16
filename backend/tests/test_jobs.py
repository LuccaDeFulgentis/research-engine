from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest

from db.database import SessionLocal
from db.models import ResearchJob
from db.jobs import (
    create_job,
    get_job,
    claim_job,
    renew_lease,
    complete_job,
    fail_job,
    expire_jobs,
    MAX_JOB_ATTEMPTS
)


# Create and clean up a test job
@pytest.fixture
def job():
    result = create_job("Test research query")

    yield result

    with SessionLocal() as session:
        record = session.get(ResearchJob, result["id"])

        if record:
            session.delete(record)
            session.commit()


# Simulate an expired worker lease
def expire_lease(job_id):
    with SessionLocal() as session:
        record = session.get(ResearchJob, job_id)
        record.lease_expires_at = (
            datetime.now(timezone.utc) - timedelta(seconds=1)
        )
        session.commit()


# Verify job creation and retrieval
def test_create_job(job):
    result = get_job(job["id"])

    assert result["status"] == "pending"
    assert result["attempts"] == 0
    assert result["query"] == "Test research query"


# Verify job claiming
def test_claim_job(job):
    worker_id = str(uuid4())
    result = claim_job(worker_id)

    assert result["id"] == job["id"]
    assert result["status"] == "running"
    assert result["worker_id"] == worker_id
    assert result["attempts"] == 1


# Verify lease renewal
def test_renew_lease(job):
    worker_id = str(uuid4())
    claimed = claim_job(worker_id)

    assert renew_lease(job["id"], worker_id, 1)

    result = get_job(job["id"])

    assert result["lease_expires_at"] > claimed["lease_expires_at"]


# Verify successful completion
def test_complete_job(job):
    worker_id = str(uuid4())
    claim_job(worker_id)

    assert complete_job(job["id"], worker_id, 1)

    result = get_job(job["id"])

    assert result["status"] == "completed"
    assert result["worker_id"] is None
    assert result["lease_expires_at"] is None


# Verify retry behavior
def test_retry_job(job):
    worker_id = str(uuid4())
    claim_job(worker_id)

    assert fail_job(job["id"], worker_id, 1, "Temporary error")

    assert get_job(job["id"])["status"] == "pending"

    result = claim_job(worker_id)

    assert result["attempts"] == 2


# Verify abandoned job recovery
def test_reclaim_job(job):
    worker_a = str(uuid4())
    worker_b = str(uuid4())

    claim_job(worker_a)
    expire_lease(job["id"])

    result = claim_job(worker_b)

    assert result["worker_id"] == worker_b
    assert result["attempts"] == 2

    # Reject updates from the previous worker
    assert not complete_job(job["id"], worker_a, 1)


# Verify maximum retry handling
def test_max_attempts(job):
    worker_id = str(uuid4())

    for attempt in range(1, MAX_JOB_ATTEMPTS + 1):
        claim_job(worker_id)
        fail_job(job["id"], worker_id, attempt, "Execution error")

    assert get_job(job["id"])["status"] == "failed"


# Verify expired jobs with exhausted retries
def test_expire_jobs(job):
    worker_id = str(uuid4())

    for attempt in range(1, MAX_JOB_ATTEMPTS):
        claim_job(worker_id)
        fail_job(job["id"], worker_id, attempt, "Execution error")

    claim_job(worker_id)
    expire_lease(job["id"])

    assert expire_jobs() >= 1
    assert get_job(job["id"])["status"] == "failed"