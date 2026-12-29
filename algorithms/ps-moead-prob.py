"""PS-MOEA/D-Prob: PS-MOEA/D (Zhang et al., IEEE Trans. Cybernetics 47(11), 2017)
chuyển từ mô hình disk sang mô hình probabilistic của B-PSBC.

Giữ khung của bài gốc: phân rã Tchebycheff, crossover một điểm, mutation hoán đổi,
Cover-Shrink, local search forward/backward và phân bổ tài nguyên theo nhị thức.
Phần đổi: điều kiện "hai đĩa chạm nhau" được thay bằng điều kiện I(x) >= gamma có
cộng dồn tín hiệu, và hai mục tiêu là số sensor bật, tổng năng lượng.

Mô tả chi tiết: algorithms/ps-moead-prob.md. Chạy từ thư mục gốc của project:
    python3 algorithms/ps-moead-prob.py 100_0 --max-gen 100 --run-end 1
"""
import argparse
import math
import os
import random
import time
import zlib
from bisect import bisect_left

import numpy as np

from dataset_path import dataset_path
from radius_decoder import BARRIER_LENGTH, R_U_MAX, coverage_violation

ALGO = "ps_moead_prob"
EPS = 1e-9  # nới bán kính để sai số số học không tạo khe hở


# ----------------------------------------------------------------------------
# Cover-Shrink cho mô hình probabilistic
# ----------------------------------------------------------------------------
class ProbabilisticCover:
    """Bán kính nhỏ nhất để phủ biên hoặc phủ khoảng giữa hai sensor.

    integer=True làm tròn lên. Độ phủ không giảm khi R tăng, nên đó đúng là bán kính
    NGUYÊN nhỏ nhất thỏa điều kiện.

    single  : đuôi dài nhất mà MỘT sensor còn đạt gamma, exp(-beta*t) = gamma.
    max_gap : khe lớn nhất mà HAI sensor cộng dồn còn đạt gamma ở điểm giữa.
    Các công thức là nghiệm đóng của điều kiện radius_decoder.pair_ok.
    """

    def __init__(self, k, beta, gamma, integer=True):
        self.k, self.c = k, k - 1.0
        self.integer = integer
        self.single = math.log(1.0 / gamma) / beta
        self.max_gap = 2.0 * math.log(2.0 / gamma) / beta

    def _finish(self, r):
        return math.ceil(r - EPS) if self.integer else r + EPS

    def endpoint(self, distance):
        """R nhỏ nhất để một sensor phủ tới biên cách nó `distance`."""
        if distance <= 0:
            return 0.0
        return self._finish(max((distance - self.single) / self.c, distance / self.k))

    def equal_pair(self, distance):
        """R nhỏ nhất khi hai sensor kề nhau dùng cùng bán kính."""
        if distance <= 0:
            return 0.0
        r = max(
            (distance - self.max_gap) / (2 * self.c),       # điểm giữa
            (distance - self.single) / (2 * self.c + 1),    # điểm cắt
            distance / (2 * self.k),                        # hai đuôi chạm nhau
        )
        return self._finish(min(r, distance / (2 * self.c)))

    def beside(self, distance, r_neighbor):
        """R nhỏ nhất của một sensor khi hàng xóm đã có bán kính r_neighbor.

        Giá trị <= 0 nghĩa là một mình hàng xóm đã phủ tới sensor này.
        """
        need = distance - self.c * r_neighbor
        r = max(
            (need - min(self.max_gap, r_neighbor + self.single)) / self.c,
            (need - min(self.single, r_neighbor)) / self.k,
        )
        r = min(r, need / self.c)
        return self._finish(r) if r > 0 else 0.0


class Solution:
    __slots__ = ("active", "radii", "f1", "f2", "cv")

    def __init__(self, active, radii, f1, f2, cv):
        self.active = active  # chỉ số các sensor bật, tăng dần
        self.radii = radii    # bán kính tương ứng, luôn > 0
        self.f1, self.f2, self.cv = f1, f2, cv


class Problem:
    def __init__(self, x, k, beta, gamma, r_max, integer=True, length=float(BARRIER_LENGTH)):
        self.x = [float(v) for v in x]
        self.n = len(self.x)
        self.k, self.beta, self.gamma = k, beta, gamma
        self.r_max, self.length = math.floor(r_max) if integer else r_max, length
        self.cover = ProbabilisticCover(k, beta, gamma, integer)
        self.evaluations = 0

    def energy(self, r):
        """Năng lượng một sensor, công thức (10) của paper."""
        c, beta = self.k - 1.0, self.beta
        w = math.exp(-beta * r)
        return (
            0.5 * (c * r) ** 2
            + c * r * (1.0 - w) / beta
            + (1.0 - w * (1.0 + beta * r)) / beta**2
        )

    def cover_shrink(self, active):
        """Algorithm 3 của bài gốc. Trả về (các sensor còn bật, bán kính)."""
        pos = [self.x[i] for i in active]
        cover, last = self.cover, len(pos) - 1

        # Cover: chia đôi trách nhiệm phủ giữa hai sensor kề nhau.
        half = [cover.equal_pair(b - a) for a, b in zip(pos, pos[1:])]
        radii = [max(a, b) for a, b in zip([0.0] + half, half + [0.0])]
        radii[0] = max(radii[0], cover.endpoint(pos[0]))
        radii[last] = max(radii[last], cover.endpoint(self.length - pos[last]))

        # Shrink: thu nhỏ sensor phủ chồng lên cả hai bên cho tới khi vừa đủ.
        prev = 0
        for j in range(1, last):
            left = cover.beside(pos[j] - pos[prev], radii[prev])
            right = cover.beside(pos[j + 1] - pos[j], radii[j + 1])
            radii[j] = min(radii[j], max(left, right))
            if radii[j] > 0:
                prev = j

        kept = [j for j, r in enumerate(radii) if r > 0]
        return [active[j] for j in kept], [radii[j] for j in kept]

    def solve(self, active):
        """Sửa bằng Cover-Shrink rồi tính (f1, f2, cv). Tính là một lần đánh giá."""
        self.evaluations += 1
        active, radii = self.cover_shrink(active)
        cv = 0.0
        if max(radii) > self.r_max:
            radii = [min(r, self.r_max) for r in radii]
            cv, _ = coverage_violation(
                [self.x[i] for i in active], radii,
                self.k, self.beta, self.gamma, self.length,
            )
        return Solution(active, radii, len(active), sum(map(self.energy, radii)), cv)


# ----------------------------------------------------------------------------
# Toán tử của PS-MOEA/D. Mỗi hàm nhận/trả về danh sách sensor bật tăng dần.
# ----------------------------------------------------------------------------
def one_point_crossover(a, b, n, rng):
    cut = rng.randint(1, n - 1)
    ia, ib = bisect_left(a, cut), bisect_left(b, cut)
    return [child for child in (a[:ia] + b[ib:], b[:ib] + a[ia:]) if child]


def interchange_mutation(active, n, window, rng):
    """Đổi chỗ một sensor bật với một sensor tắt gần nó; số sensor bật giữ nguyên."""
    chosen = rng.choice(active)
    on = set(active)
    nearby = range(max(0, chosen - window), min(n, chosen + window + 1))
    sleeping = [i for i in nearby if i not in on]
    if not sleeping:
        return None
    on.remove(chosen)
    on.add(rng.choice(sleeping))
    return sorted(on)


def forward_search(problem, solution, target):
    """Thay sensor có bán kính lớn nhất bằng hai sensor đang tắt ở hai bên."""
    active, radii, x = solution.active, solution.radii, problem.x
    j = max(range(len(radii)), key=radii.__getitem__)
    g = active[j]
    lo = active[j - 1] + 1 if j > 0 else 0
    hi = active[j + 1] if j + 1 < len(active) else problem.n
    if lo >= g or g + 1 >= hi:
        return None  # không có đủ hai sensor tắt quanh g
    if target == "nearest":
        g1, g2 = g - 1, g + 1
    else:  # "half": gần tâm hai nửa vùng phủ của g nhất
        offset = (problem.k - 1.0) * radii[j] / 2.0
        g1 = min(range(lo, g), key=lambda i: abs(x[i] - (x[g] - offset)))
        g2 = min(range(g + 1, hi), key=lambda i: abs(x[i] - (x[g] + offset)))
    return active[:j] + [g1, g2] + active[j + 1:]


def backward_search(problem, solution):
    """Thay hai sensor bật gần nhau nhất bằng một sensor đang tắt ở giữa."""
    active, x = solution.active, problem.x
    pairs = [j for j in range(len(active) - 1) if active[j + 1] - active[j] > 1]
    if not pairs:
        return None
    j = min(pairs, key=lambda i: x[active[i + 1]] - x[active[i]])
    a, b = active[j], active[j + 1]
    middle = (x[a] + x[b]) / 2.0
    g0 = min(range(a + 1, b), key=lambda i: abs(x[i] - middle))
    return active[:j] + [g0] + active[j + 2:]


# ----------------------------------------------------------------------------
# Khung MOEA/D
# ----------------------------------------------------------------------------
def selection_probability(size, p_min):
    """Độ khó nhị thức C(n, i)/2^n, chia cho giá trị lớn nhất, chặn dưới bởi p_min."""
    log_c = [
        math.lgamma(size + 1) - math.lgamma(i + 1) - math.lgamma(size - i + 1)
        for i in range(1, size + 1)
    ]
    top = max(log_c)
    return [max(p_min, math.exp(v - top)) for v in log_c]


def run_once(problem, args, seed):
    rng = random.Random(seed)
    problem.evaluations = 0
    size, n = args.pop_size, problem.n
    budget = size * (args.max_gen + 1)  # bằng số lần đánh giá của RDC-NSGA-II

    # Bài toán con i càng lớn thì càng nhiều sensor, ít năng lượng.
    weights = [(i / (size + 1), 1 - i / (size + 1)) for i in range(1, size + 1)]
    order = [sorted(range(size), key=lambda t: (abs(t - i), t)) for i in range(size)]
    neighbors = [row[1:args.neighbors + 1] for row in order]
    everyone = [row[1:] for row in order]
    prob = selection_probability(size, args.p_min)

    population = []
    for _ in range(size):
        active = []
        while not active:
            active = [i for i in range(n) if rng.random() < 0.5]
        population.append(problem.solve(active))
    initial_feasible = sum(s.cv == 0 for s in population)

    ideal = [math.inf, math.inf]
    nadir = [1.0, 1.0]

    def see(solution):
        if solution.cv == 0:
            ideal[0] = min(ideal[0], solution.f1)
            ideal[1] = min(ideal[1], solution.f2)

    def refresh_nadir():
        valid = [s for s in population if s.cv == 0]
        if valid:
            nadir[0] = max(s.f1 for s in valid)
            nadir[1] = max(s.f2 for s in valid)

    def key(solution, i):
        """(cv, Tchebycheff): nghiệm khả thi luôn đứng trước nghiệm vi phạm."""
        if solution.cv > 0:
            return solution.cv, 0.0
        w1, w2 = weights[i]
        g1 = (solution.f1 - ideal[0]) / max(nadir[0] - ideal[0], 1e-12) / w1
        g2 = (solution.f2 - ideal[1]) / max(nadir[1] - ideal[1], 1e-12) / w2
        # Số hạng nhỏ phá thế hòa, loại nghiệm trội yếu.
        return 0.0, max(g1, g2) + 1e-6 * (g1 + g2)

    def replace(i, trial):
        if key(trial, i) < key(population[i], i):
            population[i] = trial
            return True
        return False

    for s in population:
        see(s)
    refresh_nadir()

    trace = np.empty((args.max_gen, size, 2))
    history = []
    accepted = {"crossover": 0, "mutation": 0, "forward": 0, "backward": 0}
    recorded = 0

    def record():
        """Ghi quần thể sau mỗi `size` lần đánh giá, tương ứng một thế hệ."""
        nonlocal recorded
        done = min(problem.evaluations // size - 1, args.max_gen)
        if done <= recorded:
            return
        trace[recorded:done] = [
            (s.f1, s.f2) if s.cv == 0 else (math.inf, math.inf) for s in population
        ]
        for g in range(recorded + 1, done + 1):
            if g % args.log_every == 0 or g == args.max_gen:
                valid = [s for s in population if s.cv == 0]
                cvs = [s.cv for s in population]
                history.append((
                    g, problem.evaluations, len(valid), min(cvs), sum(cvs) / size,
                    min((s.f1 for s in valid), default=math.nan),
                    min((s.f2 for s in valid), default=math.nan),
                ))
        recorded = done

    def try_solve(active):
        """Đánh giá nếu còn ngân sách, đồng thời cập nhật điểm lý tưởng."""
        if active is None or problem.evaluations >= budget:
            return None
        trial = problem.solve(active)
        see(trial)
        return trial

    while problem.evaluations < budget:
        for i in range(size):
            if problem.evaluations >= budget:
                break
            if rng.random() > prob[i]:
                continue
            improved = False

            # Crossover: láng giềng, hoặc cả quần thể với các bài toán con ít được chọn
            if rng.random() < args.pc:
                pool = neighbors[i] if rng.random() < prob[i] else everyone[i]
                t = rng.choice(pool)
                children = one_point_crossover(
                    population[i].active, population[t].active, n, rng
                )
                trials = [s for s in map(try_solve, children) if s is not None]
                if trials:
                    best = min(trials, key=lambda s: key(s, i))
                    improved = replace(i, best)
                    accepted["crossover"] += improved
                    replace(t, best)

            if rng.random() < args.pm:
                trial = try_solve(
                    interchange_mutation(population[i].active, n, args.window, rng)
                )
                if trial is not None and replace(i, trial):
                    improved = True
                    accepted["mutation"] += 1

            # Local search chỉ chạy khi nghiệm vừa được cải thiện
            if improved:
                current = population[i]
                if i + 1 < size:
                    trial = try_solve(forward_search(problem, current, args.ls_target))
                    if trial is not None:
                        accepted["forward"] += replace(i + 1, trial)
                if i > 0:
                    trial = try_solve(backward_search(problem, current))
                    if trial is not None:
                        accepted["backward"] += replace(i - 1, trial)
            record()
        refresh_nadir()
    record()

    stats = {
        "initial_feasible": initial_feasible,
        "final_feasible": sum(s.cv == 0 for s in population),
        "final_min_cv": min(s.cv for s in population),
        **{f"accepted_{name}": count for name, count in accepted.items()},
    }
    return population, trace, history, stats


# ----------------------------------------------------------------------------
# Ghi kết quả (cùng định dạng với mixed-var-nsga.py)
# ----------------------------------------------------------------------------
def append_row(path, header, row):
    try:  # chế độ "x" tránh ghi trùng header khi nhiều tiến trình cùng chạy
        with open(path, "x") as file:
            file.write(",".join(header) + "\n")
    except FileExistsError:
        pass
    with open(path, "a") as file:
        file.write(",".join(str(value) for value in row) + "\n")


def algorithm_name(args):
    """Bản bán kính thực ghi dưới tên riêng để không lẫn với bản số nguyên."""
    return ALGO if args.radius == "int" else f"{ALGO}_real"


def output_paths(root, algo, name):
    return {
        "r": f"{root}/r/{algo}/{name}.txt",
        "f": f"{root}/f/{algo}/{name}.csv",
        "history": f"{root}/history/{algo}/{name}.csv",
        "pareto": f"{root}/pareto/{algo}/{name}.csv",
    }


def save_run(paths, n, population, trace, history):
    for path in paths.values():
        os.makedirs(os.path.dirname(path), exist_ok=True)
    feasible = [s for s in population if s.cv == 0]

    with open(paths["r"], "w") as file:
        for s in feasible:
            row = [0] * n
            for i, r in zip(s.active, s.radii):
                row[i] = r
            file.write(f"{row}\n")

    points = trace.reshape(-1, 2)
    finite = points[np.isfinite(points[:, 0])]
    worst = finite.max(axis=0) if len(finite) else (0, 0)
    with open(paths["f"], "w") as file:
        file.write(f"{worst[0]:.0f} {worst[1]}\n")
        file.writelines(f"{a:.0f} {b}\n" for a, b in points.tolist())

    with open(paths["history"], "w") as file:
        file.write("generation,evaluations,feasible,min_cv,mean_cv,best_f1,best_f2\n")
        file.writelines(",".join(str(v) for v in row) + "\n" for row in history)

    # Ghi pareto cuối cùng: có file này nghĩa là run đã hoàn tất.
    with open(paths["pareto"], "w") as file:
        for s in feasible:
            file.write(f"{s.f1}, {s.f2}\n")


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="PS-MOEA/D cho mô hình probabilistic")
    p.add_argument("dataset", nargs="?", default="300_0")
    p.add_argument("--k", type=str, default="2.0")
    p.add_argument("--beta", type=str, default="1.0")
    p.add_argument("--gamma", type=str, default="0.5")
    p.add_argument("--r-max", type=float, default=float(R_U_MAX))
    p.add_argument("--radius", choices=["int", "real"], default="int",
                   help="int: bán kính nguyên như các thuật toán RDC; real: bán kính thực")
    p.add_argument("--pop-size", type=int, default=32, help="số bài toán con")
    p.add_argument("--max-gen", type=int, default=10000,
                   help="ngân sách = pop_size * (max_gen + 1) lần đánh giá")
    p.add_argument("--run-start", type=int, default=0)
    p.add_argument("--run-end", type=int, default=10)
    p.add_argument("--seed", type=int, default=2026, help="seed gốc; seed từng run được suy ra từ đây")
    p.add_argument("--neighbors", type=int, default=5)
    p.add_argument("--pc", type=float, default=0.8, help="xác suất crossover")
    p.add_argument("--pm", type=float, default=0.2, help="xác suất mutation")
    p.add_argument("--window", type=int, default=5, help="khoảng hoán đổi của mutation (số sensor)")
    p.add_argument("--p-min", type=float, default=0.1,
                   help="xác suất chọn tối thiểu của một bài toán con; 1 = chia đều")
    p.add_argument("--ls-target", choices=["half", "nearest"], default="half",
                   help="cách chọn hai sensor thay thế trong forward search")
    p.add_argument("--log-every", type=int, default=100)
    p.add_argument("--result-root", default=None)
    args = p.parse_args(argv)
    if float(args.k) <= 1:
        p.error("--k phải lớn hơn 1")
    if float(args.beta) <= 0 or not 0 < float(args.gamma) <= 1:
        p.error("cần beta > 0 và 0 < gamma <= 1")
    if not 1 <= args.neighbors < args.pop_size:
        p.error("cần 1 <= --neighbors < --pop-size")
    if args.max_gen < 1 or args.log_every < 1 or args.window < 1:
        p.error("--max-gen, --log-every và --window phải >= 1")
    if not 0 <= args.p_min <= 1:
        p.error("--p-min phải thuộc [0, 1]")
    if args.pc <= 0 and args.pm <= 0:
        p.error("cần --pc hoặc --pm lớn hơn 0")
    if args.r_max <= 0:
        p.error("--r-max phải lớn hơn 0")
    return args


def default_root(args):
    setting = (float(args.gamma), float(args.beta), float(args.k))
    if setting == (0.5, 1.0, 2.0):
        return "./results/result"  # cấu hình mặc định của paper
    return f"./results/result_{args.gamma}_{args.beta}_{args.k}"


def main():
    args = parse_args()
    root = args.result_root or default_root(args)
    x = np.loadtxt(dataset_path(args.dataset), dtype=float)
    problem = Problem(x, float(args.k), float(args.beta), float(args.gamma),
                      args.r_max, args.radius == "int")
    algo = algorithm_name(args)
    print(f"{algo} {args.dataset}: ghi vào {root}")

    for run in range(args.run_start, args.run_end):
        name = f"{algo}_{args.dataset}_{run}"
        paths = output_paths(root, algo, name)
        if all(os.path.exists(path) for path in paths.values()):
            print("Skip", args.dataset, run)
            continue

        seed = zlib.crc32(f"{args.seed}|{args.dataset}|{run}".encode())
        start = time.time()
        population, trace, history, stats = run_once(problem, args, seed)
        runtime = time.time() - start
        save_run(paths, problem.n, population, trace, history)

        append_row(
            f"{root}/{algo}_runs.csv",
            ["dataset", "run", "seed", "pop_size", "max_gen", "evaluations", "runtime_s",
             "neighbors", "pc", "pm", "window", "p_min", "ls_target", *stats],
            [args.dataset, run, seed, args.pop_size, args.max_gen, problem.evaluations,
             f"{runtime:.3f}", args.neighbors, args.pc, args.pm, args.window, args.p_min,
             args.ls_target, *stats.values()],
        )
        with open(f"{root}/{algo}_time.csv", "a") as file:
            file.write(f"{args.pop_size}, {args.max_gen}, {args.dataset}, {run}, {runtime}\n")
        print(f"run {run}: {runtime:.1f}s, khả thi {stats['final_feasible']}/{args.pop_size}")


if __name__ == "__main__":
    main()
