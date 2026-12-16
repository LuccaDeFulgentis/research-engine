# Extract all citations from a research report
def extract_citations(report):
    citations = []

    for section in [
        "findings",
        "limitations",
        "conflicting_evidence"
    ]:
        for item in report.get(section, []):
            citations.extend(item.get("citations", []))

    return citations


# Calculate the proportion of valid citations
def citation_validity(report, publications):
    if not report:
        return None

    citations = extract_citations(report)

    if not citations:
        return 0.0

    valid_pmids = {
        str(paper["pmid"])
        for paper in publications
    }

    valid_count = sum(
        citation in valid_pmids
        for citation in citations
    )

    return valid_count / len(citations)


# Evaluate deterministic workflow metrics
def evaluate_workflow(result, expected_status, latency):
    return {
        "status": result.get("status"),
        "expected_status": expected_status,
        "status_correct": (
            result.get("status") == expected_status
        ),
        "citation_validity": citation_validity(
            result.get("report"),
            result.get("results", [])
        ),
        "retrieval_attempts": result.get(
            "retrieval_attempts", 0
        ),
        "generation_attempts": result.get(
            "attempts", 0
        ),
        "latency_seconds": round(latency, 3)
    }