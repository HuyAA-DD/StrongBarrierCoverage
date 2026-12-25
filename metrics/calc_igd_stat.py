import numpy as np
import pandas as pd

run_start = 0
run_end = 10
num_subdatasets = 10

base_link = "./results/result/pareto"
datasets = ["100", "150", "200", "250", "300"]
algorithms = {
    "moead": "MOEA/D",
    "nsga": "RDC-NSGA-II",
    "nspso": "NSPSO",
    "weak_decoder": "Weak decoder",
}


def calculate_igd(approx_front, reference_front):
    """
    IGD: với mỗi điểm trong reference front,
    tìm khoảng cách gần nhất đến approximate front.
    IGD càng nhỏ càng tốt.
    """
    distances = []

    for point in reference_front:
        min_distance = np.min(
            np.linalg.norm(approx_front - point, axis=1)
        )
        distances.append(min_distance)

    return np.mean(distances)


def normalize(data, min_vals, max_vals):
    denom = max_vals - min_vals
    denom[denom == 0] = 1.0
    return (data - min_vals) / denom


def load_data(file):
    data = pd.read_csv(file, header=None, delimiter=",")
    data.drop_duplicates(inplace=True)
    return data.values.astype(float)


def calculate_statistics(values):
    values = np.array(values)

    mean_value = np.mean(values)
    std_value = np.std(values)

    # Với IGD: càng nhỏ càng tốt
    best_value = np.min(values)
    worst_value = np.max(values)

    return mean_value, std_value, best_value, worst_value


results = []

for dataset in datasets:
    print(f"Processing dataset {dataset}...")

    igd_values = {algorithm: [] for algorithm in algorithms}

    for i in range(num_subdatasets):
        true_pareto_front = load_data(
            f"{base_link}/approx/{dataset}_{i}.csv"
        )

        min_vals = np.min(true_pareto_front, axis=0)
        max_vals = np.max(true_pareto_front, axis=0)

        norm_true_pareto_front = normalize(
            true_pareto_front,
            min_vals,
            max_vals
        )

        for run in range(run_start, run_end):
            try:
                for algorithm in algorithms:
                    pareto_front = load_data(
                        f"{base_link}/{algorithm}/"
                        f"{algorithm}_{dataset}_{i}_{run}.csv"
                    )
                    normalized_front = normalize(
                        pareto_front, min_vals, max_vals
                    )
                    igd_values[algorithm].append(
                        calculate_igd(
                            normalized_front, norm_true_pareto_front
                        )
                    )

            except Exception as e:
                print(f"Lỗi ở dataset={dataset}, subdataset={i}, run={run}")
                print(e)

    row = {"Dataset": dataset}
    for algorithm, label in algorithms.items():
        mean, std, best, worst = calculate_statistics(igd_values[algorithm])
        row[f"{label} Mean"] = mean
        row[f"{label} Std"] = std
        row[f"{label} Best"] = best
        row[f"{label} Worst"] = worst
    results.append(row)


df = pd.DataFrame(results)

print("\n===== IGD summary by dataset =====")
print(df)

df.to_csv("results/summary/igd_summary_by_dataset.csv", index=False)
