import os

import numpy as np
import pandas as pd
from pygmo import hypervolume


DATASET_SIZES = [100, 150, 200, 250, 300]
NUM_SUBDATASETS = 10
NUM_RUNS = 10
REFERENCE_POINT = np.array([1.0, 1.0])
RESULT_ROOT = os.environ.get("RESULT_ROOT", "./results/result")

ALGORITHMS = {
    "moead": "MOEA/D",
    "nsga": "RDC-NSGA-II",
    "nspso": "NSPSO",
    "weak_decoder": "Weak decoder",
}


def load_front(path):
    data = pd.read_csv(path, header=None).values.astype(float)
    return np.unique(data, axis=0)


def normalize(front, ideal, nadir):
    scale = nadir - ideal
    scale[scale == 0] = 1.0
    return (front - ideal) / scale


def calculate_hv(front, ideal, nadir):
    normalized = normalize(front, ideal, nadir)
    inside_reference = np.all(normalized <= REFERENCE_POINT, axis=1)
    normalized = normalized[inside_reference]

    if len(normalized) == 0:
        return 0.0

    return hypervolume(normalized).compute(REFERENCE_POINT)


def calculate_statistics(values):
    values = np.asarray(values)

    if len(values) == 0:
        return np.nan, np.nan, np.nan, np.nan

    return (
        np.mean(values),
        np.std(values),
        np.max(values),
        np.min(values),
    )


rows = []

for dataset_size in DATASET_SIZES:
    values = {algorithm: [] for algorithm in ALGORITHMS}

    for subdataset in range(NUM_SUBDATASETS):
        fronts = {}
        all_points = []

        for algorithm in ALGORITHMS:
            for run in range(NUM_RUNS):
                front_path = (
                    f"{RESULT_ROOT}/pareto/{algorithm}/"
                    f"{algorithm}_{dataset_size}_{subdataset}_{run}.csv"
                )

                try:
                    front = load_front(front_path)
                    fronts[(algorithm, run)] = front
                    all_points.append(front)
                except Exception as exc:
                    print(f"Error loading front: {front_path}")
                    print(exc)

        if not all_points:
            print(f"No fronts found for dataset {dataset_size}_{subdataset}")
            continue

        all_points = np.vstack(all_points)
        ideal = np.min(all_points, axis=0)
        nadir = np.max(all_points, axis=0)

        for algorithm in ALGORITHMS:
            for run in range(NUM_RUNS):
                front = fronts.get((algorithm, run))
                if front is None:
                    continue

                values[algorithm].append(calculate_hv(front, ideal, nadir))

    row = {"Dataset": dataset_size}
    for algorithm, label in ALGORITHMS.items():
        mean_hv, std_hv, best_hv, worst_hv = calculate_statistics(
            values[algorithm]
        )
        row[f"{label} Mean"] = mean_hv
        row[f"{label} Std"] = std_hv
        row[f"{label} Best"] = best_hv
        row[f"{label} Worst"] = worst_hv

    rows.append(row)


summary = pd.DataFrame(rows)
print(summary)
summary.to_csv("results/summary/hv_summary_shared.csv", index=False)
