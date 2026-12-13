import random
import time

from core.board import copy_board, SUBGRID_SIZES
from core.validation import is_board_valid
from algorithms.fitness import calculate_fitness


DEFAULT_SETTINGS = {
    "population_size": 300,
    "max_generations": 3000,
    "crossover_rate": 0.9,
    "mutation_rate": 0.3,
    "selection": "tournament",
    "tournament_size": 5,
    "elite_count": 4,
    "restart_after": 250,
}


def get_fixed_cells(board):
    fixed = []
    for row in board:
        fixed.append([cell != 0 for cell in row])
    return fixed


def create_individual(board, fixed):
    size = len(board)
    individual = []
    for r in range(size):
        row = list(board[r])
        missing = [n for n in range(1, size + 1) if n not in row]
        random.shuffle(missing)
        index = 0
        for c in range(size):
            if not fixed[r][c]:
                row[c] = missing[index]
                index += 1
        individual.append(row)
    return individual


def create_population(board, fixed, population_size):
    population = []
    for _ in range(population_size):
        population.append(create_individual(board, fixed))
    return population


_rank_cache = [None, None]


def select_parent(population, fitness_list, tournament_size, method="tournament"):
    n = len(population)
    if method == "roulette":
        weights = [1 / (1 + f) for f in fitness_list]
        return random.choices(population, weights=weights)[0]
    if method == "rank":
        if _rank_cache[0] is not fitness_list:
            _rank_cache[0] = fitness_list
            _rank_cache[1] = sorted(range(n), key=lambda i: fitness_list[i])
        return population[random.choices(_rank_cache[1], weights=[1 / k for k in range(1, n + 1)])[0]]
    if method != "tournament":
        raise ValueError("selection must be tournament, roulette or rank")
    candidates = random.sample(range(n), min(tournament_size, n))
    return population[min(candidates, key=lambda i: fitness_list[i])]


def crossover(parent1, parent2):
    child = []
    for r in range(len(parent1)):
        if random.random() < 0.5:
            child.append(list(parent1[r]))
        else:
            child.append(list(parent2[r]))
    return child


def mutation(individual, fixed, mutation_rate):
    size = len(individual)
    for r in range(size):
        if random.random() >= mutation_rate:
            continue

        free_cells = [c for c in range(size) if not fixed[r][c]]
        if len(free_cells) < 2:
            continue

        first, second = random.sample(free_cells, 2)
        individual[r][first], individual[r][second] = individual[r][second], individual[r][first]
    return individual


def make_result(solved, status, solution, steps, start_time, generations, evaluations, history, settings):
    return {
        "solved": solved,
        "status": status,
        "solution": solution,
        "steps": steps,
        "execution_time": time.perf_counter() - start_time,
        "iterations": generations,
        "metrics": {
            "backtracks": None,
            "generations": generations,
            "fitness_evaluations": evaluations,
            "best_fitness": history[-1] if history else None,
            "best_fitness_history": history,
            "settings": dict(settings),
        },
    }


def genetic_algorithm(board, settings=None, record_steps=False, time_limit=None, seed=None, cancel_event=None):
    start_time = time.perf_counter()

    all_settings = dict(DEFAULT_SETTINGS)
    if settings:
        all_settings.update(settings)

    if seed is not None:
        random.seed(seed)

    board = copy_board(board)

    if not is_board_valid(copy_board(board)):
        result = make_result(False, "invalid_puzzle", None, [], start_time, 0, 0, [], all_settings)
        result["error"] = "Invalid puzzle: unsupported size, bad numbers, or conflicting clues"
        return result

    fixed = get_fixed_cells(board)
    population_size = all_settings["population_size"]

    population = create_population(board, fixed, population_size)
    fitness_list = [calculate_fitness(ind) for ind in population]
    evaluations = len(population)

    history = []
    steps = []
    generation = 0

    best_fitness = min(fitness_list)
    best_board = copy_board(population[fitness_list.index(best_fitness)])
    run_best_fitness = best_fitness
    no_improvement = 0

    while True:
        current_best = min(fitness_list)
        best_index = fitness_list.index(current_best)
        history.append(current_best)

        if current_best < best_fitness:
            best_fitness = current_best
            best_board = copy_board(population[best_index])

        if current_best < run_best_fitness:
            run_best_fitness = current_best
            no_improvement = 0
        else:
            no_improvement += 1

        if record_steps:
            steps.append({
                "generation": generation,
                "fitness": current_best,
                "board": copy_board(population[best_index]),
            })

        if current_best == 0:
            return make_result(True, "solved", copy_board(population[best_index]), steps,
                               start_time, generation, evaluations, history, all_settings)

        if generation >= all_settings["max_generations"]:
            return make_result(False, "max_generations", best_board, steps,
                               start_time, generation, evaluations, history, all_settings)

        if time_limit is not None and time.perf_counter() - start_time > time_limit:
            return make_result(False, "timeout", best_board, steps,
                               start_time, generation, evaluations, history, all_settings)

        if cancel_event is not None and cancel_event.is_set():
            return make_result(False, "cancelled", best_board, steps,
                               start_time, generation, evaluations, history, all_settings)

        restart_after = all_settings["restart_after"]
        if restart_after and no_improvement >= restart_after:
            population = create_population(board, fixed, population_size)
            fitness_list = [calculate_fitness(ind) for ind in population]
            evaluations += len(population)
            run_best_fitness = min(fitness_list)
            no_improvement = 0
            generation += 1
            continue

        sorted_indexes = sorted(range(len(population)), key=lambda i: fitness_list[i])

        new_population = []
        new_fitness_list = []

        for i in sorted_indexes[:all_settings["elite_count"]]:
            new_population.append(copy_board(population[i]))
            new_fitness_list.append(fitness_list[i])

        while len(new_population) < population_size:
            parent1 = select_parent(population, fitness_list, all_settings["tournament_size"], all_settings["selection"])
            parent2 = select_parent(population, fitness_list, all_settings["tournament_size"], all_settings["selection"])

            if random.random() < all_settings["crossover_rate"]:
                child = crossover(parent1, parent2)
            else:
                child = copy_board(parent1)

            mutation(child, fixed, all_settings["mutation_rate"])

            new_population.append(child)
            new_fitness_list.append(calculate_fitness(child))
            evaluations += 1

        population = new_population
        fitness_list = new_fitness_list
        generation += 1
