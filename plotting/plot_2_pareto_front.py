import pandas as pd
import matplotlib.pyplot as plt
import os

dataset = 200
algos = ["nsga", "weak_decoder"]
subset = 5
result_root = os.environ.get("RESULT_ROOT", "./results/result")

filenames = [
    f"{result_root}/pareto/approx/{algo}_{dataset}_{subset}.csv"
    for algo in algos
]

labels = ["RDC-NSGA-II", "Common-radius decoder"]
colors = ["#0072B2", "#CC79A7"]
markers = ["D", "s"]
lines = ["--", ":"]
plt.figure(figsize=(10, 9))

for i, filename in enumerate(filenames):
    df = pd.read_csv(filename, header=None, names=["f1", "f2"])
    plt.scatter(
        df["f1"],
        df["f2"],
        label=labels[i],
        color=colors[i],
        marker=markers[i],
        s=70,
    )
    plt.plot(
        df["f1"],
        df["f2"],
        lines[i],
        color=colors[i],
        linewidth=2.5,
    )

plt.xlabel("Number of active sensors", fontsize=14)
plt.ylabel("Total energy consumption", fontsize=14)
plt.legend(fontsize=19)
plt.grid(True)
plt.tight_layout()
plt.savefig(
    f"figures/pareto_front_nsga_vs_weak_decoder_{dataset}_{subset}.png",
    dpi=300,
    bbox_inches="tight",
)
plt.show()
