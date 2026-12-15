import pytest
from types import SimpleNamespace
from unittest.mock import patch
from retrieval.hybrid_search import reciprocal_rank_fusion, search_hybrid


# Test reciprocal rank fusion
def test_reciprocal_rank_fusion():
    paper_a = SimpleNamespace(pmid="12345")
    paper_b = SimpleNamespace(pmid="67890")
    paper_c = SimpleNamespace(pmid="11111")

    semantic = [(paper_a, 0.1), (paper_b, 0.2)]
    bm25 = [(paper_b, 12.0), (paper_c, 10.0)]

    results = reciprocal_rank_fusion([semantic, bm25])

    assert len(results) == 3
    assert results[0][0].pmid == "67890"
    assert results[0][1] == pytest.approx(1/62 + 1/61)


# Test empty rankings
def test_empty_rankings():
    assert reciprocal_rank_fusion([[], []]) == []


# Test hybrid search orchestration
@patch("retrieval.hybrid_search.search_bm25")
@patch("retrieval.hybrid_search.search_semantic")
def test_search_hybrid(mock_semantic, mock_bm25):
    paper = SimpleNamespace(pmid="12345")

    mock_semantic.return_value = [(paper, 0.1)]
    mock_bm25.return_value = [(paper, 10.0)]

    results = search_hybrid("MRI", 5)

    assert len(results) == 1
    assert results[0][0].pmid == "12345"

    mock_semantic.assert_called_once_with("MRI", 20)
    mock_bm25.assert_called_once_with("MRI", 20, None)