from copy import deepcopy

import pytest

from evaluation.regression import check_regressions


# Create a consistent evaluation baseline
@pytest.fixture
def baseline():
    return {
        "total_queries": 8,
        "status_accuracy": 0.875,
        "abstention_accuracy": 1.0,
        "citation_validity": 1.0,
        "judge_coverage": 1.0,
        "average_groundedness": 5.0,
        "average_relevance": 5.0,
        "average_completeness": 4.4,
        "execution_errors": 1,
        "average_latency_seconds": 83.29
    }


# Identical results should pass
def test_no_regression(baseline):
    current = deepcopy(baseline)

    assert check_regressions(baseline, current) == []


# Improved performance should pass
def test_improvement(baseline):
    current = deepcopy(baseline)
    current["status_accuracy"] = 1.0
    current["execution_errors"] = 0

    assert check_regressions(baseline, current) == []


# Detect reduced citation validity
def test_citation_regression(baseline):
    current = deepcopy(baseline)
    current["citation_validity"] = 0.8

    regressions = check_regressions(baseline, current)

    assert any("citation_validity" in r for r in regressions)


# Detect reduced workflow accuracy
def test_status_regression(baseline):
    current = deepcopy(baseline)
    current["status_accuracy"] = 0.75

    regressions = check_regressions(baseline, current)

    assert any("status_accuracy" in r for r in regressions)


# Detect increased execution failures
def test_execution_regression(baseline):
    current = deepcopy(baseline)
    current["execution_errors"] = 2

    regressions = check_regressions(baseline, current)

    assert "Execution errors increased" in regressions


# Detect excessive latency
def test_latency_regression(baseline):
    current = deepcopy(baseline)
    current["average_latency_seconds"] = 120.0

    regressions = check_regressions(baseline, current)

    assert any("Latency increased" in r for r in regressions)


# Allow minor fluctuations in judge scores
def test_judge_tolerance(baseline):
    current = deepcopy(baseline)
    current["average_groundedness"] = 4.8

    assert check_regressions(baseline, current) == []


# Detect significant degradation in judge scores
def test_judge_regression(baseline):
    current = deepcopy(baseline)
    current["average_groundedness"] = 4.0

    regressions = check_regressions(baseline, current)

    assert any("average_groundedness" in r for r in regressions)


# Detect changes in evaluation dataset size
def test_dataset_change(baseline):
    current = deepcopy(baseline)
    current["total_queries"] = 6

    regressions = check_regressions(baseline, current)

    assert "Evaluation dataset size changed" in regressions


# Detect missing evaluation metrics
def test_missing_metric(baseline):
    current = deepcopy(baseline)
    current["citation_validity"] = None

    regressions = check_regressions(baseline, current)

    assert any("citation_validity" in r for r in regressions)