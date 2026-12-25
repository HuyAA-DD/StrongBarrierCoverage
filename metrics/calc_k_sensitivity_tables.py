import os

import numpy as np
import pandas as pd
from pygmo import hypervolume


DATASET_SIZES = [100, 150, 200, 250, 300]
RUNS = range(10)
SUBDATASET = 0
POP_SIZE = 32
MAX_GENERATION = 10000

SETTINGS = {
    1.5: "results/result_0.5_1.0_1.5",
    2.0: "results/result",
    2.5: "results/result_0.5_1.0_2.5",
    3.0: "results/result_0.5_1.0_3.0",
}

ALGORITHMS = {
    "moead": "MOEA/D",
    "nsga": "RDC-NSGA-II",
    "nspso": "NSPSO",
}


def is_pareto_efficient(costs):
    is_efficient = np.arange(costs.shape[0])
    n_points = costs.shape[0]
    next_point_index = 0

    while next_point_index < len(costs):
        nondominated_point_mask = np.any(costs < costs[next_point_index], axis=1)
        nondominated_point_mask[next_point_index] = True
        is_efficient = is_efficient[nondominated_point_mask]
        costs = costs[nondominated_point_mask]
        next_point_index = np.sum(nondominated_point_mask[:next_point_index]) + 1

    is_efficient_mask = np.zeros(n_points, dtype=bool)
    is_efficient_mask[is_efficient] = True
    return is_efficient_mask


def load_trace(path):
    data = pd.read_csv(path, header=None, sep=r"\s+")
    z_nad = data.iloc[0].to_numpy().astype(float)
    values = data.iloc[1:].values.astype(float)
    return z_nad, values


def final_hv(path):
    z_nad, values = load_trace(path)
    start_idx = (MAX_GENERATION - 1) * POP_SIZE
    end_idx = MAX_GENERATION * POP_SIZE
    front = values[start_idx:end_idx]
    if len(front) == 0:
        front = values[-POP_SIZE:]

    normalized = []
    for point in front:
        f1 = point[0] / z_nad[0]
        f2 = point[1] / z_nad[1]
        if f1 <= 1.0 and f2 <= 1.0:
            normalized.append([f1, f2])

    if not normalized:
        return 0.0
    return hypervolume(normalized).compute([1, 1])


def load_front(path):
    data = pd.read_csv(path, header=None, delimiter=",")
    data.drop_duplicates(inplace=True)
    return data.values.astype(float)


def normalize(data, min_vals, max_vals):
    denom = max_vals - min_vals
    denom[denom == 0] = 1.0
    return (data - min_vals) / denom


def calculate_igd(approx_front, reference_front):
    distances = []
    for point in reference_front:
        distances.append(np.min(np.linalg.norm(approx_front - point, axis=1)))
    return np.mean(distances)


def reference_front(root, dataset_size):
    all_points = []
    for algorithm in ALGORITHMS:
        for run in RUNS:
            path = (
                f"{root}/pareto/{algorithm}/"
                f"{algorithm}_{dataset_size}_{SUBDATASET}_{run}.csv"
            )
            all_points.append(load_front(path))

    points = np.unique(np.vstack(all_points), axis=0)
    return points[is_pareto_efficient(points)]


hv_rows = []
igd_rows = []

for k_value, root in SETTINGS.items():
    if not os.path.isdir(root):
        raise FileNotFoundError(root)

    for dataset_size in DATASET_SIZES:
        hv_row = {"k": k_value, "Dataset": dataset_size}
        igd_row = {"k": k_value, "Dataset": dataset_size}

        ref = reference_front(root, dataset_size)
        min_vals = np.min(ref, axis=0)
        max_vals = np.max(ref, axis=0)
        norm_ref = normalize(ref, min_vals, max_vals)

        for algorithm, label in ALGORITHMS.items():
            hv_values = []
            igd_values = []

            for run in RUNS:
                f_path = (
                    f"{root}/f/{algorithm}/"
                    f"{algorithm}_{dataset_size}_{SUBDATASET}_{run}.csv"
                )
                p_path = (
                    f"{root}/pareto/{algorithm}/"
                    f"{algorithm}_{dataset_size}_{SUBDATASET}_{run}.csv"
                )

                hv_values.append(final_hv(f_path))

                front = load_front(p_path)
                norm_front = normalize(front, min_vals, max_vals)
                igd_values.append(calculate_igd(norm_front, norm_ref))

            hv_values = np.asarray(hv_values)
            igd_values = np.asarray(igd_values)
            hv_row[f"{label} Mean"] = np.mean(hv_values)
            hv_row[f"{label} Std"] = np.std(hv_values)
            igd_row[f"{label} Mean"] = np.mean(igd_values)
            igd_row[f"{label} Std"] = np.std(igd_values)

        hv_rows.append(hv_row)
        igd_rows.append(igd_row)


hv_summary = pd.DataFrame(hv_rows)
igd_summary = pd.DataFrame(igd_rows)

hv_summary.to_csv("results/summary/k_sensitivity_hv_summary.csv", index=False)
igd_summary.to_csv("results/summary/k_sensitivity_igd_summary.csv", index=False)

print("===== HV =====")
print(hv_summary.to_string(index=False))
print("\n===== IGD =====")
print(igd_summary.to_string(index=False))
