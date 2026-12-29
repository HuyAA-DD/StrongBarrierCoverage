import argparse
import math
import os
import random
import time

import numpy as np

from dataset_path import dataset_path
from multi_density import multi_density_genes
from radius_decoder import R_U_MAX, endpoint_ok, pair_ok


parser = argparse.ArgumentParser()
parser.add_argument("dataset", nargs="?", default="300_0")
parser.add_argument(
    "--gpu",
    action="store_true",
    help="accepted for compatibility; scalar common-radius evaluation uses CPU",
)
parser.add_argument("--k", type=float, default=2.0)
parser.add_argument("--beta", type=float, default=1.0)
parser.add_argument("--gamma", type=float, default=0.5)
parser.add_argument("--max-radius", type=int, default=R_U_MAX)
parser.add_argument("--max-gen", type=int, default=10000)
parser.add_argument("--run-start", type=int, default=0)
parser.add_argument("--run-end", type=int, default=10)
parser.add_argument("--seed", type=int, default=None, help="base seed; run r uses seed + r")
parser.add_argument("--result-root", default="./results/result", help="output folder")
parser.add_argument(
    "--init",
    choices=["random", "multi"],
    default="random",
    help="random: Bernoulli(0.5); multi: nhiều mật độ, ghi kết quả dưới tên weak_decoder_init",
)
args = parser.parse_args()

if args.k <= 1:
    parser.error("--k must be greater than 1")
if args.beta <= 0:
    parser.error("--beta must be greater than 0")
if not 0 < args.gamma <= 1:
    parser.error("--gamma must be in the interval (0, 1]")
if args.max_radius < 1:
    parser.error("--max-radius must be at least 1")

dataset = args.dataset

input_file = dataset_path(dataset)
x_corr = np.atleast_1d(np.loadtxt(input_file, dtype=int))
num_sensor = len(x_corr)

pop_size = 32
max_gen = args.max_gen
p_mutation = 0.3
barrier_length = 1000
k = args.k
k_minus_1 = k - 1
beta = args.beta
gamma = args.gamma
max_radius = args.max_radius

if num_sensor == 0:
    parser.error(f"dataset {input_file} contains no sensors")
if np.any(np.diff(x_corr) < 0):
    parser.error(f"sensor coordinates in {input_file} must be sorted")
if x_corr[0] < 0 or x_corr[-1] > barrier_length:
    parser.error(
        f"sensor coordinates in {input_file} must be within [0, {barrier_length}]"
    )

result_root = args.result_root
algorithm_name = "weak_decoder_init" if args.init == "multi" else "weak_decoder"
run_start = args.run_start
run_end = args.run_end

inf = 1000000000000000000
infeasible_f1 = num_sensor + 1
infeasible_f2 = 1000000000000000000000000000000
evaluation_cache = {}


def ensure_dirs():
    os.makedirs(f"{result_root}/r/{algorithm_name}", exist_ok=True)
    os.makedirs(f"{result_root}/f/{algorithm_name}", exist_ok=True)
    os.makedirs(f"{result_root}/pareto/{algorithm_name}", exist_ok=True)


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

    if random.random() < p_mutation:
        child1 = mutation(child1)
    if random.random() < p_mutation:
        child2 = mutation(child2)

    return child1, child2


def uniform_radius_is_feasible(endpoint_distance, max_gap, radius):
    """Check the farther barrier end and the widest gap for a common radius."""
    return endpoint_ok(endpoint_distance, radius, k, beta, gamma) and pair_ok(
        max_gap, radius, radius, k, beta, gamma
    )


def minimum_common_radius(active_positions):
    """Return the smallest feasible common radius, or None if capped out."""
    endpoint_distance = max(active_positions[0], barrier_length - active_positions[-1])

    max_gap = max(
        (right - left for left, right in zip(active_positions, active_positions[1:])),
        default=0,
    )

    if not uniform_radius_is_feasible(endpoint_distance, max_gap, max_radius):
        return None

    low, high = 1, max_radius
    while low < high:
        middle = (low + high) // 2
        if uniform_radius_is_feasible(endpoint_distance, max_gap, middle):
            high = middle
        else:
            low = middle + 1

    return low


def weak_radius_decoder(gene):
    """Assign the smallest feasible common radius to all active sensors."""
    active_indices = [i for i, bit in enumerate(gene) if bit == 1]
    if not active_indices:
        return [0] * num_sensor, False

    active_positions = [int(x_corr[i]) for i in active_indices]
    radius = minimum_common_radius(active_positions)
    if radius is None:
        return [0] * num_sensor, False

    all_r_u = [0] * num_sensor
    for index in active_indices:
        all_r_u[index] = radius
    return all_r_u, True


def calc_energy_consumption(radius):
    term1 = 0.5 * (k_minus_1 * radius) ** 2
    exp_beta = math.exp(-beta * radius)
    term2 = (1 - exp_beta * (1 + beta * radius)) / (beta**2)
    term3 = (k_minus_1 * radius * (1 - exp_beta)) / beta
    return term1 + term2 + term3


def evaluate(gene):
    key = bytes(gene)
    cached = evaluation_cache.get(key)
    if cached is not None:
        return cached

    active_indices = [i for i, bit in enumerate(gene) if bit == 1]
    if not active_indices:
        result = (infeasible_f1, infeasible_f2)
        evaluation_cache[key] = result
        return result

    active_positions = [int(x_corr[i]) for i in active_indices]
    radius = minimum_common_radius(active_positions)
    if radius is None:
        result = (infeasible_f1, infeasible_f2)
        evaluation_cache[key] = result
        return result

    total_active_sensor = len(active_indices)
    total_energy = total_active_sensor * calc_energy_consumption(radius)
    result = (total_active_sensor, total_energy)
    evaluation_cache[key] = result
    return result


class Individual:
    def __init__(self):
        self.f1 = None
        self.f2 = None
        self.gene = None
        self.rank = None
        self.crowding_distance = 0.0


def make_individual(gene):
    individual = Individual()
    individual.gene = gene
    individual.f1, individual.f2 = evaluate(gene)
    return individual


def random_gene():
    return [random.randint(0, 1) for _ in range(num_sensor)]


def init_population(size):
    if args.init == "multi":
        return [make_individual(gene) for gene in multi_density_genes(size, num_sensor)]

    population = []
    for _ in range(size):
        gene = random_gene()
        while not any(gene):
            gene = random_gene()
        population.append(make_individual(gene))

    return population


def dominates(first, second):
    return (
        first.f1 <= second.f1
        and first.f2 <= second.f2
        and (first.f1 < second.f1 or first.f2 < second.f2)
    )


def non_dominated_rank(population):
    size = len(population)
    ranks = [0] * size
    dominating_list = [[] for _ in range(size)]
    dominated_count = [0] * size

    for i in range(size):
        for j in range(i + 1, size):
            if dominates(population[i], population[j]):
                dominating_list[i].append(j)
                dominated_count[j] += 1
            elif dominates(population[j], population[i]):
                dominating_list[j].append(i)
                dominated_count[i] += 1

    current_rank = 0
    current_front = [i for i in range(size) if dominated_count[i] == 0]

    while current_front:
        next_front = []
        for i in current_front:
            ranks[i] = current_rank
            for j in dominating_list[i]:
                dominated_count[j] -= 1
                if dominated_count[j] == 0:
                    next_front.append(j)
        current_front = next_front
        current_rank += 1

    return ranks


def add_crowding_distance(population, objective):
    population.sort(key=lambda individual: getattr(individual, objective))
    population[0].crowding_distance = inf
    population[-1].crowding_distance = inf

    minimum = getattr(population[0], objective)
    maximum = getattr(population[-1], objective)
    if maximum == minimum:
        return

    for i in range(1, len(population) - 1):
        previous_value = getattr(population[i - 1], objective)
        next_value = getattr(population[i + 1], objective)
        population[i].crowding_distance += (next_value - previous_value) / (
            maximum - minimum
        )


def calc_crowding_distance(population):
    if len(population) <= 2:
        for individual in population:
            individual.crowding_distance = inf
        return population

    for individual in population:
        individual.crowding_distance = 0.0

    add_crowding_distance(population, "f1")
    add_crowding_distance(population, "f2")
    population.sort(key=lambda individual: individual.crowding_distance, reverse=True)
    return population


def main():
    ensure_dirs()
    print(f"-{algorithm_name} {dataset} backend=CPU-scalar")
    if args.gpu:
        print("--gpu is unnecessary: common-radius energy is evaluated as a scalar")
    print(f"Writing outputs to {result_root}")

    for run in range(run_start, run_end):
        output_paths = [
            f"{result_root}/r/{algorithm_name}/{algorithm_name}_{dataset}_{run}.txt",
            f"{result_root}/f/{algorithm_name}/{algorithm_name}_{dataset}_{run}.csv",
            f"{result_root}/pareto/{algorithm_name}/{algorithm_name}_{dataset}_{run}.csv",
        ]

        if all(os.path.exists(path) for path in output_paths):
            print("Skip", dataset, run)
            continue

        print(f"-{algorithm_name} run", run)
        if args.seed is not None:
            random.seed(args.seed + run)
            np.random.seed(args.seed + run)
        time_start = time.time()
        evaluation_cache.clear()
        archive_f = []
        population = init_population(pop_size)

        for generation in range(max_gen):
            if (generation + 1) % 100 == 0:
                print(f"-{algorithm_name}", generation + 1)

            np.random.shuffle(population)
            for i in range(0, pop_size, 2):
                child1_gene, child2_gene = crossover(
                    population[i].gene, population[i + 1].gene
                )
                population.extend(
                    [make_individual(child1_gene), make_individual(child2_gene)]
                )

            ranks = non_dominated_rank(population)
            for i, individual in enumerate(population):
                individual.rank = ranks[i]

            rank = 0
            next_population = []
            while len(next_population) < pop_size:
                current_front = [ind for ind in population if ind.rank == rank]
                if not current_front:
                    break
                if len(current_front) + len(next_population) > pop_size:
                    current_front = calc_crowding_distance(current_front)
                next_population.extend(
                    current_front[: pop_size - len(next_population)]
                )
                rank += 1

            population = next_population
            archive_f.extend([[ind.f1, ind.f2] for ind in population])

        # Nghiệm vượt max_radius mang giá trị infeasible_f1/f2, không ghi ra file
        feasible = [ind for ind in population if ind.f1 != infeasible_f1]
        print(f"-{algorithm_name} run", run, "feasible", len(feasible), "/", len(population))

        with open(output_paths[0], "w") as file:
            for individual in feasible:
                radii, _ = weak_radius_decoder(individual.gene)
                file.write(f"{radii}\n")

        with open(output_paths[1], "w") as file:
            file.write(
                f"{max(pair[0] for pair in archive_f)} "
                f"{max(pair[1] for pair in archive_f)}\n"
            )
            for f1, f2 in archive_f:
                file.write(f"{f1} {f2}\n")

        with open(output_paths[2], "w") as file:
            for individual in feasible:
                file.write(f"{individual.f1}, {individual.f2}\n")

        with open(f"{result_root}/{algorithm_name}_time.csv", "a") as file:
            file.write(
                f"{pop_size}, {max_gen}, {dataset}, {run}, "
                f"{time.time() - time_start}\n"
            )


if __name__ == "__main__":
    main()
