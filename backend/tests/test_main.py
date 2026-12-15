from fastapi.testclient import TestClient
from unittest.mock import patch
from urllib.error import URLError
from api.main import app
from sqlalchemy.exc import SQLAlchemyError

# Initialize test client
client = TestClient(app)


# Test root endpoint
def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "Research Engine API"}


# Test search endpoint
def test_search():
    with patch("api.main.search_literature") as mock_search, \
         patch("api.main.save_publications") as mock_save:

        papers = [{"pmid": "12345", "title": "MRI Research"}]
        mock_search.return_value = papers

        response = client.get("/search?query=MRI&limit=1")

        assert response.status_code == 200
        assert response.json() == {
            "query": "MRI",
            "count": 1,
            "papers": papers
        }

        mock_search.assert_called_once_with("MRI", 1)
        mock_save.assert_called_once_with(papers)


# Test empty search results
def test_empty_results():
    with patch("api.main.search_literature") as mock_search, \
         patch("api.main.save_publications") as mock_save:

        mock_search.return_value = []

        response = client.get("/search?query=MRI")

        assert response.status_code == 200
        assert response.json()["count"] == 0
        assert response.json()["papers"] == []

        mock_save.assert_called_once_with([])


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
    with patch("api.main.search_literature") as mock_search:
        mock_search.side_effect = URLError("Connection failed")

        response = client.get("/search?query=MRI")

        assert response.status_code == 502
        assert response.json() == {
            "detail": "Unable to retrieve publications from PubMed"
        }


# Test database failure
def test_database_failure():
    with patch("api.main.search_literature") as mock_search, \
         patch("api.main.save_publications") as mock_save:

        mock_search.return_value = [
            {"pmid": "12345", "title": "MRI Research"}
        ]

        mock_save.side_effect = SQLAlchemyError("Database unavailable")

        response = client.get("/search?query=MRI")

        assert response.status_code == 503
        assert response.json() == {
            "detail": "Database unavailable"
        }


# Test semantic search with empty results
@patch("api.main.search_semantic")
def test_semantic_search(mock_search):
    mock_search.return_value = []

    response = client.get(
        "/search/semantic?query=Alzheimer MRI&limit=5"
    )

    assert response.status_code == 200
    assert response.json()["count"] == 0
    assert response.json()["papers"] == []

    mock_search.assert_called_once_with("Alzheimer MRI", 5)


# Test invalid semantic search limit
def test_semantic_invalid_limit():
    response = client.get(
        "/search/semantic?query=Alzheimer MRI&limit=101"
    )

    assert response.status_code == 422


# Test semantic search database failure
@patch("api.main.search_semantic")
def test_semantic_database_failure(mock_search):
    mock_search.side_effect = SQLAlchemyError("Database unavailable")

    response = client.get(
        "/search/semantic?query=Alzheimer MRI"
    )

    assert response.status_code == 503