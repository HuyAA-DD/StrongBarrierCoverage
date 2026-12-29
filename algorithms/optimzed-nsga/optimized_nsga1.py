"""RDC-NSGA-II cải tiến để tăng HV. Mô tả đầy đủ: readme1.md cùng thư mục.

Bốn kỹ thuật, bật/tắt độc lập để làm ablation:
    init : khởi tạo nhiều mật độ bật, từ vài sensor đến N/2 sensor
    ops  : ghép cặp theo f1, crossover theo đoạn, đột biến cục bộ (đổi chỗ/thêm/bớt/gộp/tách)
    hv   : bỏ nghiệm trùng và cắt front theo đóng góp hypervolume thay cho crowding distance
    real : decoder gán bán kính thực nhỏ nhất thay vì thử R = 1, 2, 3...

Chạy từ thư mục gốc của project:
    python3 algorithms/optimzed-nsga/optimized_nsga1.py 300_0                     # init,ops,hv
    python3 algorithms/optimzed-nsga/optimized_nsga1.py 300_0 --tech init         # chỉ một kỹ thuật
    python3 algorithms/optimzed-nsga/optimized_nsga1.py 300_0 --tech init,ops,hv,real
    python3 algorithms/optimzed-nsga/optimized_nsga1.py 300_0 --tech none         # RDC-NSGA-II gốc
"""
import argparse
import math
import os
import sys
import time
import zlib

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dataset_path import dataset_path  # noqa: E402
from radius_decoder import BARRIER_LENGTH, R_U_MAX, RadiusDecoder  # noqa: E402

TECHNIQUES = ("init", "ops", "hv", "real")
EPS = 1e-9  # nới bán kính thực để sai số số học không tạo khe hở


# ----------------------------------------------------------------------------
# Decoder
# ----------------------------------------------------------------------------
class IntegerDecoder(RadiusDecoder):
    """RadiusDecoder gốc, chỉ thêm bộ nhớ đệm nên kết quả không đổi."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._outer_cache, self._pair_cache = {}, {}

    def _outermost(self, distance):
        if distance not in self._outer_cache:
            self._outer_cache[distance] = super()._outermost(distance)
        return self._outer_cache[distance]

    def _next_sensor(self, r1, x1, x2):
        key = (x2 - x1, r1)
        if key not in self._pair_cache:
            self._pair_cache[key] = super()._next_sensor(r1, x1, x2)
        return self._pair_cache[key]


class RealDecoder(RadiusDecoder):
    """Vẫn tham lam từ trái sang phải, nhưng R là số thực nhỏ nhất (công thức đóng)."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Đuôi dài nhất mà MỘT sensor còn đạt gamma.
        self.single = math.log(1.0 / self.gamma) / self.beta

    def _limit(self, r):
        return (r, True) if r <= self.r_max else (self.r_max, False)

    def _outermost(self, distance):
        c = self.k - 1
        return self._limit(max((distance - self.single) / c, distance / self.k) + EPS)

    def _next_sensor(self, r1, x1, x2):
        c = self.k - 1
        need = x2 - x1 - c * r1
        if need <= min(self.single, r1):
            return 0, True  # một mình sensor trái đã đạt gamma tới x2
        r2 = max(
            (need - min(self.max_gap, r1 + self.single)) / c,  # điểm giữa, và sau điểm cắt của sensor trái
            (need - min(self.single, r1)) / self.k,            # trước điểm cắt của sensor phải
        )
        return self._limit(min(r2, need / c) + EPS)


class Problem:
    def __init__(self, x, k, beta, gamma, r_max, real):
        self.n, self.k, self.beta = len(x), k, beta
        self.x = [int(v) for v in x]
        self.decoder = (RealDecoder if real else IntegerDecoder)(
            x, k, beta, gamma, r_max, BARRIER_LENGTH
        )
        self.evaluations = 0

    def energy(self, r):
        c, beta = self.k - 1.0, self.beta
        w = math.exp(-beta * r)
        return (
            0.5 * (c * r) ** 2
            + (1.0 - w * (1.0 + beta * r)) / beta**2
            + c * r * (1.0 - w) / beta
        )

    def evaluate(self, gene):
        self.evaluations += 1
        radii, cv = self.decoder.decode(gene)
        positive = [r for r in radii if r > 0]
        return len(positive), sum(map(self.energy, positive)), cv


class Individual:
    __slots__ = ("gene", "f1", "f2", "cv")

    def __init__(self, gene, problem):
        self.gene = gene
        self.f1, self.f2, self.cv = problem.evaluate(gene)


# ----------------------------------------------------------------------------
# init: khởi tạo nhiều mật độ
# ----------------------------------------------------------------------------
def initialize(problem, size, multi_density, min_active, rng):
    """Gốc: Bernoulli(0.5). init: mật độ cách đều theo thang log trên [min_active/N, 0.5]."""
    n = problem.n
    low = min(0.5, min_active / n)
    density = np.geomspace(low, 0.5, size) if multi_density else np.full(size, 0.5)
    population = []
    for p in density:
        gene = rng.random(n) < p
        while not gene.any():
            gene = rng.random(n) < p
        population.append(Individual(gene.astype(np.int8).tolist(), problem))
    return population


# ----------------------------------------------------------------------------
# Toán tử gốc của RDC-NSGA-II
# ----------------------------------------------------------------------------
def block_crossover(a, b, rng, block=2):
    c, d = [], []
    for start, coin in zip(range(0, len(a), block), rng.random((len(a) + block - 1) // block).tolist()):
        end = start + block
        c += a[start:end] if coin > 0.5 else b[start:end]
        d += b[start:end] if coin > 0.5 else a[start:end]
    return c, d


def flip_mutation(gene, rng, count=10):
    gene = gene[:]
    for i in rng.integers(0, len(gene), size=count).tolist():
        gene[i] ^= 1
    return gene


def original_offspring(population, rng, p_mutation=0.3):
    order = rng.permutation(len(population)).tolist()
    children = []
    for i, j in zip(order[0::2], order[1::2]):
        for child in block_crossover(population[i].gene, population[j].gene, rng):
            children.append(flip_mutation(child, rng) if rng.random() < p_mutation else child)
    return children


# ----------------------------------------------------------------------------
# ops: toán tử giữ cấu trúc cục bộ của barrier
# ----------------------------------------------------------------------------
def segment_crossover(a, b, rng):
    """Đổi một đoạn barrier liên tục giữa hai cha mẹ."""
    lo, hi = sorted(rng.integers(0, len(a) + 1, size=2).tolist())
    return a[:lo] + b[lo:hi] + a[hi:], b[:lo] + a[lo:hi] + b[hi:]


def local_mutation(gene, window, rng):
    """Một thay đổi nhỏ, chọn đều trong năm kiểu:

    swap  : thay một sensor bật bằng một sensor tắt gần nó (f1 giữ nguyên)
    add   : bật thêm một sensor
    drop  : tắt một sensor
    merge : thay hai sensor bật kề nhau bằng một sensor ở giữa (f1 giảm)
    split : thay một sensor bật bằng hai sensor hai bên (f1 tăng)
    """
    gene = gene[:]
    n = len(gene)
    active = [i for i, bit in enumerate(gene) if bit]
    if not active:
        gene[int(rng.integers(n))] = 1
        return gene
    kind = int(rng.integers(5))
    pick = int(rng.integers(len(active)))
    g = active[pick]
    if kind == 0:
        near = [i for i in range(max(0, g - window), min(n, g + window + 1)) if not gene[i]]
        if near:
            gene[g] = 0
            gene[near[int(rng.integers(len(near)))]] = 1
    elif kind == 1:
        gene[int(rng.integers(n))] = 1
    elif kind == 2:
        if len(active) > 1:
            gene[g] = 0
    elif kind == 3:
        if pick + 1 < len(active):
            h = active[pick + 1]
            gene[g] = gene[h] = 0
            gene[int(rng.integers(g, h + 1))] = 1
    else:
        left = active[pick - 1] + 1 if pick > 0 else 0
        right = active[pick + 1] if pick + 1 < len(active) else n
        if left < g and g + 1 < right:
            gene[g] = 0
            gene[int(rng.integers(left, g))] = 1
            gene[int(rng.integers(g + 1, right))] = 1
    return gene


def structured_offspring(population, args, rng):
    """Nửa số thế hệ ghép cha mẹ có f1 gần nhau, nửa còn lại ghép ngẫu nhiên."""
    size = len(population)
    if rng.random() < 0.5:
        order = sorted(range(size), key=lambda i: population[i].f1)
        shift = int(rng.integers(2))  # đổi cách ghép (0,1),(2,3).. và (1,2),(3,4)..
        order = order[shift:] + order[:shift]
    else:
        order = rng.permutation(size).tolist()
    children = []
    for i, j in zip(order[0::2], order[1::2]):
        a, b = population[i].gene, population[j].gene
        if rng.random() < args.pc:
            cross = segment_crossover if rng.random() < 0.5 else block_crossover
            pair = cross(a, b, rng)
        else:
            pair = a, b
        children += [local_mutation(child, args.window, rng) for child in pair]
    return children


# ----------------------------------------------------------------------------
# Chọn lọc
# ----------------------------------------------------------------------------
def constrained_fronts(population):
    """Non-dominated sorting cho hai mục tiêu với constrained domination (Deb, 2002)."""
    feasible = sorted((p for p in population if p.cv == 0), key=lambda p: (p.f1, p.f2))
    fronts, tails = [], []  # tails[i]: (f1, f2) của nghiệm cuối cùng thuộc front i
    for p in feasible:
        # Nghiệm cuối của front trội p khi f2 nhỏ hơn, hoặc f2 bằng và f1 nhỏ hơn.
        i = 0
        while i < len(fronts) and (tails[i][1] < p.f2 or (tails[i][1] == p.f2 and tails[i][0] < p.f1)):
            i += 1
        if i == len(fronts):
            fronts.append([])
            tails.append(None)
        fronts[i].append(p)
        tails[i] = (p.f1, p.f2)
    for p in sorted((p for p in population if p.cv > 0), key=lambda p: p.cv):
        if fronts and fronts[-1][0].cv == p.cv:
            fronts[-1].append(p)
        else:
            fronts.append([p])
    return fronts


def crowding_truncate(front, room):
    distance = {id(p): 0.0 for p in front}
    if len(front) <= 2:
        return front[:room]
    for name in ("f1", "f2"):
        order = sorted(front, key=lambda p: getattr(p, name))
        distance[id(order[0])] = distance[id(order[-1])] = math.inf
        span = getattr(order[-1], name) - getattr(order[0], name)
        if span > 0:
            for a, p, b in zip(order, order[1:], order[2:]):
                distance[id(p)] += (getattr(b, name) - getattr(a, name)) / span
    return sorted(front, key=lambda p: -distance[id(p)])[:room]


def hv_truncate(front, room):
    """Bỏ dần nghiệm đóng góp hypervolume ít nhất (SMS-EMOA); luôn giữ hai đầu front."""
    if front[0].cv > 0:
        return front[:room]
    front = sorted(front, key=lambda p: p.f1)
    span1 = max(front[-1].f1 - front[0].f1, 1e-12)
    span2 = max(front[0].f2 - front[-1].f2, 1e-12)

    def contribution(i):
        if i == 0 or i == len(front) - 1:
            return math.inf
        return (front[i + 1].f1 - front[i].f1) / span1 * (front[i - 1].f2 - front[i].f2) / span2

    gain = [contribution(i) for i in range(len(front))]
    while len(front) > max(room, 2):
        i = gain.index(min(gain))
        del front[i], gain[i]
        for j in (i - 1, i):  # chỉ hai láng giềng đổi đóng góp
            gain[j] = contribution(j)
    return front[:room]


def survive(population, size, use_hv):
    spare = []
    if use_hv:  # mỗi điểm (f1, f2) chỉ giữ một nghiệm; bản trùng chỉ dùng để lấp chỗ
        seen, unique = set(), []
        for p in population:
            point = (p.f1, round(p.f2, 9), p.cv)
            (spare if point in seen else unique).append(p)
            seen.add(point)
        population = unique
    chosen = []
    for front in constrained_fronts(population):
        room = size - len(chosen)
        if len(front) > room:
            front = (hv_truncate if use_hv else crowding_truncate)(front, room)
        chosen += front
        if len(chosen) == size:
            return chosen
    return chosen + spare[: size - len(chosen)]


# ----------------------------------------------------------------------------
# Một run
# ----------------------------------------------------------------------------
def run_once(problem, args, tech, seed):
    rng = np.random.default_rng(seed)
    problem.evaluations = 0
    size = args.pop_size
    population = initialize(problem, size, "init" in tech, args.min_active, rng)
    trace = np.empty((args.max_gen, size, 2))
    for generation in range(args.max_gen):
        if "ops" in tech:
            genes = structured_offspring(population, args, rng)
        else:
            genes = original_offspring(population, rng)
        population = population + [Individual(gene, problem) for gene in genes]
        population = survive(population, size, "hv" in tech)
        trace[generation] = [
            (p.f1, p.f2) if p.cv == 0 else (math.inf, math.inf) for p in population
        ]
    return population, trace


# ----------------------------------------------------------------------------
# Ghi kết quả (cùng định dạng với nsga_exp.py)
# ----------------------------------------------------------------------------
def algorithm_name(tech):
    """nsga_opt = init,ops,hv; nsga_opt_real = cả bốn; còn lại nối tên kỹ thuật."""
    if not tech:
        return "nsga_base"
    if set(tech) >= {"init", "ops", "hv"}:
        return "nsga_opt_real" if "real" in tech else "nsga_opt"
    return "nsga_" + "_".join(tech)


def output_paths(root, algo, name):
    return {
        "r": f"{root}/r/{algo}/{name}.txt",
        "f": f"{root}/f/{algo}/{name}.csv",
        "pareto": f"{root}/pareto/{algo}/{name}.csv",
    }


def save_run(paths, problem, population, trace):
    for path in paths.values():
        os.makedirs(os.path.dirname(path), exist_ok=True)
    feasible = [p for p in population if p.cv == 0]
    with open(paths["r"], "w") as file:
        for p in feasible:
            file.write(f"{problem.decoder.decode(p.gene)[0]}\n")

    points = trace.reshape(-1, 2)
    finite = points[np.isfinite(points[:, 0])]
    worst = finite.max(axis=0) if len(finite) else (0, 0)
    with open(paths["f"], "w") as file:
        file.write(f"{worst[0]:.0f} {worst[1]}\n")
        file.writelines(f"{a:.0f} {b}\n" for a, b in points.tolist())

    # Ghi pareto cuối cùng: có file này nghĩa là run đã hoàn tất.
    with open(paths["pareto"], "w") as file:
        for p in feasible:
            file.write(f"{p.f1}, {p.f2}\n")


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="RDC-NSGA-II cải tiến")
    p.add_argument("dataset", nargs="?", default="300_0")
    p.add_argument("--tech", default="init,ops,hv",
                   help="danh sách kỹ thuật cách nhau bởi dấu phẩy, hoặc none")
    p.add_argument("--k", type=str, default="2.0")
    p.add_argument("--beta", type=str, default="1.0")
    p.add_argument("--gamma", type=str, default="0.5")
    p.add_argument("--r-max", type=int, default=R_U_MAX)
    p.add_argument("--pop-size", type=int, default=32)
    p.add_argument("--max-gen", type=int, default=10000)
    p.add_argument("--run-start", type=int, default=0)
    p.add_argument("--run-end", type=int, default=10)
    p.add_argument("--seed", type=int, default=2026, help="seed gốc; seed từng run được suy ra từ đây")
    p.add_argument("--min-active", type=float, default=3.0,
                   help="[init] số sensor bật kỳ vọng của cá thể thưa nhất")
    p.add_argument("--pc", type=float, default=0.5, help="[ops] xác suất crossover")
    p.add_argument("--window", type=int, default=5, help="[ops] khoảng đổi chỗ, tính theo số sensor")
    p.add_argument("--result-root", default=None)
    args = p.parse_args(argv)
    names = [] if args.tech == "none" else args.tech.split(",")
    if set(names) - set(TECHNIQUES):
        p.error(f"--tech chỉ nhận none hoặc {','.join(TECHNIQUES)}")
    args.tech = [name for name in TECHNIQUES if name in names]
    if float(args.k) <= 1 or float(args.beta) <= 0 or not 0 < float(args.gamma) <= 1:
        p.error("cần k > 1, beta > 0 và 0 < gamma <= 1")
    if args.pop_size < 4 or args.pop_size % 2:
        p.error("--pop-size phải là số chẵn >= 4")
    if args.max_gen < 1 or args.window < 1 or args.min_active <= 0 or not 0 <= args.pc <= 1:
        p.error("cần --max-gen >= 1, --window >= 1, --min-active > 0 và 0 <= --pc <= 1")
    return args


def default_root(args):
    if (float(args.gamma), float(args.beta), float(args.k)) == (0.5, 1.0, 2.0):
        return "./results/result"  # cấu hình mặc định của paper
    return f"./results/result_{args.gamma}_{args.beta}_{args.k}"


def main():
    args = parse_args()
    root = args.result_root or default_root(args)
    algo = algorithm_name(args.tech)
    x = np.loadtxt(dataset_path(args.dataset), dtype=int)
    problem = Problem(x, float(args.k), float(args.beta), float(args.gamma),
                      args.r_max, "real" in args.tech)
    print(f"{algo} {args.dataset}: ghi vào {root}")

    for run in range(args.run_start, args.run_end):
        paths = output_paths(root, algo, f"{algo}_{args.dataset}_{run}")
        if all(os.path.exists(path) for path in paths.values()):
            print("Skip", args.dataset, run)
            continue
        seed = zlib.crc32(f"{args.seed}|{args.dataset}|{run}".encode())
        start = time.time()
        population, trace = run_once(problem, args, args.tech, seed)
        runtime = time.time() - start
        save_run(paths, problem, population, trace)
        with open(f"{root}/{algo}_time.csv", "a") as file:
            file.write(f"{args.pop_size}, {args.max_gen}, {args.dataset}, {run}, {runtime}\n")
        feasible = sum(p.cv == 0 for p in population)
        print(f"run {run}: {runtime:.1f}s, {problem.evaluations} đánh giá, khả thi {feasible}/{args.pop_size}")


if __name__ == "__main__":
    main()
