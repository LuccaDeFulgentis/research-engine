from types import SimpleNamespace
from unittest.mock import patch
from retrieval.reranker import rerank, search_reranked


# Test reranking by predicted relevance
@patch("retrieval.reranker.model.predict")
def test_rerank(mock_predict):
    paper_a = SimpleNamespace(
        pmid="12345",
        title="MRI Research",
        abstract="Brain imaging"
    )

    paper_b = SimpleNamespace(
        pmid="67890",
        title="Cardiovascular Research",
        abstract="Troponin biomarkers"
    )

    results = [(paper_a, 0.032), (paper_b, 0.029)]

    mock_predict.return_value = [-1.0, 3.0]

    ranked = rerank("Troponin", results, 2)

    assert len(ranked) == 2
    assert ranked[0][0].pmid == "67890"
    assert ranked[0][1] == 3.0

    mock_predict.assert_called_once_with([
        ("Troponin", "MRI Research\n\nBrain imaging"),
        ("Troponin", "Cardiovascular Research\n\nTroponin biomarkers")
    ])


# Test empty candidates
def test_empty_results():
    assert rerank("MRI", []) == []


# Test reranked search orchestration
@patch("retrieval.reranker.rerank")
@patch("retrieval.reranker.search_hybrid")
def test_search_reranked(mock_hybrid, mock_rerank):
    mock_hybrid.return_value = []
    mock_rerank.return_value = []

    results = search_reranked("MRI", 5)

    mock_hybrid.assert_called_once_with("MRI", 20, None)
    mock_rerank.assert_called_once_with("MRI", [], 5)

    assert results == []