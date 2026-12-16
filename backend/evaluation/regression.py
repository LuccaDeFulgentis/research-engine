import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
BASELINE_PATH = BASE_DIR / "agent_baseline.json"
SUMMARY_PATH = BASE_DIR / "agent_summary.json"

# Metrics where higher values indicate better performance
QUALITY_METRICS = {
    "status_accuracy": 0.0,
    "abstention_accuracy": 0.0,
    "citation_validity": 0.0,
    "judge_coverage": 0.0,
    "average_groundedness": 0.5,
    "average_relevance": 0.5,
    "average_completeness": 0.5
}

# Maximum acceptable increase in latency
LATENCY_TOLERANCE = 0.20


# Load evaluation metrics
def load_json(path):
    with open(path, encoding="utf-8") as file:
        return json.load(file)


# Compare current performance against the baseline
def check_regressions(baseline, current):
    regressions = []

    if current["total_queries"] != baseline["total_queries"]:
        regressions.append("Evaluation dataset size changed")

    for metric, tolerance in QUALITY_METRICS.items():
        previous = baseline.get(metric)
        actual = current.get(metric)

        if previous is None or actual is None:
            regressions.append(f"{metric}: missing metric")
            continue

        if actual < previous - tolerance:
            regressions.append(
                f"{metric}: decreased from {previous} to {actual}"
            )

    # Check execution reliability
    if current["execution_errors"] > baseline["execution_errors"]:
        regressions.append("Execution errors increased")

    # Check workflow latency
    previous_latency = baseline["average_latency_seconds"]
    current_latency = current["average_latency_seconds"]

    if previous_latency is None or current_latency is None:
        regressions.append("Missing latency metrics")

    elif current_latency > previous_latency * (1 + LATENCY_TOLERANCE):
        regressions.append(
            f"Latency increased from {previous_latency}s "
            f"to {current_latency}s"
        )

    return regressions


# Run regression checks and return an exit code
def main():
    baseline = load_json(BASELINE_PATH)
    current = load_json(SUMMARY_PATH)

    regressions = check_regressions(baseline, current)

    if regressions:
        print("Regression checks failed:")

        for regression in regressions:
            print(f"- {regression}")

        sys.exit(1)

    print("All regression checks passed")
    sys.exit(0)


if __name__ == "__main__":
    main()