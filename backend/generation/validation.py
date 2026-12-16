# Validate research report
def validate_report(report, results, query):
    errors = []

    # Support serialized and original retrieval results
    valid_pmids = {
        str(result["pmid"]) if isinstance(result, dict)
        else str(result[0].pmid)
        for result in results
    }

    # Check summary
    if report.summary.strip().lower() == query.strip().lower():
        errors.append("Summary repeats the research question")

    # Check citations
    sections = (
        report.findings
        + report.limitations
        + report.conflicting_evidence
    )

    for finding in sections:
        if not finding.citations:
            errors.append(f"Missing citation: {finding.claim}")

        for citation in finding.citations:
            if citation not in valid_pmids:
                errors.append(f"Invalid citation: {citation}")

    # Check conflicting evidence
    for finding in report.conflicting_evidence:
        if len(set(finding.citations)) < 2:
            errors.append(
                "Conflicting evidence requires multiple publications"
            )

    return errors