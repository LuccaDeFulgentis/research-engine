import json

import matplotlib.pyplot as plt

from visualization.config import (
    EVALUATION_DIR,
    configure_style,
    save_figure
)


# Load aggregated evaluation metrics
def load_summary():
    with open(EVALUATION_DIR / "agent_summary.json",
              encoding="utf-8") as file:
        return json.load(file)


# Visualize workflow reliability
def plot_reliability(summary):
    metrics = {
        "Outcome Accuracy": summary["status_accuracy"],
        "Citation Validity": summary["citation_validity"],
        "Abstention Accuracy": summary["abstention_accuracy"],
        "Judge Coverage": summary["judge_coverage"]
    }

    fig, ax = plt.subplots()

    bars = ax.barh(
        list(metrics.keys()),
        list(metrics.values()),
        color="#2563EB"
    )

    ax.bar_label(
        bars,
        labels=[f"{v:.1%}" for v in metrics.values()],
        padding=5
    )

    ax.set_title("Agent Workflow Reliability")
    ax.set_xlim(0, 1.15)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)

    fig.tight_layout()
    save_figure(fig, "agent_reliability.png")


# Visualize LLM-judged report quality
def plot_quality(summary):
    metrics = {
        "Groundedness": summary["average_groundedness"],
        "Relevance": summary["average_relevance"],
        "Completeness": summary["average_completeness"]
    }

    fig, ax = plt.subplots()

    bars = ax.barh(
        list(metrics.keys()),
        list(metrics.values()),
        color="#14B8A6"
    )

    ax.bar_label(bars, fmt="%.1f", padding=5)

    ax.set_title(
        f"LLM-Judged Report Quality "
        f"(n={summary['judged_reports']})"
    )

    ax.set_xlabel("Judge Score")
    ax.set_xlim(0, 5.6)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)

    fig.tight_layout()
    save_figure(fig, "agent_quality.png")


if __name__ == "__main__":
    configure_style()
    summary = load_summary()

    plot_reliability(summary)
    plot_quality(summary)