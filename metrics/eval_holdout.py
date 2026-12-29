"""Compare ten-run instance means by distribution, network size and metric."""
import argparse
import csv
from functools import partial
from itertools import product
import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.stats import rankdata

from eval_pilot import (
    METRICS, coverage_violation, dataset_path, energy, hypervolume, igd, nondominated, spread,
)

REVIEWER_ALGOS = ("nsga", "moead", "nspso", "weak_decoder", "mixed_var_nsga", "ps_moead_prob")
ALGORITHMS = (*REVIEWER_ALGOS, "nsga_opt")
RUNS = 10
ALPHA = 0.05


def write_csv(path, rows):
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def score_instance(instance, root):
    x = np.loadtxt(dataset_path(instance), dtype=float).tolist()
    partition = instance.rsplit("_", 1)[0]
    distribution = "GMM" if partition.startswith("gmm_") else "Uniform"
    size = int(partition.split("_")[-1])
    fronts = {}
    records = {}
    for algorithm, run in product(ALGORITHMS, range(RUNS)):
        key = (algorithm, run)
        stem = f"{algorithm}_{instance}_{run}"
        radius_file = root / "r" / algorithm / f"{stem}.txt"
        objective_file = root / "pareto" / algorithm / f"{stem}.csv"
        if not radius_file.is_file() or not objective_file.is_file():
            raise FileNotFoundError(f"Missing output pair for {stem}")
        radii_rows = radius_file.read_text().splitlines()
        objective_rows = objective_file.read_text().splitlines()
        if len(radii_rows) != len(objective_rows):
            raise ValueError(f"Mismatched output lengths for {stem}")
        points = []
        invalid = 0
        for radii_row, objective_row in zip(radii_rows, objective_rows):
            radii = np.array(json.loads(radii_row), dtype=float)
            if radii.shape != (size,):
                raise ValueError(f"Invalid radius vector for {stem}")
            if not np.isfinite(radii).all() or np.any(radii < 0) or np.any(radii > 500):
                invalid += 1
                continue
            on = radii > 0
            active = [position for position, enabled in zip(x, on) if enabled]
            _, minimum = coverage_violation(active, radii[on].tolist(), 2.0, 1.0, 0.5)
            if minimum < 0.5 - 1e-9:
                invalid += 1
                continue
            point = (int(on.sum()), energy(radii[on], 2.0, 1.0))
            reported = tuple(map(float, objective_row.split(",")))
            if (len(reported) != 2 or not np.isfinite(reported).all()
                    or reported[0] != point[0] or abs(reported[1] - point[1]) > 1e-6):
                raise ValueError(f"Objective mismatch for {stem}")
            points.append(point)
        fronts[key] = nondominated(points)
        records[key] = dict(distribution=distribution, N=size, instance=instance,
                            algorithm=algorithm, run=run, rows=len(radii_rows),
                            invalid=invalid, front_points=len(fronts[key]))

    reference = nondominated([tuple(p) for front in fronts.values() for p in front])
    if not len(reference):
        raise ValueError(f"No feasible reference points for {instance}")
    lower = reference.min(axis=0)
    span = np.ptp(reference, axis=0)
    span[span == 0] = 1.0
    ref = (reference - lower) / span
    for key, front in fronts.items():
        scaled = (front - lower) / span
        spread_defined = len(scaled) >= 2 and len(ref) >= 2
        records[key].update(
            HV=hypervolume(scaled) if len(front) else 0.0,
            IGD=igd(scaled, ref) if len(front) else np.nan,
            Spread=spread(scaled, ref) if spread_defined else np.nan,
        )
    return list(records.values())


def signed_rank(differences):
    """Exact two-sided sign enumeration with midranks and zeros discarded."""
    differences = np.round(differences, 12)
    nonzero = differences[differences != 0]
    if not len(nonzero):
        return 0, 0.0, 1.0, 0.0
    ranks = (2 * rankdata(abs(nonzero))).astype(int)
    observed = ranks[nonzero > 0].sum() - ranks[nonzero < 0].sum()
    null = [abs(sum(sign * rank for sign, rank in zip(signs, ranks)))
            for signs in product((-1, 1), repeat=len(ranks))]
    statistic = (ranks.sum() - abs(observed)) / 4
    p_value = np.mean(np.array(null) >= abs(observed))
    return len(ranks), statistic, p_value, observed / ranks.sum()


def comparisons(means):
    groups = sorted({(r["distribution"], r["N"]) for r in means})
    rows = []
    # Baseline is the focal method in the reviewer family. The second family
    # also compares the optimized method directly with the original.
    families = [("nsga", REVIEWER_ALGOS[1:]), ("nsga_opt", REVIEWER_ALGOS)]
    for distribution, size in groups:
        group = {(r["instance"], r["algorithm"]): r for r in means
                 if (r["distribution"], r["N"]) == (distribution, size)}
        instances = sorted({instance for instance, _ in group})
        for (metric, larger), (focal, opponents) in product(METRICS, families):
            family = []
            for opponent in opponents:
                paired = np.array([[group[i, a][metric] for a in (focal, opponent)]
                                   for i in instances])
                paired = paired[np.isfinite(paired).all(axis=1)]
                record = dict(distribution=distribution, N=size, metric=metric, focal=focal,
                              opponent=opponent, n_pairs=len(paired), family_size=len(opponents))
                if len(paired):
                    differences = (paired[:, 0] - paired[:, 1]) * (1 if larger else -1)
                    n_nonzero, statistic, p_raw, effect = signed_rank(differences)
                    record.update(n_nonzero=n_nonzero, W=statistic, p=p_raw,
                                  rank_biserial=effect, mean_gain=np.mean(differences))
                else:
                    record.update(n_nonzero=0, W=np.nan, p=np.nan,
                                  rank_biserial=np.nan, mean_gain=np.nan)
                family.append(record)
            adjusted = 0.0
            for rank, row in enumerate(sorted(family, key=lambda r: r["p"] if np.isfinite(r["p"]) else 1.0)):
                if not np.isfinite(row["p"]):
                    row.update(p_holm=np.nan, outcome="unavailable")
                    continue
                adjusted = min(1.0, max(adjusted, (len(opponents) - rank) * row["p"]))
                outcome = "ns"
                if adjusted <= ALPHA:
                    outcome = "win" if row["rank_biserial"] > 0 else "loss"
                row.update(p_holm=adjusted, outcome=outcome)
            rows.extend(family)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("results/holdout_stats/result_300_seed2026"))
    parser.add_argument("--out", type=Path, default=Path("results/holdout_stats"))
    parser.add_argument("--batch", type=Path, default=Path("dataset/batches/holdout.txt"))
    args = parser.parse_args()
    instances = args.batch.read_text().split()
    if len(set(instances)) != len(instances):
        raise ValueError("The batch contains duplicate instance IDs")
    with ProcessPoolExecutor(max_workers=6) as executor:
        records = [row for result in executor.map(partial(score_instance, root=args.root), instances)
                   for row in result]
    means = []
    for instance, algorithm in product(instances, ALGORITHMS):
        group = [r for r in records if r["algorithm"] == algorithm and r["instance"] == instance]
        assert sorted(r["run"] for r in group) == list(range(RUNS))
        means.append(dict(instance=instance, algorithm=algorithm, distribution=group[0]["distribution"],
                          N=group[0]["N"], n_runs=RUNS,
                          **{metric: np.mean([r[metric] for r in group]) for metric, _ in METRICS}))
    tests = comparisons(means)
    summary = []
    for focal, opponent, metric in sorted({(r["focal"], r["opponent"], r["metric"]) for r in tests}):
        rows = [r for r in tests if (r["focal"], r["opponent"], r["metric"]) == (focal, opponent, metric)]
        summary.append(dict(focal=focal, opponent=opponent, metric=metric,
                            **{outcome: sum(r["outcome"] == outcome for r in rows)
                               for outcome in ("win", "ns", "loss", "unavailable")}))
    args.out.mkdir(parents=True, exist_ok=True)
    for name, rows in [("run_metrics", records), ("instance_means", means),
                       ("wilcoxon_holm", tests), ("summary", summary)]:
        write_csv(args.out / f"{name}.csv", rows)
    print(f"{len(records)} runs, {len(means)} instance means, {len(tests)} tests")


if __name__ == "__main__":
    main()
