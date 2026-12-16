import json
import time

from pathlib import Path
from agents.graph import build_graph
from evaluation.agent_metrics import evaluate_workflow
from evaluation.judge import judge_report


BASE_DIR = Path(__file__).resolve().parent
QUERIES_PATH = BASE_DIR / "agent_queries.json"
RESULTS_PATH = BASE_DIR / "agent_results.json"


# Load evaluation questions
def load_queries():
    with open(QUERIES_PATH, encoding="utf-8") as file:
        return json.load(file)


# Execute and evaluate a research workflow
def evaluate_query(graph, item):
    query = item["query"]

    print(f"\nEvaluating query {item['id']}: {query}")

    start = time.perf_counter()

    result = graph.invoke({
        "query": query,
        "limit": 5,
        "attempts": 0,
        "retrieval_attempts": 0,
        "errors": []
    })

    latency = time.perf_counter() - start

    # Calculate deterministic metrics
    metrics = evaluate_workflow(
        result,
        item["expected_status"],
        latency
    )

    # Evaluate report quality
    judge = None
    judge_error = None

    if result.get("report"):
        try:
            judge = judge_report(
                query,
                result["report"],
                result.get("results", [])
            )

        except Exception as error:
            judge_error = str(error)
            print(f"Judge failed: {error}")

    evaluation = {
        "id": item["id"],
        "query": query,
        "category": item["category"],
        "metrics": metrics,
        "judge": judge,
        "judge_error": judge_error,
        "report": result.get("report"),
        "publications": result.get("results", []),
        "errors": result.get("errors", [])
    }

    print(json.dumps(metrics, indent=2))

    if judge:
        print(json.dumps(judge, indent=2))

    return evaluation


# Save evaluation results
def save_results(results):
    with open(RESULTS_PATH, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=2)


# Execute the complete evaluation dataset
def run_evaluation():
    queries = load_queries()
    graph = build_graph()
    results = []

    for item in queries:
        try:
            evaluation = evaluate_query(graph, item)
            results.append(evaluation)

        except Exception as error:
            print(f"Evaluation failed: {error}")

            results.append({
                "id": item["id"],
                "query": item["query"],
                "category": item["category"],
                "error": str(error)
            })

        # Preserve results after every evaluation
        save_results(results)

    print(f"\nEvaluated {len(results)} queries")
    print(f"Results saved to: {RESULTS_PATH}")


if __name__ == "__main__":
    run_evaluation()