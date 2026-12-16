import numpy as np
import matplotlib.pyplot as plt

from visualization.config import configure_style, save_figure


# Compare retrieval methods
def plot_retrieval():
    configure_style()

    methods = ["Semantic", "BM25", "Hybrid", "Hybrid + Reranking"]
    precision = [0.48, 0.50, 0.52, 0.64]
    mrr = [0.7333, 0.7333, 0.8333, 0.85]

    x = np.arange(len(methods))
    width = 0.35

    fig, ax = plt.subplots()

    bars1 = ax.bar(x - width / 2, precision, width,
                   label="Precision@5", color="#2563EB")

    bars2 = ax.bar(x + width / 2, mrr, width,
                   label="MRR", color="#14B8A6")

    ax.bar_label(bars1, fmt="%.3f", padding=4)
    ax.bar_label(bars2, fmt="%.3f", padding=4)

    ax.set_title("Retrieval Performance Comparison")
    ax.set_ylabel("Score")
    ax.set_xticks(x, methods)
    ax.set_ylim(0, 1)
    ax.legend(loc="upper left")
    ax.grid(axis="x", visible=False)

    fig.tight_layout()
    save_figure(fig, "retrieval_performance.png")


if __name__ == "__main__":
    plot_retrieval()