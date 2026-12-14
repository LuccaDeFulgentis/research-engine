from fastapi.testclient import TestClient
from unittest.mock import patch
from urllib.error import URLError
from main import app

# Initialize test client
client = TestClient(app)


# Test root endpoint
def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "Research Engine API"}


# Test search endpoint
def test_search():
    with patch("main.search_literature") as mock_search:
        mock_search.return_value = [
            {"pmid": "12345", "title": "MRI Research"}
        ]

        response = client.get("/search?query=MRI&limit=1")

        assert response.status_code == 200
        assert response.json() == {
            "query": "MRI",
            "count": 1,
            "papers": [
                {"pmid": "12345", "title": "MRI Research"}
            ]
        }

        mock_search.assert_called_once_with("MRI", 1)


# Test empty search results
def test_empty_results():
    with patch("main.search_literature") as mock_search:
        mock_search.return_value = []

        response = client.get("/search?query=MRI")

        assert response.status_code == 200
        assert response.json()["count"] == 0
        assert response.json()["papers"] == []


# Test missing query
def test_missing_query():
    response = client.get("/search")

    assert response.status_code == 422


# Test invalid limit
def test_invalid_limit():
    assert client.get("/search?query=MRI&limit=0").status_code == 422
    assert client.get("/search?query=MRI&limit=101").status_code == 422


# Test PubMed connection failure
def test_search_failure():
    with patch("main.search_literature") as mock_search:
        mock_search.side_effect = URLError("Connection failed")

        response = client.get("/search?query=MRI")

        assert response.status_code == 502
        assert response.json() == {
            "detail": "Unable to retrieve publications from PubMed"
        }