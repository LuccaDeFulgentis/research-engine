from types import SimpleNamespace
from unittest.mock import patch
from retrieval.bm25_search import tokenize, search_bm25


# Test text tokenization
def test_tokenize():
    assert tokenize("MRI-Based Diagnosis!") == [
        "mri", "based", "diagnosis"
    ]


# Test BM25 ranking
@patch("retrieval.bm25_search.get_publications")
def test_search_bm25(mock_get):
    mock_get.return_value = [
        SimpleNamespace(
            pmid="12345",
            title="MRI biomarkers",
            abstract="Brain imaging and Alzheimer's disease"
        ),
        SimpleNamespace(
            pmid="67890",
            title="Cardiovascular biomarkers",
            abstract="Troponin and myocardial injury"
        ),
        SimpleNamespace(
            pmid="11111",
            title="Retinal imaging",
            abstract="Diabetic retinopathy detection"
        )
    ]

    results = search_bm25("troponin", 2)

    assert len(results) == 2
    assert results[0][0].pmid == "67890"
    assert results[0][1] > results[1][1]


# Test empty database
@patch("retrieval.bm25_search.get_publications")
def test_empty_publications(mock_get):
    mock_get.return_value = []

    assert search_bm25("MRI", 5) == []