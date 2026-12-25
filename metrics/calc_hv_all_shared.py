import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib-cache")

import matplotlib
import numpy as np
import pandas as pd
from pygmo import hypervolume


SHOW_PLOT = os.environ.get("SHOW_PLOT", "0") == "1"

if not SHOW_PLOT:
    matplotlib.use("Agg")

import matplotlib.pyplot as plt


POP_SIZE = int(os.environ.get("POP_SIZE", "32"))
MAX_GENERATION = int(os.environ.get("MAX_GENERATION", "10000"))

DATASET_SIZES = [
    int(value)
    for value in os.environ.get("DATASET_SIZES", "100,150,200,250,300").split(",")
    if value.strip()
]
NUM_SUBDATASETS = int(os.environ.get("NUM_SUBDATASETS", "10"))
NUM_RUNS = int(os.environ.get("NUM_RUNS", "10"))

RESULT_ROOT = Path(os.environ.get("RESULT_ROOT", "./results/result"))
OUTPUT_PATH = os.environ.get("OUTPUT_PATH", "figures/hv_all_shared.png")
CSV_OUTPUT = os.environ.get("CSV_OUTPUT", "results/summary/hv_all_shared_curve.csv")
REFERENCE_SOURCE = os.environ.get("REFERENCE_SOURCE", "pareto")

REFERENCE_POINT = np.array(
    [
        float(value)
        for value in os.environ.get("REFERENCE_POINT", "1.0,1.0").split(",")
        if value.strip()
    ],
    dtype=float,
)

ALGORITHMS = {
    "moead": "MOEA/D",
    "nsga": "RDC-NSGA-II",
    "nspso": "NSPSO",
    "weak_decoder": "Weak decoder",
}

PLOT_STYLES = {
    "moead": {
        "color": "red",
        "fill_color": "lightcoral",
        "linestyle": "--",
    },
    "weak_decoder": {
        "color": "magenta",
        "fill_color": "plum",
        "linestyle": ":",
    },
    "nsga": {
        "color": "blue",
        "fill_color": "lightblue",
        "linestyle": "-",
    },
    "nspso": {
        "color": "green",
        "fill_color": "lightgreen",
        "linestyle": "-",
    },
}


def load_trace(path):
    data = pd.read_csv(path, header=None, sep=r"\s+")
    return data.iloc[1:].values.astype(float)


def load_front(path):
    data = pd.read_csv(path, header=None)
    return np.unique(data.values.astype(float), axis=0)


def trace_path(algorithm, dataset_size, subdataset, run):
    filename = f"{algorithm}_{dataset_size}_{subdataset}_{run}.csv"
    return RESULT_ROOT / "f" / algorithm / filename


def pareto_path(algorithm, dataset_size, subdataset, run):
    filename = f"{algorithm}_{dataset_size}_{subdataset}_{run}.csv"
    return RESULT_ROOT / "pareto" / algorithm / filename


def approx_path(dataset_size, subdataset):
    return RESULT_ROOT / "pareto" / "approx" / f"{dataset_size}_{subdataset}.csv"


def shared_bounds(dataset_size, subdataset):
    all_points = []

    if REFERENCE_SOURCE == "approx":
        path = approx_path(dataset_size, subdataset)
        if path.exists():
            all_points.append(load_front(path))
    elif REFERENCE_SOURCE == "pareto":
        for algorithm in ALGORITHMS:
            for run in range(NUM_RUNS):
                path = pareto_path(algorithm, dataset_size, subdataset, run)
                if not path.exists():
                    continue

                try:
                    all_points.append(load_front(path))
                except Exception as exc:
                    print(f"Error loading reference front: {path}")
                    print(exc)
    else:
        raise ValueError("REFERENCE_SOURCE must be 'pareto' or 'approx'")

    if not all_points:
        raise FileNotFoundError(
            f"No Pareto fronts found for {dataset_size}_{subdataset}"
        )

    all_points = np.vstack(all_points)
    ideal = np.min(all_points, axis=0)
    nadir = np.max(all_points, axis=0)
    scale = nadir - ideal
    scale[scale == 0.0] = 1.0

    return ideal, scale


def calculate_hv_curve(values, ideal, scale):
    hv_values = np.full(MAX_GENERATION, np.nan, dtype=float)

    for generation in range(MAX_GENERATION):
        start_idx = generation * POP_SIZE
        end_idx = start_idx + POP_SIZE
        front = values[start_idx:end_idx]

        if len(front) == 0:
            break

        normalized = (front - ideal) / scale
        valid = np.all(np.isfinite(normalized), axis=1)
        inside_reference = np.all(normalized <= REFERENCE_POINT, axis=1)
        normalized = normalized[valid & inside_reference]

        if len(normalized) == 0:
            hv_values[generation] = 0.0
            continue

        hv_values[generation] = hypervolume(normalized).compute(REFERENCE_POINT)

    return hv_values


def calculate_all_curves():
    curves = {algorithm: [] for algorithm in ALGORITHMS}

    for dataset_size in DATASET_SIZES:
        print(f"Dataset {dataset_size}")

        for subdataset in range(NUM_SUBDATASETS):
            try:
                ideal, scale = shared_bounds(dataset_size, subdataset)
            except Exception as exc:
                print(f"Skip {dataset_size}_{subdataset}: {exc}")
                continue

            for algorithm in ALGORITHMS:
                for run in range(NUM_RUNS):
                    path = trace_path(algorithm, dataset_size, subdataset, run)
                    if not path.exists():
                        print(f"Missing trace: {path}")
                        continue

                    try:
                        values = load_trace(path)
                        curves[algorithm].append(
                            calculate_hv_curve(values, ideal, scale)
                        )
                    except Exception as exc:
                        print(f"Error reading trace: {path}")
                        print(exc)

    return curves


def summarize_curves(curves):
    summary = {}

    for algorithm, algorithm_curves in curves.items():
        if not algorithm_curves:
            print(f"No HV curves for {algorithm}")
            continue

        algorithm_curves = np.asarray(algorithm_curves, dtype=float)
        summary[algorithm] = {
            "mean": np.nanmean(algorithm_curves, axis=0),
            "std": np.nanstd(algorithm_curves, axis=0),
            "count": len(algorithm_curves),
        }

    return summary


def save_curve_csv(summary):
    rows = {"Generation": np.arange(MAX_GENERATION)}

    for algorithm, values in summary.items():
        label = ALGORITHMS[algorithm]
        rows[f"{label} Mean"] = values["mean"]
        rows[f"{label} Std"] = values["std"]

    pd.DataFrame(rows).to_csv(CSV_OUTPUT, index=False)


def plot_summary(summary):
    x = np.arange(MAX_GENERATION)
    plt.figure(figsize=(12, 6))

    for algorithm in ALGORITHMS:
        if algorithm not in summary:
            continue

        label = ALGORITHMS[algorithm]
        mean_hv = summary[algorithm]["mean"]
        std_hv = summary[algorithm]["std"]
        style = PLOT_STYLES[algorithm]

        plt.plot(
            x,
            mean_hv,
            label=f"{label} Mean",
            color=style["color"],
            linestyle=style["linestyle"],
            linewidth=2,
        )
        plt.fill_between(
            x,
            mean_hv - std_hv,
            mean_hv + std_hv,
            color=style["fill_color"],
            alpha=0.3,
        )

    plt.xlabel("Generation", fontsize=14)
    plt.ylabel("Hypervolume", fontsize=14)
    plt.title("Hypervolume Convergence with Shared Reference Point", fontsize=16)
    plt.legend(fontsize=14, loc="lower right")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTPUT_PATH, dpi=300, bbox_inches="tight")

    if SHOW_PLOT:
        plt.show()


def main():
    if len(REFERENCE_POINT) != 2:
        raise ValueError("REFERENCE_POINT must have exactly two values")

    curves = calculate_all_curves()
    summary = summarize_curves(curves)

    if not summary:
        raise RuntimeError("No HV curves were calculated")

    save_curve_csv(summary)
    plot_summary(summary)

    print(f"Saved plot to {OUTPUT_PATH}")
    print(f"Saved curve data to {CSV_OUTPUT}")
    for algorithm, values in summary.items():
        print(f"{ALGORITHMS[algorithm]} curves: {values['count']}")


if __name__ == "__main__":
    main()
