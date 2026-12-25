"""Direct Mixed-Variable NSGA-II: baseline KHÔNG dùng decoder RadiusFormalize.

Mỗi cá thể mang trực tiếp hai vector:
    u in {0,1}^N        trạng thái kích hoạt
    R in [0, R_max]^N   uncertainty radius (số thực)
Ràng buộc phủ I(x) >= gamma trên [0, L] được xử lý bằng constrained domination.

Mô tả chi tiết: algorithms/mixed-var-nsga.md. Chạy từ thư mục gốc của project:
    python3 algorithms/mixed-var-nsga.py 100_0 --max-gen 100 --run-end 1
"""
import argparse
import math
import os
import time
import zlib

import numpy as np

ALGO = "mixed_var_nsga"
BARRIER_LENGTH = 1000.0
CV_TOL = 1e-9  # sai số số học cho phép của I(x) >= gamma


# ----------------------------------------------------------------------------
# Mô hình bài toán
# ----------------------------------------------------------------------------
def total_energy(radii, k, beta):
    """Tổng năng lượng, công thức (10) của paper (giống nsga_exp.py)."""
    c = k - 1.0
    total = 0.0
    for r in radii:
        w = math.exp(-beta * r)
        total += (
            0.5 * (c * r) ** 2
            + c * r * (1.0 - w) / beta
            + (1.0 - w * (1.0 + beta * r)) / beta**2
        )
    return total


def _piece_violation(p, q, h, beta, gamma):
    """Xét I(s) = p*exp(-beta*s) + q*exp(-beta*(h-s)) trên đoạn s in [0, h].

    Trả về (min I, tích phân của max(0, gamma - I)), đều ở dạng công thức đóng.
    I lồi nên {I < gamma} là một khoảng duy nhất.
    """
    decay = math.exp(-beta * h)
    left = p + q * decay
    right = p * decay + q
    lowest = min(left, right)
    if p > 0.0 and q > 0.0:
        s_min = 0.5 * h + math.log(p / q) / (2.0 * beta)
        if 0.0 < s_min < h:  # valley point nằm trong đoạn
            lowest = 2.0 * math.sqrt(p * q) * math.exp(-0.5 * beta * h)
    if lowest >= gamma - CV_TOL:
        return lowest, 0.0

    root = math.sqrt(max(0.0, gamma * gamma - 4.0 * p * q * decay))
    s1, s2 = 0.0, h
    if left > gamma:
        s1 = min(h, max(0.0, math.log(2.0 * p / (gamma + root)) / beta))
    if right > gamma:
        s2 = max(0.0, min(h, h - math.log(2.0 * q / (gamma + root)) / beta))
    if s2 <= s1:
        return lowest, 0.0
    area = (
        gamma * (s2 - s1)
        - p / beta * (math.exp(-beta * s1) - math.exp(-beta * s2))
        - q / beta * (math.exp(-beta * (h - s2)) - math.exp(-beta * (h - s1)))
    )
    return lowest, max(area, 0.0)


def coverage_violation(xs, radii, k, beta, gamma, length=BARRIER_LENGTH):
    """Kiểm tra I(x) >= gamma trên TOÀN BỘ [0, length], không lấy mẫu lưới.

    I(x) chỉ đổi dạng tại các biên vùng chắc chắn x_i ± (k-1)R_i và biên vùng
    cảm nhận x_i ± k*R_i. Giữa hai biên liên tiếp, I là tổng của một hàm mũ giảm
    và một hàm mũ tăng, nên tính được cực tiểu và tích phân vi phạm chính xác.

    Trả về (cv, min_I). cv = 1/(gamma*length) * ∫ max(0, gamma - I(x)) dx,
    thuộc [0, 1]; cv == 0 nghĩa là khả thi. Các đoạn nằm trong vùng chắc chắn có
    I >= 1 >= gamma nên được bỏ qua; min_I được chặn trên bởi 1.
    """
    c = k - 1.0
    # Khe hở giữa các vùng chắc chắn.
    zones = sorted((x - c * r, x + c * r) for x, r in zip(xs, radii) if r > 0.0)
    gaps, reach = [], 0.0
    for lo, hi in zones:
        if lo > reach:
            if reach >= length:
                break
            gaps.append((reach, min(lo, length)))
        if hi > reach:
            reach = hi
    if reach < length:
        gaps.append((reach, length))
    if not gaps:
        return 0.0, 1.0

    # Vùng suy giảm: bên phải sensor (I giảm theo x) và bên trái (I tăng theo x).
    falling = sorted((x + c * r, x + k * r) for x, r in zip(xs, radii) if r > 0.0)
    rising = sorted((x - k * r, x - c * r) for x, r in zip(xs, radii) if r > 0.0)

    area, lowest = 0.0, 1.0
    for a, b in gaps:
        # Trong khe không có biên vùng chắc chắn nào, chỉ có biên cảm nhận.
        fall = [z for z in falling if z[0] <= a and z[1] > a]
        rise = [z for z in rising if z[1] >= b and z[0] < b]
        cuts = {a, b}
        cuts.update(end for _, end in fall if end < b)
        cuts.update(start for start, _ in rise if start > a)
        cuts = sorted(cuts)
        for t0, t1 in zip(cuts, cuts[1:]):
            p = sum(math.exp(-beta * (t0 - s)) for s, e in fall if e >= t1)
            q = sum(math.exp(-beta * (e - t1)) for s, e in rise if s <= t0)
            low, part = _piece_violation(p, q, t1 - t0, beta, gamma)
            lowest = min(lowest, low)
            area += part
    return area / (gamma * length), lowest


# ----------------------------------------------------------------------------
# NSGA-II
# ----------------------------------------------------------------------------
class Problem:
    def __init__(self, x, k, beta, gamma, r_max):
        order = np.argsort(x, kind="stable")
        if not np.array_equal(order, np.arange(len(x))):
            raise ValueError("Tọa độ sensor trong dataset phải được sắp tăng dần")
        self.x = np.asarray(x, dtype=float)
        self.n = len(x)
        self.k, self.beta, self.gamma, self.r_max = k, beta, gamma, r_max
        self.evaluations = 0

    def evaluate(self, U, R):
        """Trả về F (f1, f2) và CV cho cả quần thể."""
        F = np.empty((len(U), 2))
        CV = np.empty(len(U))
        for i, (u, r) in enumerate(zip(U, R)):
            active = np.flatnonzero(u)
            xs = self.x[active].tolist()
            rs = r[active].tolist()
            F[i] = len(xs), total_energy(rs, self.k, self.beta)
            CV[i], _ = coverage_violation(xs, rs, self.k, self.beta, self.gamma)
        self.evaluations += len(U)
        return F, CV


def initialize(problem, size, mode, rng):
    U = rng.integers(0, 2, size=(size, problem.n), dtype=np.int8)
    while True:
        empty = U.sum(axis=1) == 0
        if not empty.any():
            break
        U[empty] = rng.integers(0, 2, size=(int(empty.sum()), problem.n), dtype=np.int8)

    if mode == "uniform":
        R = rng.uniform(0.0, problem.r_max, size=(size, problem.n))
    else:  # "log": đều theo thang log trên [1, R_max]
        R = np.exp(rng.uniform(0.0, math.log(problem.r_max), size=(size, problem.n)))
    return U, R


def sbx(P1, P2, r_max, pc, eta, rng):
    """Simulated binary crossover có biên [0, r_max] (Deb & Agrawal).

    Con thứ nhất luôn nằm gần P1, con thứ hai gần P2.
    """
    C1, C2 = P1.copy(), P2.copy()
    do = (rng.random((len(P1), 1)) < pc) & (rng.random(P1.shape) < 0.5)
    do &= np.abs(P1 - P2) > 1e-12
    a, b = P1[do], P2[do]
    lo, hi = np.minimum(a, b), np.maximum(a, b)
    rand = rng.random(lo.shape)
    diff = hi - lo

    def spread(boundary):
        alpha = 2.0 - (1.0 + 2.0 * boundary / diff) ** (-(eta + 1.0))
        inner = rand <= 1.0 / alpha
        base = np.where(inner, rand * alpha, 1.0 / np.maximum(2.0 - rand * alpha, 1e-300))
        return base ** (1.0 / (eta + 1.0))

    c_lo = np.clip(0.5 * (lo + hi - spread(lo) * diff), 0.0, r_max)
    c_hi = np.clip(0.5 * (lo + hi + spread(r_max - hi) * diff), 0.0, r_max)
    C1[do] = np.where(a <= b, c_lo, c_hi)
    C2[do] = np.where(a <= b, c_hi, c_lo)
    return C1, C2


def polynomial_mutation(R, r_max, pm, eta, rng):
    R = R.copy()
    do = rng.random(R.shape) < pm
    r = R[do]
    rand = rng.random(r.shape)
    power = 1.0 / (eta + 1.0)
    d1, d2 = r / r_max, 1.0 - r / r_max
    down = (2.0 * rand + (1.0 - 2.0 * rand) * (1.0 - d1) ** (eta + 1.0)) ** power - 1.0
    up = 1.0 - (
        2.0 * (1.0 - rand) + (2.0 * rand - 1.0) * (1.0 - d2) ** (eta + 1.0)
    ) ** power
    R[do] = np.clip(r + np.where(rand < 0.5, down, up) * r_max, 0.0, r_max)
    return R


def make_offspring(U, R, problem, args, rng):
    """Ghép cặp ngẫu nhiên như nsga_exp.py; toán tử riêng cho từng loại biến."""
    size, n = U.shape
    order = rng.permutation(size)
    ia, ib = order[0::2], order[1::2]

    # Block crossover (block = 2). Gen (u_i, R_i) đi cùng nhau trong một block.
    blocks = rng.random((len(ia), (n + 1) // 2)) > 0.5
    keep = np.repeat(blocks, 2, axis=1)[:, :n]
    U1, U2 = np.where(keep, U[ia], U[ib]), np.where(keep, U[ib], U[ia])
    R1, R2 = np.where(keep, R[ia], R[ib]), np.where(keep, R[ib], R[ia])

    # Biến thực: SBX rồi polynomial mutation.
    R1, R2 = sbx(R1, R2, problem.r_max, args.pc_r, args.eta_c, rng)
    child_u = np.concatenate([U1, U2])
    child_r = np.concatenate([R1, R2])
    child_r = polynomial_mutation(child_r, problem.r_max, args.pm_r, args.eta_m, rng)

    # Biến nhị phân: lật ngẫu nhiên n_flip bit.
    for row in np.flatnonzero(rng.random(size) < args.pm_u):
        for col in rng.integers(0, n, size=args.n_flip):
            child_u[row, col] ^= 1
    return child_u, child_r


def constrained_ranks(F, CV):
    """Non-dominated sorting với constrained domination (Deb et al., 2002)."""
    feasible = CV <= 0.0
    f1, f2 = F[:, 0], F[:, 1]
    better = (
        (f1[:, None] <= f1)
        & (f2[:, None] <= f2)
        & ((f1[:, None] < f1) | (f2[:, None] < f2))
    )
    dominates = np.where(
        feasible[:, None] & feasible, better,
        np.where(feasible[:, None] | feasible, feasible[:, None], CV[:, None] < CV),
    )
    count = dominates.sum(axis=0)
    ranks = np.full(len(F), -1)
    level = 0
    while (ranks < 0).any():
        front = (count == 0) & (ranks < 0)
        ranks[front] = level
        count = count - dominates[front].sum(axis=0)
        level += 1
    return ranks


def crowding_distance(F):
    size = len(F)
    if size <= 2:
        return np.full(size, np.inf)
    distance = np.zeros(size)
    for m in range(F.shape[1]):
        order = np.argsort(F[:, m], kind="stable")
        values = F[order, m]
        distance[order[[0, -1]]] = np.inf
        span = values[-1] - values[0]
        if span > 0:
            distance[order[1:-1]] += (values[2:] - values[:-2]) / span
    return distance


def select(F, CV, size):
    ranks = constrained_ranks(F, CV)
    chosen = []
    for level in range(ranks.max() + 1):
        front = np.flatnonzero(ranks == level)
        room = size - len(chosen)
        if len(front) > room:
            front = front[np.argsort(-crowding_distance(F[front]), kind="stable")[:room]]
        chosen.extend(front.tolist())
        if len(chosen) == size:
            break
    return np.array(chosen)


def run_once(problem, args, seed):
    rng = np.random.default_rng(seed)
    problem.evaluations = 0
    size = args.pop_size
    U, R = initialize(problem, size, args.init_r, rng)
    F, CV = problem.evaluate(U, R)

    initial_feasible = int((CV <= 0).sum())
    first_feasible = 0 if initial_feasible else None
    offspring_feasible = 0
    trace = np.empty((args.max_gen, size, 2))
    history = []

    def log(generation):
        ok = CV <= 0
        best = F[ok].min(axis=0) if ok.any() else (math.nan, math.nan)
        history.append((generation, problem.evaluations, int(ok.sum()),
                        CV.min(), CV.mean(), best[0], best[1]))

    log(0)
    for generation in range(1, args.max_gen + 1):
        cu, cr = make_offspring(U, R, problem, args, rng)
        cf, ccv = problem.evaluate(cu, cr)
        offspring_feasible += int((ccv <= 0).sum())
        U, R = np.concatenate([U, cu]), np.concatenate([R, cr])
        F, CV = np.concatenate([F, cf]), np.concatenate([CV, ccv])
        keep = select(F, CV, size)
        U, R, F, CV = U[keep], R[keep], F[keep], CV[keep]

        ok = CV <= 0
        if first_feasible is None and ok.any():
            first_feasible = generation
        # Nghiệm không khả thi ghi là inf để các script HV tự loại.
        trace[generation - 1] = np.where(ok[:, None], F, np.inf)
        if generation % args.log_every == 0 or generation == args.max_gen:
            log(generation)

    stats = {
        "initial_feasible": initial_feasible,
        "first_feasible_gen": -1 if first_feasible is None else first_feasible,
        "offspring_feasible_rate": offspring_feasible / (size * args.max_gen),
        "final_feasible": int((CV <= 0).sum()),
        "final_min_cv": CV.min(),
    }
    return U, R, F, CV, trace, history, stats


# ----------------------------------------------------------------------------
# Ghi kết quả
# ----------------------------------------------------------------------------
def append_row(path, header, row):
    try:  # chế độ "x" tránh ghi trùng header khi nhiều tiến trình cùng chạy
        with open(path, "x") as file:
            file.write(",".join(header) + "\n")
    except FileExistsError:
        pass
    with open(path, "a") as file:
        file.write(",".join(str(value) for value in row) + "\n")


def output_paths(root, name):
    return {
        "r": f"{root}/r/{ALGO}/{name}.txt",
        "u": f"{root}/u/{ALGO}/{name}.txt",
        "f": f"{root}/f/{ALGO}/{name}.csv",
        "history": f"{root}/history/{ALGO}/{name}.csv",
        "pareto": f"{root}/pareto/{ALGO}/{name}.csv",
    }


def save_run(paths, U, R, F, CV, trace, history):
    for path in paths.values():
        os.makedirs(os.path.dirname(path), exist_ok=True)
    ok = np.flatnonzero(CV <= 0)

    with open(paths["r"], "w") as file:
        for i in ok:
            file.write(f"{[float(r) if u else 0 for u, r in zip(U[i], R[i])]}\n")
    with open(paths["u"], "w") as file:
        for i in ok:
            file.write(f"{U[i].tolist()}\n")

    points = trace.reshape(-1, 2)
    finite = points[np.isfinite(points[:, 0])]
    nadir = finite.max(axis=0) if len(finite) else (math.inf, math.inf)
    with open(paths["f"], "w") as file:
        file.write(f"{nadir[0]:.0f} {nadir[1]}\n")
        file.writelines(f"{a:.0f} {b}\n" for a, b in points.tolist())

    with open(paths["history"], "w") as file:
        file.write("generation,evaluations,feasible,min_cv,mean_cv,best_f1,best_f2\n")
        file.writelines(",".join(str(v) for v in row) + "\n" for row in history)

    # Ghi pareto cuối cùng: có file này nghĩa là run đã hoàn tất.
    with open(paths["pareto"], "w") as file:
        for i in ok:
            file.write(f"{int(F[i, 0])}, {F[i, 1]}\n")


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Direct Mixed-Variable NSGA-II (không decoder)")
    p.add_argument("dataset", nargs="?", default="300_0")
    p.add_argument("--k", type=str, default="2.0")
    p.add_argument("--beta", type=str, default="1.0")
    p.add_argument("--gamma", type=str, default="0.5")
    p.add_argument("--r-max", type=float, default=500.0)
    p.add_argument("--pop-size", type=int, default=32)
    p.add_argument("--max-gen", type=int, default=10000)
    p.add_argument("--run-start", type=int, default=0)
    p.add_argument("--run-end", type=int, default=10)
    p.add_argument("--seed", type=int, default=2026, help="seed gốc; seed từng run được suy ra từ đây")
    p.add_argument("--init-r", choices=["log", "uniform"], default="log",
                   help="phân bố bán kính ban đầu")
    p.add_argument("--pm-u", type=float, default=1.0, help="xác suất đột biến vector u")
    p.add_argument("--n-flip", type=int, default=1, help="số bit lật mỗi lần đột biến")
    p.add_argument("--pc-r", type=float, default=0.9)
    p.add_argument("--eta-c", type=float, default=15.0)
    p.add_argument("--pm-r", type=float, default=0.1, help="xác suất đột biến mỗi bán kính")
    p.add_argument("--eta-m", type=float, default=20.0)
    p.add_argument("--log-every", type=int, default=100)
    p.add_argument("--result-root", default=None)
    args = p.parse_args(argv)
    if float(args.k) <= 1:
        p.error("--k phải lớn hơn 1")
    if float(args.beta) <= 0 or not 0 < float(args.gamma) <= 1:
        p.error("cần beta > 0 và 0 < gamma <= 1")
    if args.pop_size < 2 or args.pop_size % 2:
        p.error("--pop-size phải là số chẵn")
    if args.max_gen < 1 or args.log_every < 1:
        p.error("--max-gen và --log-every phải >= 1")
    if args.r_max <= 1:
        p.error("--r-max phải lớn hơn 1")
    return args


def default_root(args):
    setting = (float(args.gamma), float(args.beta), float(args.k))
    if setting == (0.5, 1.0, 2.0):
        return "./results/result"  # cấu hình mặc định của paper
    return f"./results/result_{args.gamma}_{args.beta}_{args.k}"


def main():
    args = parse_args()
    root = args.result_root or default_root(args)
    x = np.loadtxt(f"./dataset/{args.dataset}.txt", dtype=float)
    problem = Problem(x, float(args.k), float(args.beta), float(args.gamma), args.r_max)
    print(f"{ALGO} {args.dataset}: ghi vào {root}")

    for run in range(args.run_start, args.run_end):
        name = f"{ALGO}_{args.dataset}_{run}"
        paths = output_paths(root, name)
        if all(os.path.exists(path) for path in paths.values()):
            print("Skip", args.dataset, run)
            continue

        seed = zlib.crc32(f"{args.seed}|{args.dataset}|{run}".encode())
        start = time.time()
        U, R, F, CV, trace, history, stats = run_once(problem, args, seed)
        runtime = time.time() - start
        save_run(paths, U, R, F, CV, trace, history)

        append_row(
            f"{root}/{ALGO}_runs.csv",
            ["dataset", "run", "seed", "pop_size", "max_gen", "evaluations", "runtime_s",
             "init_r", "pm_u", "n_flip", "pc_r", "eta_c", "pm_r", "eta_m", *stats],
            [args.dataset, run, seed, args.pop_size, args.max_gen, problem.evaluations,
             f"{runtime:.3f}", args.init_r, args.pm_u, args.n_flip, args.pc_r, args.eta_c,
             args.pm_r, args.eta_m, *stats.values()],
        )
        with open(f"{root}/{ALGO}_time.csv", "a") as file:
            file.write(f"{args.pop_size}, {args.max_gen}, {args.dataset}, {run}, {runtime}\n")
        print(f"run {run}: {runtime:.1f}s, khả thi {stats['final_feasible']}/{args.pop_size}")


if __name__ == "__main__":
    main()
