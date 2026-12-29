"""So sánh các thuật toán trên một tập instance cố định (dataset/batches).

Chạy từ thư mục gốc:
    python3 metrics/eval_pilot.py                                   # chỉ các đối chứng
    python3 metrics/eval_pilot.py --root results/pilot_v2           # thêm phiên bản mới
    python3 metrics/eval_pilot.py --root results/pilot_v2 --algo nsga moead nsga_opt nsga_opt@pilot_v2

Mỗi --root là thư mục kết quả có r/<thuật toán>/. Nếu một tên thuật toán xuất hiện ở
nhiều thư mục, bản của thư mục --root được ghi là <tên>@<thư mục>.

Cách tính, giống nhau cho mọi thuật toán:
  1. Tính lại f1, f2 và độ phủ từ bán kính trong r/, bỏ nghiệm vi phạm và R > r-max.
  2. Mỗi run chỉ giữ nghiệm khác nhau và không bị trội.
  3. P* = front không bị trội của mọi thuật toán, mọi run trên instance đó.
  4. Chuẩn hoá theo min-max của P*; HV với điểm tham chiếu (1.1, 1.1), IGD và Spread theo P*.
P* đổi khi thêm hoặc bớt thuật toán, nên chỉ so các số trong CÙNG một lần chạy.
"""
import argparse
import ast
import csv
import glob
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.stats import wilcoxon

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "algorithms"))
from dataset_path import dataset_path  # noqa: E402
from radius_decoder import coverage_violation  # noqa: E402

BASELINES = "results/pilot_baselines"
CV_LIMIT = 1e-8  # sai số số học cho phép khi kiểm tra lại độ phủ
METRICS = (("HV", True), ("IGD", False), ("Spread", False))


def energy(r, k, beta):
    c, w = k - 1.0, np.exp(-beta * r)
    return float((0.5 * (c * r) ** 2 + c * r * (1 - w) / beta + (1 - w * (1 + beta * r)) / beta**2).sum())


def nondominated(points):
    front, best = [], math.inf
    for f1, f2 in sorted(set(points)):
        if f2 < best - 1e-9:
            front.append((f1, f2))
            best = f2
    return np.array(front, dtype=float).reshape(-1, 2)


def load_run(path, x, cfg):
    """Trả về (front, số nghiệm khác nhau bị loại)."""
    k, beta, gamma, r_max = cfg
    points, bad = [], 0
    with open(path) as file:
        lines = {line for line in file if line.strip()}
    for line in lines:
        radii = np.array(ast.literal_eval(line), dtype=float)
        if len(radii) != len(x):
            raise ValueError(f"{path}: {len(radii)} bán kính nhưng dataset có {len(x)} sensor")
        on = radii > 0
        cv, _ = coverage_violation(x[on].tolist(), radii[on].tolist(), k, beta, gamma)
        if cv > CV_LIMIT or radii.max() > r_max + 1e-6:
            bad += 1
        else:
            points.append((int(on.sum()), energy(radii[on], k, beta)))
    return nondominated(points), bad


def hypervolume(front):
    front = front[(front < 1.1).all(axis=1)]
    right = np.append(front[1:, 0], 1.1)
    return float(((right - front[:, 0]) * (1.1 - front[:, 1])).sum())


def igd(front, reference):
    return float(np.sqrt(((reference[:, None] - front) ** 2).sum(axis=2)).min(axis=1).mean())


def spread(front, reference):
    if len(front) < 2:
        return 1.0
    gaps = np.linalg.norm(np.diff(front, axis=0), axis=1)
    ends = np.linalg.norm(front[0] - reference[0]) + np.linalg.norm(front[-1] - reference[-1])
    return float((ends + np.abs(gaps - gaps.mean()).sum()) / (ends + len(gaps) * gaps.mean()))


def evaluate(job):
    name, sources, runs, cfg = job
    x = np.loadtxt(dataset_path(name), dtype=float)
    fronts, bad, count = {}, 0, {}
    for label, folder in sources.items():
        algo = os.path.basename(folder)
        paths = [f"{folder}/{algo}_{name}_{run}.txt" for run in range(runs)]
        paths = [path for path in paths if os.path.exists(path)]
        loaded = [load_run(path, x, cfg) for path in paths]
        bad += sum(item[1] for item in loaded)
        fronts[label] = [item[0] for item in loaded if len(item[0])]
        count[label] = len(fronts[label])
    if not any(fronts.values()):
        return name, {}, bad, count
    reference = nondominated([tuple(p) for group in fronts.values() for f in group for p in f])
    low = reference.min(axis=0)
    span = np.maximum(reference.max(axis=0) - low, 1e-12)
    ref = (reference - low) / span
    rows = {}
    for label, group in fronts.items():
        if group:
            scaled = [(front - low) / span for front in group]
            rows[label] = {
                "HV": np.mean([hypervolume(f) for f in scaled]),
                "IGD": np.mean([igd(f, ref) for f in scaled]),
                "Spread": np.mean([spread(f, ref) for f in scaled]),
                "f1 min": np.mean([f[0, 0] for f in group]),
                "f1 max": np.mean([f[-1, 0] for f in group]),
            }
    return name, rows, bad, count


def find_sources(roots, wanted):
    sources = {}
    for root in roots:
        for folder in sorted(glob.glob(f"{root}/r/*")):
            algo = os.path.basename(folder)
            label = algo if algo not in sources else f"{algo}@{os.path.basename(os.path.normpath(root))}"
            sources[label] = folder
    if wanted:
        missing = set(wanted) - set(sources)
        if missing:
            raise SystemExit(f"Không có {sorted(missing)}. Đang có: {', '.join(sources)}")
        sources = {label: sources[label] for label in wanted}
    if not sources:
        raise SystemExit("Không tìm thấy kết quả nào")
    return sources


def main():
    p = argparse.ArgumentParser(description="So sánh thuật toán trên một tập instance cố định")
    p.add_argument("--root", nargs="*", default=[], help="thư mục kết quả cần so thêm")
    p.add_argument("--no-baselines", action="store_true", help=f"không đọc {BASELINES}")
    p.add_argument("--batch", default="dataset/batches/pilot.txt")
    p.add_argument("--runs", type=int, default=3)
    p.add_argument("--algo", nargs="*", help="chỉ so các tên này")
    p.add_argument("--k", type=float, default=2.0)
    p.add_argument("--beta", type=float, default=1.0)
    p.add_argument("--gamma", type=float, default=0.5)
    p.add_argument("--r-max", type=float, default=500.0)
    p.add_argument("--jobs", type=int, default=8)
    p.add_argument("--csv", help="ghi số liệu từng instance ra file này")
    args = p.parse_args()

    with open(args.batch) as file:
        names = file.read().split()
    sources = find_sources(([] if args.no_baselines else [BASELINES]) + args.root, args.algo)
    cfg = (args.k, args.beta, args.gamma, args.r_max)
    with ProcessPoolExecutor(args.jobs) as pool:
        results = list(pool.map(evaluate, [(n, sources, args.runs, cfg) for n in names]))

    total = {label: sum(r[3][label] for r in results) for label in sources}
    expected = len(names) * args.runs
    print(f"{args.batch}: {len(names)} instance × {args.runs} run; nghiệm bị loại: {sum(r[2] for r in results)}")
    for label, n in total.items():
        if n < expected:
            print(f"CẢNH BÁO: {label} chỉ có {n}/{expected} run")
    # So sánh theo cặp cần cùng instance và cùng số run cho mọi thuật toán.
    complete = [r for r in results if all(n == args.runs for n in r[3].values())]
    if not complete:
        raise SystemExit("Không instance nào có đủ run của mọi thuật toán; dùng --algo để chọn bớt")
    if len(complete) < len(results):
        print(f"Chỉ tính {len(complete)} instance có đủ run của mọi thuật toán")

    groups = sorted({r[0].rsplit("_", 1)[0] for r in complete}, key=lambda g: (g.startswith("gmm"), int(g.split("_")[-1])))
    width = max(map(len, sources)) + 2
    for metric in ("HV", "IGD", "Spread", "f1 min", "f1 max"):
        print(f"\n{metric:<{width}}" + "".join(f"{g:>10}" for g in groups) + f"{'TB':>10}")
        for label in sources:
            means = [np.mean([r[1][label][metric] for r in complete if r[0].rsplit("_", 1)[0] == g]) for g in groups]
            digits = 1 if metric.startswith("f1") else 4
            print(f"{label:<{width}}" + "".join(f"{v:>10.{digits}f}" for v in means + [np.mean(means)]))

    print("\nSố instance thắng (hàng thắng cột) và p của Wilcoxon hai phía")
    for metric, larger in METRICS:
        print(f"\n{metric}")
        values = {a: np.array([r[1][a][metric] for r in complete]) for a in sources}
        for a in sources:
            cells = []
            for b in sources:
                if a != b:
                    gain = (values[a] - values[b]) * (1 if larger else -1)
                    p_value = wilcoxon(gain).pvalue if np.any(gain) else 1.0
                    cells.append(f"{b} {int((gain > 0).sum())}/{len(gain)} (p={p_value:.1e})")
            print(f"  {a}: " + ", ".join(cells))

    if args.csv:
        with open(args.csv, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["instance", "algorithm", "HV", "IGD", "Spread", "f1_min", "f1_max"])
            for name, rows, _, _ in complete:
                writer.writerows([name, label, *row.values()] for label, row in rows.items())
        print(f"\nĐã ghi {args.csv}")


if __name__ == "__main__":
    main()
