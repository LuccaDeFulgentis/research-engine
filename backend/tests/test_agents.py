from unittest.mock import patch
from types import SimpleNamespace
from agents.graph import research_graph
from generation.schemas import (
    ResearchReport,
    EvidenceAssessment,
    SearchQuery
)


QUERY = "What MRI biomarkers predict Alzheimer's disease progression?"

PAPER = SimpleNamespace(
    pmid="12345678",
    title="MRI biomarkers",
    abstract="Hippocampal atrophy predicts cognitive decline.",
    year=2026,
    journal="Test Journal"
)

SUFFICIENT = EvidenceAssessment(
    sufficient=True,
    reasoning="Relevant MRI biomarkers identified."
)

INSUFFICIENT = EvidenceAssessment(
    sufficient=False,
    reasoning="Publications do not address the research question."
)

REFORMULATED = SearchQuery(
    query="Hippocampal atrophy Alzheimer's progression"
)


# Create a test report
def make_report(summary):
    return ResearchReport(
        summary=summary,
        findings=[
            {
                "claim": "Hippocampal atrophy predicts cognitive decline.",
                "citations": ["12345678"]
            }
        ],
        limitations=[],
        conflicting_evidence=[]
    )


# Execute the research workflow
def run_graph():
    return research_graph.invoke({
        "query": QUERY,
        "limit": 5,
        "attempts": 0,
        "retrieval_attempts": 0,
        "errors": []
    })


# Test successful generation
@patch("agents.nodes.search_reranked")
@patch("agents.nodes.generate_response")
def test_success(mock_generate, mock_search):
    mock_search.return_value = [(PAPER, 1.0)]

    mock_generate.side_effect = [
        SUFFICIENT,
        make_report("Hippocampal atrophy predicts decline.")
    ]

    result = run_graph()

    assert result["status"] == "completed"
    assert result["attempts"] == 1
    assert result["retrieval_attempts"] == 1
    assert result["errors"] == []


# Test recovery after invalid generation
@patch("agents.nodes.search_reranked")
@patch("agents.nodes.generate_response")
def test_retry(mock_generate, mock_search):
    mock_search.return_value = [(PAPER, 1.0)]

    mock_generate.side_effect = [
        SUFFICIENT,
        make_report(QUERY),
        make_report("Hippocampal atrophy predicts decline.")
    ]

    result = run_graph()

    assert result["status"] == "completed"
    assert result["attempts"] == 2
    assert mock_generate.call_count == 3
    assert mock_search.call_count == 1

    assert "Summary repeats the research question" in (
        mock_generate.call_args.args[0]
    )


# Test exhausted generation retries
@patch("agents.nodes.search_reranked")
@patch("agents.nodes.generate_response")
def test_failed_generation(mock_generate, mock_search):
    mock_search.return_value = [(PAPER, 1.0)]

    mock_generate.side_effect = [
        SUFFICIENT,
        make_report(QUERY),
        make_report(QUERY),
        make_report(QUERY)
    ]

    result = run_graph()

    assert result["status"] == "failed"
    assert result["attempts"] == 3
    assert result["report"] is None
    assert mock_generate.call_count == 4


# Test recovery through query reformulation
@patch("agents.nodes.search_reranked")
@patch("agents.nodes.generate_response")
def test_reformulation(mock_generate, mock_search):
    mock_search.return_value = [(PAPER, 1.0)]

    mock_generate.side_effect = [
        INSUFFICIENT,
        REFORMULATED,
        SUFFICIENT,
        make_report("Hippocampal atrophy predicts decline.")
    ]

    result = run_graph()

    assert result["status"] == "completed"
    assert result["retrieval_attempts"] == 2
    assert result["attempts"] == 1
    assert mock_search.call_count == 2

    mock_search.assert_called_with(
        REFORMULATED.query, 5
    )


# Test exhausted retrieval retries
@patch("agents.nodes.search_reranked")
@patch("agents.nodes.generate_response")
def test_insufficient_evidence(mock_generate, mock_search):
    mock_search.return_value = [(PAPER, 1.0)]

    mock_generate.side_effect = [
        INSUFFICIENT,
        REFORMULATED,
        INSUFFICIENT,
        REFORMULATED,
        INSUFFICIENT
    ]

    result = run_graph()

    assert result["status"] == "insufficient_evidence"
    assert result["retrieval_attempts"] == 3
    assert result["attempts"] == 0
    assert result["report"] is None
    assert mock_search.call_count == 3


# Test empty retrieval
@patch("agents.nodes.search_reranked")
@patch("agents.nodes.generate_response")
def test_no_results(mock_generate, mock_search):
    mock_search.return_value = []

    mock_generate.side_effect = [
        REFORMULATED,
        REFORMULATED
    ]

    result = run_graph()

    assert result["status"] == "insufficient_evidence"
    assert result["retrieval_attempts"] == 3
    assert result["attempts"] == 0
    assert result["report"] is None
    assert mock_generate.call_count == 2