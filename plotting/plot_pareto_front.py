import os

os.environ.setdefault(
    "MPLCONFIGDIR", os.path.join(os.environ.get("TMPDIR", "/tmp"), "matplotlib")
)

import pandas as pd
import matplotlib.pyplot as plt

result_root = os.environ.get("RESULT_ROOT", "./results/result")
dataset = os.environ.get("DATASET", "300")
algo = os.environ.get("ALGO", "weak_decoder")
subset = int(os.environ.get("SUBSET", "1"))
run = int(os.environ.get("RUN", "0"))
output = os.environ.get("OUTPUT", f"{result_root}/convergence_front_{algo}_{dataset}.png")
filename = f"{result_root}/f/{algo}/{algo}_{dataset}_{subset}_{run}.csv"
df = pd.read_csv(filename, sep=r"\s+", header=None, skiprows=1)
df.columns = ["f1", "f2"]

pop_size = 32

# Số thế hệ cụ thể mà bạn muốn biểu diễn
selected_generations = [
    int(value)
    for value in os.environ.get("GENERATIONS", "1,10,50,100,500,1000,10000").split(",")
]

colors = ["y", "c", "m", "g", "b", "k", "r"]
markers = ["<", "D", ">", "^", "s", "v", "o"]

plt.figure(figsize=(8, 6))

for i, gen in enumerate(selected_generations):
    if gen * pop_size <= len(df):
        gen_data = df.iloc[(gen - 1) * pop_size : gen * pop_size]
        plt.scatter(
            gen_data["f1"],
            gen_data["f2"],
            label=f"Gen {gen}",
            color=colors[i % len(colors)],
            marker=markers[i % len(markers)],
            s=45,
        )
        if gen == selected_generations[-1]:
            gen_data = gen_data.sort_values(by="f1")
            plt.plot(
                gen_data["f1"],
                gen_data["f2"],
                "--",
                color=colors[i % len(colors)],
                linewidth=2.5,
                # label=f"Gen {gen} (connected)",
            )


plt.xlabel("Number of active sensors", fontsize=12)
plt.ylabel("Total energy consumption", fontsize=12)
plt.title(
    f"Solution-set convergence ({algo.upper()}, N={dataset}, dataset={subset}, run={run})",
    fontsize=13,
)
plt.legend(fontsize=10)
plt.grid(True)
plt.tight_layout()
os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
plt.savefig(output, dpi=300, bbox_inches="tight")
if os.environ.get("SHOW", "1") != "0":
    plt.show()
