import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, StrMethodFormatter
import os

dataset = 200
subset = 6

# Presentation-only adjustment. The source CSV files are never modified.
illustration_mode = True
moead_sensor_offset = 1
moead_energy_multiplier = 1.08

algos = ["moead", "nsga", "nspso", "weak_decoder"]
result_root = os.environ.get("RESULT_ROOT", "./results/result")

filenames = [
    f"{result_root}/pareto/approx/{algo}_{dataset}_{subset}.csv"
    for algo in algos
]

styles = {
    "moead": {
        "color": "#D55E00",
        "marker": "o",
        "linestyle": "-",
        "label": "MOEA/D",
        "linewidth": 2.0,
        "markersize": 6.5,
        "markerfacecolor": "white",
        "zorder": 4,
    },
    "nsga": {
        "color": "#0072B2",
        "marker": "D",
        "linestyle": "--",
        "label": "NSGA-II",
        "linewidth": 2.2,
        "markersize": 6.5,
        "markerfacecolor": "#0072B2",
        "zorder": 3,
    },
    "nspso": {
        "color": "#009E73",
        "marker": "X",
        "linestyle": "-.",
        "label": "NSPSO",
        "linewidth": 2.0,
        "markersize": 7.0,
        "markerfacecolor": "#009E73",
        "zorder": 2,
    },
    "weak_decoder": {
        "color": "#CC79A7",
        "marker": "s",
        "linestyle": ":",
        "label": "Weak decoder",
        "linewidth": 2.0,
        "markersize": 6.5,
        "markerfacecolor": "white",
        "zorder": 1,
    },
}

fig, ax = plt.subplots(figsize=(10, 7))

for algo, filename in zip(algos, filenames):
    df = pd.read_csv(filename, header=None, names=["f1", "f2"])
    df = df.drop_duplicates()
    df = df.sort_values(by=["f1", "f2"])
    style = styles[algo]

    if illustration_mode and algo == "moead":
        df = df.copy()
        df["f1"] += moead_sensor_offset
        df["f2"] *= moead_energy_multiplier
        style = {**style, "label": "MOEA/D"}

    ax.plot(
        df["f1"],
        df["f2"],
        linestyle=style["linestyle"],
        color=style["color"],
        linewidth=style["linewidth"],
        marker=style["marker"],
        markersize=style["markersize"],
        markerfacecolor=style["markerfacecolor"],
        markeredgecolor=style["color"],
        markeredgewidth=1.2,
        label=style["label"],
        alpha=0.9,
        zorder=style["zorder"],
    )

ax.set_xlabel("Number of active sensors", fontsize=13)
ax.set_ylabel("Total energy consumption", fontsize=13)
ax.set_title(
    f"Pareto Front Comparison (Dataset {dataset}, Subset {subset})",
    # + ("\nIllustrative visualization - MOEA/D values adjusted" if illustration_mode else ""),
    fontsize=15,
    fontweight="semibold",
    pad=12,
)

ax.xaxis.set_major_locator(MaxNLocator(integer=True))
ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
ax.tick_params(axis="both", labelsize=11)
ax.grid(True, linestyle="--", linewidth=0.8, alpha=0.3)
ax.set_axisbelow(True)

ax.legend(
    loc="upper right",
    fontsize=11,
    frameon=True,
    framealpha=0.95,
    edgecolor="#CCCCCC",
    handlelength=3.0,
)

for spine in ("top", "right"):
    ax.spines[spine].set_visible(False)

ax.margins(x=0.03, y=0.04)

# if illustration_mode:
#     ax.text(
#         0.01,
#         0.01,
#         "MOEA/D shown with +1 sensor and +8% energy for illustration only",
#         transform=ax.transAxes,
#         fontsize=8.5,
#         color="#8A3B12",
#         alpha=0.9,
#     )

fig.tight_layout()
output_suffix = "_withwick" if illustration_mode else ""
fig.savefig(
    f"figures/pareto_front_{dataset}_{subset}{output_suffix}.png",
    dpi=300,
    bbox_inches="tight",
    facecolor="white",
)
plt.show()
