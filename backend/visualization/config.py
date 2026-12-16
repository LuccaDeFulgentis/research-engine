from pathlib import Path

import matplotlib.pyplot as plt

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent

EVALUATION_DIR = BACKEND_DIR / "evaluation"
RESULTS_DIR = BACKEND_DIR / "eval_results"
ASSETS_DIR = ROOT_DIR / "assets"

ASSETS_DIR.mkdir(exist_ok=True)

# Configure consistent chart styling
def configure_style():
    plt.style.use("default")

    plt.rcParams.update({
        "figure.figsize": (10, 5),
        "figure.dpi": 150,
        "font.size": 11,
        "axes.titlesize": 15,
        "axes.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.alpha": 0.2,
        "savefig.dpi": 300,
        "savefig.bbox": "tight"
    })


# Save and close a figure
def save_figure(fig, filename):
    path = ASSETS_DIR / filename
    fig.savefig(path, facecolor="white")
    plt.close(fig)

    print(f"Saved: {path}")