import json
from pathlib import Path
from statistics import mean

BASE_DIR = Path(__file__).resolve().parent
RESULTS_PATH = BASE_DIR / "agent_results.json"
SUMMARY_PATH = BASE_DIR / "agent_summary.json"


# Load individual evaluation results
def load_results():
    with open(RESULTS_PATH, encoding="utf-8") as file:
        return json.load(file)


# Calculate an average while excluding missing values
def average(values):
    valid = [value for value in values if value is not None]
    return round(mean(valid), 4) if valid else None


# Aggregate workflow and report quality metrics
def aggregate_metrics(results):
    total = len(results)

    metrics = [
        result["metrics"]
        for result in results
        if "metrics" in result
    ]

    judges = [
        result["judge"]
        for result in results
        if result.get("judge") is not None
    ]

    correct = sum(
        metric["status_correct"] for metric in metrics
    )

    completed = sum(
        metric["status"] == "completed"
        for metric in metrics
    )

    abstentions = [
        metric for metric in metrics
        if metric["expected_status"] == "insufficient_evidence"
    ]

    correct_abstentions = sum(
        metric["status_correct"] for metric in abstentions
    )

    return {
        "total_queries": total,
        "successful_executions": len(metrics),
        "execution_errors": total - len(metrics),
        "completed_reports": completed,
        "status_accuracy": round(correct / total, 4) if total else None,
        "abstention_accuracy": (
            round(correct_abstentions / len(abstentions), 4)
            if abstentions else None
        ),
        "citation_validity": average([
            metric["citation_validity"] for metric in metrics
        ]),
        "average_latency_seconds": average([
            metric["latency_seconds"] for metric in metrics
        ]),
        "average_retrieval_attempts": average([
            metric["retrieval_attempts"] for metric in metrics
        ]),
        "average_generation_attempts": average([
            metric["generation_attempts"] for metric in metrics
        ]),
        "judged_reports": len(judges),
        "judge_coverage": (
            round(len(judges) / completed, 4)
            if completed else None
        ),
        "average_groundedness": average([
            judge["groundedness"] for judge in judges
        ]),
        "average_relevance": average([
            judge["relevance"] for judge in judges
        ]),
        "average_completeness": average([
            judge["completeness"] for judge in judges
        ]),
        "unsupported_claims": sum(
            len(judge["unsupported_claims"]) for judge in judges
        )
    }


# Save and display aggregate evaluation results
def main():
    results = load_results()
    summary = aggregate_metrics(results)

    with open(SUMMARY_PATH, "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=2)

    print(json.dumps(summary, indent=2))
    print(f"\nSummary saved to: {SUMMARY_PATH}")


if __name__ == "__main__":
    main()