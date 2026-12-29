import argparse
import ast
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Patch

# =========================
# Default input
# =========================
DEFAULT_DATASET = "100_1"
DEFAULT_ALGORITHM = "nsga"
DEFAULT_RUN = 4
DEFAULT_SOLUTION_INDEX = -1
DEFAULT_GAMMA = "0.5"
DEFAULT_BETA = "1.0"
DEFAULT_K = "2.0"
DEFAULT_ALPHA = 0.7
DEFAULT_N_LAYERS = 100
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "figures"
BARRIER_LENGTH = 1000


def parse_args():
    parser = argparse.ArgumentParser(
        description="Plot sensor radii loaded from results/result/r/<algorithm>/*.txt"
    )
    parser.add_argument("--dataset", default=DEFAULT_DATASET)
    parser.add_argument(
        "--algorithm",
        type=str.lower,
        default=DEFAULT_ALGORITHM,
        choices=["moead", "nsga", "nspso", "weak_decoder"],
    )
    parser.add_argument("--run", type=int, default=DEFAULT_RUN)
    parser.add_argument(
        "--solution-index",
        type=int,
        default=DEFAULT_SOLUTION_INDEX,
        help="0-based line index in the radii file; -1 means the last line.",
    )
    parser.add_argument("--gamma", default=DEFAULT_GAMMA)
    parser.add_argument("--beta", default=DEFAULT_BETA)
    parser.add_argument("--k", default=DEFAULT_K)
    parser.add_argument(
        "--alpha",
        type=float,
        default=DEFAULT_ALPHA,
        help="Transparency scale used for the uncertain sensing region.",
    )
    parser.add_argument("--n-layers", type=int, default=DEFAULT_N_LAYERS)
    parser.add_argument(
        "--result-root",
        default=None,
        help=(
            "Override result root. If omitted, result_<gamma>_<beta>_<k> "
            "is used when available."
        ),
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Output image path. If omitted, a parameter-based file name is used.",
    )
    parser.add_argument(
        "--output-dir",
        default=DEFAULT_OUTPUT_DIR,
        help="Directory for the default output file name.",
    )
    parser.add_argument("--no-save", action="store_true")
    parser.add_argument("--no-show", action="store_true")
    return parser.parse_args()


def value_variants(value):
    variants = [str(value)]
    try:
        number = float(value)
    except ValueError:
        return variants

    variants.extend([str(number), f"{number:.1f}"])
    unique_variants = []
    for item in variants:
        if item not in unique_variants:
            unique_variants.append(item)
    return unique_variants


def result_root_candidates(args):
    if args.result_root:
        return [Path(args.result_root)]

    roots = []
    for gamma in value_variants(args.gamma):
        for beta in value_variants(args.beta):
            for k_value in value_variants(args.k):
                root = Path(f"results/result_{gamma}_{beta}_{k_value}")
                if root not in roots:
                    roots.append(root)

    roots.append(Path("results/result"))
    return roots


def resolve_radii_file(args):
    algorithm = args.algorithm.lower()
    filename = f"{algorithm}_{args.dataset}_{args.run}.txt"
    candidates = [
        root / "r" / algorithm / filename
        for root in result_root_candidates(args)
    ]

    for path in candidates:
        if path.exists():
            return path

    checked = "\n".join(f"  - {path}" for path in candidates)
    raise FileNotFoundError(f"Cannot find radii result file. Checked:\n{checked}")


def load_radii(path, solution_index):
    lines = [
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    if not lines:
        raise ValueError(f"Radii result file is empty: {path}")

    line_index = solution_index
    if line_index < 0:
        line_index = len(lines) + line_index

    if line_index < 0 or line_index >= len(lines):
        raise IndexError(
            f"solution-index={solution_index} is outside 0..{len(lines) - 1} "
            f"for {path}"
        )

    try:
        radii = ast.literal_eval(lines[line_index])
    except (SyntaxError, ValueError) as exc:
        raise ValueError(
            f"Cannot parse radii at line {line_index + 1} in {path}"
        ) from exc

    radii = np.asarray(radii, dtype=float)
    if radii.ndim != 1:
        raise ValueError(f"Radii at line {line_index + 1} must be a 1D list.")

    return radii, line_index, len(lines)


def load_dataset(dataset):
    dataset_path = Path("dataset") / ("gmm" if dataset.startswith("gmm_") else "uniform") / f"{dataset}.txt"
    if not dataset_path.exists():
        raise FileNotFoundError(f"Cannot find dataset file: {dataset_path}")
    return np.loadtxt(dataset_path, dtype=int)


def default_output_path(args, line_index):
    filename = (
        f"sensor_{args.algorithm}_{args.dataset}_run{args.run}"
        f"_sol{line_index + 1}.png"
    )
    return Path(args.output_dir) / filename


# =========================
# Style xanh dương
# =========================
primary_color = "#1E88E5"      # xanh dương chính
dark_blue = "#0D47A1"          # xanh dương đậm
uncertain_edge = "#1565C0"     # viền vùng không chắc chắn


def plot_sensor_coverage(args):
    if args.alpha <= 0:
        raise ValueError("--alpha must be positive.")
    if args.n_layers < 1:
        raise ValueError("--n-layers must be at least 1.")

    k = float(args.k)
    x_corr = load_dataset(args.dataset)

    radii_file = resolve_radii_file(args)
    radii, line_index, total_lines = load_radii(radii_file, args.solution_index)

    if len(radii) != len(x_corr):
        raise ValueError(
            f"Dataset/result mismatch: dataset {args.dataset} has {len(x_corr)} "
            f"sensors but {radii_file} line {line_index + 1} has {len(radii)} radii."
        )

    print(
        "Loaded radii from "
        f"{radii_file} line {line_index + 1}/{total_lines} "
        f"(algorithm={args.algorithm}, dataset={args.dataset}, run={args.run})"
    )

    # =========================
    # Plot
    # =========================
    fig, ax = plt.subplots(figsize=(14, 6))

    # Vẽ đường barrier
    ax.hlines(
        y=0,
        xmin=0,
        xmax=BARRIER_LENGTH,
        color="black",
        linewidth=2.2,
        zorder=1,
    )

    for i, r_u in enumerate(radii):
        if r_u > 0:
            R_s = k * r_u
            R_certain = R_s - r_u

            # =========================
            # Uncertain region nhiều lớp xanh mờ
            # =========================
            radius_layers = np.linspace(R_certain, R_s, args.n_layers)

            alphas = np.exp(
                -np.linspace(-np.log(args.alpha), -np.log(0.01), args.n_layers)
            )

            for j in range(args.n_layers):
                circle = Circle(
                    (x_corr[i], 0),
                    radius_layers[j],
                    color=primary_color,
                    fill=False,
                    alpha=alphas[j] * 0.35,
                    linewidth=0.7,
                    zorder=2,
                )
                ax.add_artist(circle)

            # =========================
            # Certain region
            # =========================
            inner_circle = Circle(
                (x_corr[i], 0),
                R_certain,
                facecolor=primary_color,
                edgecolor=dark_blue,
                alpha=0.42,
                linewidth=1.0,
                zorder=3,
            )
            ax.add_artist(inner_circle)

            # =========================
            # Outer sensing boundary
            # =========================
            outer_circle = Circle(
                (x_corr[i], 0),
                R_s,
                edgecolor=uncertain_edge,
                linestyle="--",
                linewidth=1.4,
                fill=False,
                alpha=0.65,
                zorder=4,
            )
            ax.add_patch(outer_circle)

            # Active sensor
            ax.scatter(
                x_corr[i],
                0,
                marker="o",
                color="red",
                edgecolor="black",
                linewidth=0.5,
                s=35,
                zorder=6,
            )

        else:
            # Inactive sensor
            ax.scatter(
                x_corr[i],
                0,
                marker="x",
                color="gray",
                s=22,
                alpha=0.75,
                zorder=5,
            )

    # =========================
    # Layout
    # =========================
    max_Rs = np.max(radii) * k
    if max_Rs <= 0:
        max_Rs = 1

    ax.set_xlim(0, BARRIER_LENGTH)
    ax.set_ylim(-max_Rs * 1.08, max_Rs * 1.08)

    ax.set_xlabel("Position on barrier", fontsize=14)
    ax.set_ylabel("Sensing range", fontsize=14)

    ax.set_title(
        (
            "Illustration of Probabilistic Strong Barrier Coverage "
            f"({args.algorithm.upper()}, dataset={args.dataset})"
        ),
        fontsize=15,
        fontweight="bold",
    )

    ax.grid(
        True,
        linestyle="--",
        alpha=0.35,
    )

    ax.tick_params(axis="both", labelsize=12)

    # Giữ tỉ lệ hình tròn đúng
    ax.set_aspect("equal", adjustable="box")

    # =========================
    # Legend
    # =========================
    legend_elements = [
        Line2D(
            [0], [0],
            marker="o",
            color="w",
            label="Active sensor",
            markerfacecolor="red",
            markeredgecolor="black",
            markersize=8,
        ),
        Line2D(
            [0], [0],
            marker="x",
            color="gray",
            label="Inactive sensor",
            linestyle="None",
            markersize=8,
        ),
        Patch(
            facecolor=primary_color,
            edgecolor=dark_blue,
            alpha=0.42,
            label="Certain region",
        ),
        Line2D(
            [0], [0],
            color=uncertain_edge,
            linestyle="--",
            linewidth=1.5,
            label="Uncertain boundary",
        ),
    ]

    ax.legend(
        handles=legend_elements,
        fontsize=12,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.18),
        ncol=4,
        frameon=True,
    )

    plt.tight_layout()

    if not args.no_save:
        output_path = (
            Path(args.output)
            if args.output
            else default_output_path(args, line_index)
        )
        output_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(output_path, dpi=300, bbox_inches="tight")
        print(f"Saved figure to {output_path}")

    if not args.no_show:
        plt.show()


if __name__ == "__main__":
    plot_sensor_coverage(parse_args())
