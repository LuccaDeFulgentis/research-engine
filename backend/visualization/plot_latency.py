import json

import numpy as np
import matplotlib.pyplot as plt

from visualization.config import (
    EVALUATION_DIR,
    configure_style,
    save_figure
)


# Load individual agent evaluation results
def load_results():
    with open(EVALUATION_DIR / "agent_results.json",
              encoding="utf-8") as file:
        return json.load(file)


# Visualize execution latency
def plot_latency(results):
    labels = [f"Q{r['id']}" for r in results]

    latencies = [
        r.get("metrics", {}).get("latency_seconds", np.nan)
        for r in results
    ]

    colors = [
        "#2563EB"
        if r.get("metrics", {}).get("status") == "completed"
        else "#F59E0B"
        for r in results
    ]

    fig, ax = plt.subplots()

    bars = ax.bar(labels, latencies, color=colors)

    for bar, latency in zip(bars, latencies):
        if np.isnan(latency):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                2,
                "Failed",
                ha="center",
                color="#DC2626"
            )
        else:
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                latency + 2,
                f"{latency:.1f}s",
                ha="center"
            )

    average = np.nanmean(latencies)

    ax.axhline(
        average,
        linestyle="--",
        color="#64748B",
        label=f"Average: {average:.1f}s"
    )

    ax.set_title("Agent Execution Latency")
    ax.set_ylabel("Seconds")
    ax.set_ylim(0, np.nanmax(latencies) * 1.2)
    ax.grid(axis="x", visible=False)
    ax.legend()

    fig.tight_layout()
    save_figure(fig, "agent_latency.png")


# Visualize retrieval and generation attempts
def plot_attempts(results):
    labels = [f"Q{r['id']}" for r in results]

    retrieval = [
        r.get("metrics", {}).get("retrieval_attempts", np.nan)
        for r in results
    ]

    generation = [
        r.get("metrics", {}).get("generation_attempts", np.nan)
        for r in results
    ]

    x = np.arange(len(results))
    width = 0.35

    fig, ax = plt.subplots()

    ax.bar(
        x - width / 2,
        retrieval,
        width,
        label="Retrieval Attempts",
        color="#2563EB"
    )

    ax.bar(
        x + width / 2,
        generation,
        width,
        label="Generation Attempts",
        color="#14B8A6"
    )

    for i, result in enumerate(results):
        if "metrics" not in result:
            ax.text(i, 0.1, "Failed",
                    ha="center", color="#DC2626")

    ax.set_title("Agent Retrieval and Generation Attempts")
    ax.set_ylabel("Attempts")
    ax.set_xticks(x, labels)
    ax.set_yticks(range(4))
    ax.set_ylim(0, 4)
    ax.grid(axis="x", visible=False)
    ax.legend()

    fig.tight_layout()
    save_figure(fig, "agent_attempts.png")


if __name__ == "__main__":
    configure_style()
    results = load_results()

    plot_latency(results)
    plot_attempts(results)