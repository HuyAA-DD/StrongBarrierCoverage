import os

import numpy as np
import pandas as pd
from pygmo import hypervolume


DATASET_SIZES = [100, 150, 200, 250, 300]
NUM_SUBDATASETS = 10
NUM_RUNS = 10
REFERENCE_POINT = np.array([1.1, 1.1])
RESULT_ROOT = os.environ.get("RESULT_ROOT", "./results/result")
ALGORITHMS = {
    "nsga": "RDC-NSGA-II",
    "weak_decoder": "Common-Radius NSGA-II",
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


rows = []

for dataset_size in DATASET_SIZES:
    values = {algorithm: [] for algorithm in ALGORITHMS}

    for subdataset in range(NUM_SUBDATASETS):
        reference_front = load_front(
            f"{RESULT_ROOT}/pareto/approx/{dataset_size}_{subdataset}.csv"
        )
        ideal = np.min(reference_front, axis=0)
        nadir = np.max(reference_front, axis=0)

        for run in range(NUM_RUNS):
            for algorithm in ALGORITHMS:
                front = load_front(
                    f"{RESULT_ROOT}/pareto/{algorithm}/"
                    f"{algorithm}_{dataset_size}_{subdataset}_{run}.csv"
                )
                values[algorithm].append(
                    calculate_hv(front, ideal, nadir)
                )

    row = {"Dataset": dataset_size}
    for algorithm, label in ALGORITHMS.items():
        algorithm_values = np.asarray(values[algorithm])
        row[f"{label} Mean"] = np.mean(algorithm_values)
        row[f"{label} Std"] = np.std(algorithm_values)
    rows.append(row)


summary = pd.DataFrame(rows)
summary.to_csv("results/summary/hv_ablation_shared_summary.csv", index=False)
print(summary.to_string(index=False))
