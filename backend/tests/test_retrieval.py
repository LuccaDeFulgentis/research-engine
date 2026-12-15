from unittest.mock import patch
from retrieval.semantic_search import search_semantic


# Test semantic search orchestration
@patch("retrieval.semantic_search.semantic_search")
@patch("retrieval.semantic_search.generate_embedding")
def test_search_semantic(mock_embedding, mock_search):

    # Create a synthetic embedding
    embedding = [1.0] + [0.0] * 383

    # Configure mock return values
    mock_embedding.return_value = embedding
    mock_search.return_value = []

    # Perform semantic search
    results = search_semantic("Alzheimer MRI", 5)

    mock_embedding.assert_called_once_with("Alzheimer MRI")
    mock_search.assert_called_once_with(embedding, 5)

    assert results == []