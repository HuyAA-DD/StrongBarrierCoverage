import argparse
import sys
import math
import time
import random
import numpy as np
import os
from dataset_path import dataset_path
from gpu_utils import xp, has_gpu
from multi_density import multi_density_genes
from radius_decoder import R_U_MAX, RadiusDecoder

parser = argparse.ArgumentParser()
parser.add_argument("dataset", nargs="?", default="250_0")
parser.add_argument("--gpu", action="store_true", help="use GPU backend when available")
parser.add_argument("--k", type=str, default="2.0")
parser.add_argument("--beta", type=str, default="1.0")
parser.add_argument("--gamma", type=str, default="0.5")
parser.add_argument("--max-gen", type=int, default=10000)
parser.add_argument("--run-start", type=int, default=0)
parser.add_argument("--run-end", type=int, default=10)
parser.add_argument("--progress-interval", type=int, default=100)
parser.add_argument("--r-max", type=int, default=R_U_MAX, help="maximum R_U")
parser.add_argument("--seed", type=int, default=None, help="base seed; run r uses seed + r")
parser.add_argument("--result-root", default=None, help="output folder")
parser.add_argument("--init", choices=["random", "multi"], default="random",
                    help="random: Bernoulli(0.5); multi: nhiều mật độ, ghi kết quả dưới tên moead_init")
args = parser.parse_args()

dataset = args.dataset
ALGO = "moead_init" if args.init == "multi" else "moead"
USE_GPU = args.gpu and has_gpu

input_file = dataset_path(dataset)
print("moead", dataset, "backend=GPU" if USE_GPU else "backend=CPU", flush=True)

x_corr = np.loadtxt(input_file, dtype=int)
num_sensor = len(x_corr)

inf = 99999
pop_size = 32 
max_gen = args.max_gen # Gốc là 10000
p_mutation = 0.3
neighbor_size = 6
barrier_length = 1000
k = float(args.k)
if k <= 1:
    raise ValueError("--k must be greater than 1.0")
k_minus_1 = k - 1
beta = float(args.beta)
gamma = float(args.gamma)
RESULT_ROOT = args.result_root or f"./results/result_{args.gamma}_{args.beta}_{args.k}"

run_start = args.run_start
run_end = args.run_end # gốc là 10
progress_interval = args.progress_interval

lamb = [] # lưu trữ các bài toán con 
z = [None, None] # z lí tưởng 
z_nad = [None, None] # z tệ nhất 


def ensure_dirs():
    os.makedirs(f"{RESULT_ROOT}/r/{ALGO}", exist_ok=True)
    os.makedirs(f"{RESULT_ROOT}/f/{ALGO}", exist_ok=True)
    os.makedirs(f"{RESULT_ROOT}/pareto/{ALGO}", exist_ok=True)


def init_lambda(pop_size): # khởi tạo cá bài toán con 
    step = 1 / (pop_size + 1) # chia trọng số đảm bảo phân phối đều 
    for i in range(1, pop_size + 1):
        a = i * step
        b = 1 - a
        lamb.append([round(a, 2), round(b, 2)])


init_lambda(pop_size)


def search_neighbor():
    lamb_array = np.array(lamb) # mảng pop_size * pop_size 
    distances = np.sqrt(
        ((lamb_array[:, np.newaxis, :] - lamb_array[np.newaxis, :, :]) ** 2).sum(axis=2) #khoảng cách Euclid giữa 2 bài toán 
    )

    np.fill_diagonal(distances, np.inf) # fill đường chéo = vô cùng 

    neighbors = [
        np.argsort(distances[i])[:neighbor_size].tolist() for i in range(pop_size) # Sắp xếp theo hàng xóm gần nhất 
    ]

    return neighbors


search_neighbor()


def mutation(gene):
    new_gene = gene[:]
    for _ in range(10):
        index = random.randint(0, num_sensor - 1)
        new_gene[index] ^= 1
    return new_gene


def crossover(parent1, parent2):
    gap = 2
    child1, child2 = [], []

    for i in range(0, num_sensor, gap):
        if random.random() > 0.5:
            child1.extend(parent1[i : i + gap])
            child2.extend(parent2[i : i + gap])
        else:
            child1.extend(parent2[i : i + gap])
            child2.extend(parent1[i : i + gap])

    # mutation
    if random.random() < p_mutation:
        child1 = mutation(child1)
    if random.random() < p_mutation:
        child2 = mutation(child2)

    return child1, child2


decoder = RadiusDecoder(x_corr, k, beta, gamma, args.r_max, barrier_length)


def calc_energy_consumption(r_u):
    term1 = 1 / 2 * (k_minus_1 * r_u) ** 2
    exp_beta = math.exp(-beta * r_u)
    term2 = (1 - exp_beta * (1 + beta * r_u)) / (beta**2)
    term3 = (k_minus_1 * r_u * (1 - exp_beta)) / beta
    total_energy_consumption = term1 + term2 + term3
    return total_energy_consumption


def evaluate(gene):
    all_r_u, cv = decoder.decode(gene)
    total_active_sensor = sum(1 for r in all_r_u if r > 0)  # sensor có R = 0 coi như tắt

    if USE_GPU:
        arr = xp.asarray(all_r_u, dtype=xp.float64)
        term1 = 1 / 2 * (k_minus_1 * arr) ** 2
        exp_beta = xp.exp(-beta * arr)
        term2 = (1 - exp_beta * (1 + beta * arr)) / (beta**2)
        term3 = (k_minus_1 * arr * (1 - exp_beta)) / beta
        energy_arr = term1 + term2 + term3
        total_energy_consumption = float(xp.sum(energy_arr[arr > 0]))
    else:
        total_energy_consumption = sum(calc_energy_consumption(r) for r in all_r_u if r > 0)

    return total_active_sensor, total_energy_consumption, cv


def calc_fitness(f1, f2, z, z_nad, lamb_i):
    fitness = 0
    fitness += ((f1 - z[0]) / z_nad[0] - z[0]) / lamb_i[0]
    fitness += ((f2 - z[1]) / z_nad[1] - z[1]) / lamb_i[1]

    return fitness


class Individual: # Lớp biểu diễn cá thể 
    def __init__(self):
        self.f1 = None  # number of active sensor
        self.f2 = None  # total energy consumption
        self.cv = None  # coverage violation, 0 = feasible
        self.r = None  # [100, 0, 59, 74, 0]
        self.gene = None  # [1, 0, 1, 1, 0]


def init_population(pop_size): #khởi tạo quần thể 
    population = []
    # Bài toán con i nhỏ ưu tiên ít sensor, nên gene được xếp từ thưa đến dày.
    genes = multi_density_genes(pop_size, num_sensor) if args.init == "multi" else None
    for i in range(pop_size):
        individual = Individual()
        if genes:
            individual.gene = genes[i]
        else:
            individual.gene = [random.randint(0, 1) for _ in range(num_sensor)]
            while sum(individual.gene) == 0:
                individual.gene = [random.randint(0, 1) for _ in range(num_sensor)]
        individual.f1, individual.f2, individual.cv = evaluate(individual.gene)
        population.append(individual)
    return population


def main():
    ensure_dirs()
    print(f"Writing outputs to {RESULT_ROOT}", flush=True)

    for run in range(run_start, run_end, 1):
        
        output_paths = [
            f"{RESULT_ROOT}/r/{ALGO}/{ALGO}_{dataset}_{run}.txt",
            f"{RESULT_ROOT}/f/{ALGO}/{ALGO}_{dataset}_{run}.csv",
            f"{RESULT_ROOT}/pareto/{ALGO}/{ALGO}_{dataset}_{run}.csv",
        ]
        if all(os.path.exists(path) for path in output_paths): #Bỏ qua dataset đã chạy rồi
            print("Skip", dataset, run, flush=True)
            continue

        print("-moead run", run, flush=True)
        if args.seed is not None:
            random.seed(args.seed + run)
            np.random.seed(args.seed + run)
        time_start = time.time()

        archive_f = []
        neighbors = search_neighbor()
        population = init_population(pop_size)

        valid = [ind for ind in population if ind.cv == 0] or population
        z = [min(ind.f1 for ind in valid), min(ind.f2 for ind in valid)]
        z_nad = [max(ind.f1 for ind in valid), max(ind.f2 for ind in valid)]

        for generation in range(max_gen):
            if progress_interval > 0 and (generation + 1) % progress_interval == 0:
                print("moead", generation + 1, flush=True)
            for i, ind in enumerate(population):
                lamb_i = lamb[i]
                # So sánh theo (cv, fitness): nghiệm khả thi luôn đứng trước
                ind_fit = (ind.cv, calc_fitness(ind.f1, ind.f2, z, z_nad, lamb_i))
                neighbor_index = random.randint(0, neighbor_size - 1)
                neighbor = neighbors[i][neighbor_index]
                neighbor_gene = population[neighbor].gene

                # Mỗi bài toán con chỉ đánh giá MỘT con: 32 lần mỗi thế hệ, bằng các thuật toán khác
                child = Individual()
                child.gene, _ = crossover(ind.gene, neighbor_gene)
                child.f1, child.f2, child.cv = evaluate(child.gene)
                child_fit = (child.cv, calc_fitness(child.f1, child.f2, z, z_nad, lamb_i))

                if child_fit <= ind_fit:
                    population[i] = child
                    if child.cv == 0:
                        z[0] = min(z[0], child.f1)
                        z[1] = min(z[1], child.f2)

            valid = [ind for ind in population if ind.cv == 0] or population
            z_nad[0] = max(ind.f1 for ind in valid)
            z_nad[1] = max(ind.f2 for ind in valid)

            archive_f.extend(
                [ind.f1, ind.f2] if ind.cv == 0 else [math.inf, math.inf]
                for ind in population
            )

        feasible = [ind for ind in population if ind.cv == 0]
        print("-moead run", run, "feasible", len(feasible), "/", len(population))

        with open(f"{RESULT_ROOT}/r/{ALGO}/{ALGO}_{dataset}_{run}.txt", "w") as file:
            pass

        for ind in feasible:
            r, _ = decoder.decode(ind.gene)
            with open(f"{RESULT_ROOT}/r/{ALGO}/{ALGO}_{dataset}_{run}.txt", "a") as file:
                file.write(f"{r}\n") #bán kính của từng sensor trong pareto cuối cùng 

        with open(f"{RESULT_ROOT}/f/{ALGO}/{ALGO}_{dataset}_{run}.csv", "w") as file:
            file.write(
                f"{max((p[0] for p in archive_f if p[0] < math.inf), default=0)} {max((p[1] for p in archive_f if p[1] < math.inf), default=0)}\n" #nadir point
            )
            for item in archive_f:
                file.write(f"{item[0]} {item[1]}\n") #vẽ phân bố pareto qua các thế hệ

        with open(f"{RESULT_ROOT}/{ALGO}_time.csv", "a") as file:
            file.write(
                f"{pop_size}, {max_gen}, {dataset}, {run}, {time.time() - time_start}\n" #thời gian chạy với các tham số 
            )

        with open(f"{RESULT_ROOT}/pareto/{ALGO}/{ALGO}_{dataset}_{run}.csv", "w") as file:
            for ind in feasible:
                file.write(f"{ind.f1}, {ind.f2}\n") #biên pareto cuối 


if __name__ == "__main__":
    main()
