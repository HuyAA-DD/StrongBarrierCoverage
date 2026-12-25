import pandas as pd
import matplotlib.pyplot as plt

algorithms = {
    "nsga": ("RDC-NSGA-II", "blue", "o"),
    "moead": ("MOEA/D", "red", "D"),
    "nspso": ("NSPSO", "green", "^"),
    "weak_decoder": ("Weak decoder", "magenta", "s"),
}

plt.figure(figsize=(10, 6))
columns = ["pop_size", "max_gen", "dataset", "run", "runtime"]
for algorithm, (label, color, marker) in algorithms.items():
    data = pd.read_csv(f"results/result/{algorithm}_time.csv", header=None)
    data.columns = columns
    data["prefix"] = data["dataset"].str.strip().str.split("_").str[0]
    average = data.groupby("prefix")["runtime"].mean().reset_index()
    plt.plot(
        average["prefix"],
        average["runtime"],
        marker=marker,
        color=color,
        label=label,
        markersize=9,
    )

plt.xlabel("Number of sensors", fontsize=14)
plt.ylabel("Mean run time (s)", fontsize=14)
plt.legend(fontsize=14)
plt.grid()
plt.show()
