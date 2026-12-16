import matplotlib.pyplot as plt

from visualization.config import configure_style, save_figure


# Compare cross-encoder training experiments
def plot_finetuning():
    configure_style()

    experiments = [
        "Pretrained Baseline",
        "V1: 3 Epochs",
        "V2: 1 Epoch",
        "V3: Reduced LR",
        "V4: Random Negatives"
    ]

    scores = [0.33571, 0.19693, 0.25863, 0.24704, 0.30379]

    colors = ["#14B8A6"] + ["#2563EB"] * 4

    fig, ax = plt.subplots()

    bars = ax.barh(experiments, scores, color=colors)

    ax.bar_label(bars, fmt="%.4f", padding=5)

    ax.axvline(
        scores[0],
        linestyle="--",
        color="#64748B",
        label="Pretrained Baseline"
    )

    ax.set_title("Cross-Encoder Fine-Tuning — BEIR NFCorpus")
    ax.set_xlabel("NDCG@5")
    ax.set_xlim(0, 0.40)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.legend(loc="lower right")

    fig.tight_layout()
    save_figure(fig, "finetuning_performance.png")


if __name__ == "__main__":
    plot_finetuning()