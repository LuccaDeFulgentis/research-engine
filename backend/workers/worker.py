from uuid import uuid4
from langgraph.checkpoint.postgres import PostgresSaver
from threading import Thread, Event
from sqlalchemy import text
import time
from db.database import engine
from agents.checkpoint import get_connection_string
from agents.graph import build_graph
from db.jobs import (
    claim_job,
    renew_lease,
    complete_job,
    fail_job,
    expire_jobs
)


TERMINAL_STATUSES = {
    "completed",
    "insufficient_evidence",
    "failed"
}

HEARTBEAT_SECONDS = 30
POLL_SECONDS = 2

# Execute or resume a research workflow
def execute_job(job):
    config = {
        "configurable": {
            "thread_id": job["id"]
        }
    }

    with PostgresSaver.from_conn_string(
        get_connection_string()
    ) as checkpointer:

        graph = build_graph(checkpointer)
        snapshot = graph.get_state(config)

        # Start a new workflow
        if not snapshot.values:
            return graph.invoke(
                {
                    "query": job["query"],
                    "limit": job["limit"],
                    "attempts": 0,
                    "retrieval_attempts": 0,
                    "errors": []
                },
                config=config,
                durability="sync"
            )

        # Resume an unfinished workflow
        if snapshot.next:
            print(f"Resuming job: {job['id']}")

            return graph.invoke(
                None,
                config=config,
                durability="sync"
            )

        # Recover an already completed workflow
        if snapshot.values.get("status") in TERMINAL_STATUSES:
            return snapshot.values

        raise RuntimeError("Unexpected workflow state")


# Periodically renew the worker's lease
def heartbeat(job, stop_event, lease_lost):
    while not stop_event.wait(HEARTBEAT_SECONDS):
        try:
            renewed = renew_lease(
                job["id"],
                job["worker_id"],
                job["attempts"]
            )

            if not renewed:
                lease_lost.set()
                return

        except Exception as error:
            print(f"Heartbeat failed: {error}")
            lease_lost.set()
            return


# Process a claimed job with execution locking
def process_job(job):
    job_id = job["id"]
    worker_id = job["worker_id"]
    attempt = job["attempts"]

    stop_event = Event()
    lease_lost = Event()

    heartbeat_thread = Thread(
        target=heartbeat,
        args=(job, stop_event, lease_lost),
        daemon=True
    )

    heartbeat_thread.start()

    try:
        with engine.connect() as connection:

            # Acquire a session-level PostgreSQL advisory lock
            locked = connection.execute(
                text(
                    "SELECT pg_try_advisory_lock("
                    "hashtextextended(:job_id, 0))"
                ),
                {"job_id": job_id}
            ).scalar()

            connection.commit()

            if not locked:
                raise RuntimeError(
                    "Another worker is executing this job"
                )

            try:
                # Verify ownership before execution
                if not renew_lease(job_id, worker_id, attempt):
                    return

                result = execute_job(job)

                if lease_lost.is_set():
                    return

                status = result.get("status")

                if status not in TERMINAL_STATUSES:
                    raise RuntimeError(
                        f"Unexpected workflow status: {status}"
                    )

                errors = result.get("errors") or []

                completed = complete_job(
                    job_id,
                    worker_id,
                    attempt,
                    status=status,
                    error="\n".join(errors) if errors else None
                )

                if completed:
                    print(f"Job {job_id}: {status}")

            finally:
                # Release the execution lock
                try:
                    connection.execute(
                        text(
                            "SELECT pg_advisory_unlock("
                            "hashtextextended(:job_id, 0))"
                        ),
                        {"job_id": job_id}
                    )
                    connection.commit()

                except Exception:
                    connection.invalidate()
                    raise

    except Exception as error:
        print(f"Job {job_id} failed: {error}")

        if not lease_lost.is_set():
            fail_job(
                job_id,
                worker_id,
                attempt,
                str(error)
            )

    finally:
        stop_event.set()
        heartbeat_thread.join()


# Continuously process available research jobs
def run_worker():
    worker_id = str(uuid4())

    print(f"Worker started: {worker_id}", flush=True)

    while True:
        try:
            expired = expire_jobs()

            if expired:
                print(f"Expired jobs: {expired}")

            job = claim_job(worker_id)

            # Wait when no jobs are available
            if job is None:
                time.sleep(POLL_SECONDS)
                continue

            print(f"Processing job: {job['id']}", flush=True)
            print(f"Attempt: {job['attempts']}", flush=True)

            process_job(job)

        except Exception as error:
            print(f"Worker error: {error}", flush=True)
            time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    run_worker()