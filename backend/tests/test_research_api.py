from unittest.mock import patch, MagicMock
from datetime import datetime, timezone

from fastapi.testclient import TestClient
from api.main import app


client = TestClient(app)

JOB_ID = "test-job-id"

JOB = {
    "id": JOB_ID,
    "query": "What MRI biomarkers predict Alzheimer disease progression?",
    "status": "pending",
    "attempts": 0,
    "error": None,
    "created_at": datetime.now(timezone.utc),
    "updated_at": datetime.now(timezone.utc)
}

REPORT = {
    "summary": "MRI biomarkers may predict disease progression.",
    "findings": [
        {
            "claim": "Hippocampal volume is a relevant biomarker.",
            "citations": ["43137146"]
        }
    ],
    "limitations": [],
    "conflicting_evidence": []
}


# Verify successful job submission
def test_submit_research():
    with patch("api.research.create_job", return_value=JOB) as mock:
        response = client.post(
            "/research",
            json={"query": JOB["query"], "limit": 5}
        )

        assert response.status_code == 202
        assert response.json()["id"] == JOB_ID
        assert response.json()["status"] == "pending"

        mock.assert_called_once_with(JOB["query"], 5)


# Reject invalid research queries
def test_invalid_query():
    response = client.post(
        "/research",
        json={"query": "", "limit": 5}
    )

    assert response.status_code == 422


# Reject invalid retrieval limits
def test_invalid_limit():
    response = client.post(
        "/research",
        json={"query": JOB["query"], "limit": 0}
    )

    assert response.status_code == 422


# Retrieve a pending research job
def test_pending_job():
    with patch("api.research.get_job", return_value=JOB):
        response = client.get(f"/research/{JOB_ID}")

        assert response.status_code == 200
        assert response.json()["status"] == "pending"
        assert response.json()["report"] is None


# Retrieve a running research job
def test_running_job():
    job = {**JOB, "status": "running", "attempts": 1}

    with patch("api.research.get_job", return_value=job):
        response = client.get(f"/research/{JOB_ID}")

        assert response.status_code == 200
        assert response.json()["status"] == "running"
        assert response.json()["attempts"] == 1


# Return 404 for a nonexistent job
def test_job_not_found():
    with patch("api.research.get_job", return_value=None):
        response = client.get("/research/nonexistent")

        assert response.status_code == 404


# Retrieve a completed research report
def test_completed_job():
    job = {**JOB, "status": "completed", "attempts": 1}

    graph = MagicMock()
    graph.get_state.return_value.values = {
        "report": REPORT
    }

    with (
        patch("api.research.get_job", return_value=job),
        patch("api.research.PostgresSaver.from_conn_string"),
        patch("api.research.build_graph", return_value=graph)
    ):
        response = client.get(f"/research/{JOB_ID}")

        assert response.status_code == 200
        assert response.json()["status"] == "completed"
        assert response.json()["report"] == REPORT

        graph.get_state.assert_called_once_with({
            "configurable": {"thread_id": JOB_ID}
        })


# Retrieve a failed research job
def test_failed_job():
    job = {
        **JOB,
        "status": "failed",
        "attempts": 3,
        "error": "Maximum attempts exceeded"
    }

    with patch("api.research.get_job", return_value=job):
        response = client.get(f"/research/{JOB_ID}")

        assert response.status_code == 200
        assert response.json()["status"] == "failed"
        assert response.json()["error"] == job["error"]
        assert response.json()["report"] is None