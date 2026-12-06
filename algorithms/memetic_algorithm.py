import random
import time

from core.board import copy_board
from core.validation import is_board_valid
from algorithms.fitness import calculate_fitness
from algorithms.genetic_algorithm import (
    DEFAULT_SETTINGS as GA_DEFAULT_SETTINGS,
    get_fixed_cells,
    create_population,
    select_parent,
    crossover,
    mutation,
    make_result,
)
from algorithms.local_search import hill_climbing


# Memetic Algorithm = Genetic Algorithm + Local Search (Hill Climbing) on every child
DEFAULT_SETTINGS = dict(GA_DEFAULT_SETTINGS)
DEFAULT_SETTINGS.update({
    "population_size": 100,   # smaller than the GA: local search already does a lot of work
    "max_generations": 1000,
    "mutation_rate": 0.2,
    "elite_count": 2,
    "restart_after": 100,
    "ls_attempts": 30,        # max swaps tried by hill climbing per individual (0 = no local search)
    "ls_rate": 1.0,           # chance to apply local search to a child
    "ls_initial": True,       # also improve the first random population
})


def new_stats():
    return {"ls_calls": 0, "ls_evaluations": 0, "ls_improvements": 0, "ls_total_gain": 0,
            "ga_evaluations": 0}


def improve(individual, fitness, fixed, settings, stats, deadline):
    """Apply local search to one individual and record the fitness before/after."""
    if settings["ls_attempts"] <= 0:
        return fitness
    _, new_fitness, evals, improvements = hill_climbing(
        individual, fixed, settings["ls_attempts"], fitness, deadline)
    stats["ls_calls"] += 1
    stats["ls_evaluations"] += evals
    stats["ls_improvements"] += improvements
    stats["ls_total_gain"] += fitness - new_fitness
    return new_fitness


def build_population(board, fixed, settings, stats, deadline):
    population = create_population(board, fixed, settings["population_size"])
    fitness_list = [calculate_fitness(ind) for ind in population]
    stats["ga_evaluations"] += len(population)
    if settings["ls_initial"]:
        for i in range(len(population)):
            fitness_list[i] = improve(population[i], fitness_list[i], fixed, settings, stats, deadline)
    return population, fitness_list


def memetic_algorithm(board, settings=None, record_steps=False, time_limit=None, seed=None):
    """Solve the puzzle with a memetic algorithm. The input board is not changed.
    Same arguments and same result format as genetic_algorithm()."""
    start_time = time.perf_counter()

    s = dict(DEFAULT_SETTINGS)
    if settings:
        s.update(settings)

    if seed is not None:
        random.seed(seed)

    deadline = start_time + time_limit if time_limit is not None else None
    stats = new_stats()
    board = copy_board(board)

    def finish(solved, status, solution, steps, generation, history, gen_log, error=None):
        evaluations = stats["ga_evaluations"] + stats["ls_evaluations"]
        result = make_result(solved, status, solution, steps, start_time,
                             generation, evaluations, history, s)
        calls = stats["ls_calls"]
        result["metrics"]["local_search"] = {
            "calls": calls,
            "evaluations": stats["ls_evaluations"],
            "improvements": stats["ls_improvements"],
            "total_fitness_gain": stats["ls_total_gain"],
            "avg_gain_per_call": stats["ls_total_gain"] / calls if calls else 0,
            "avg_fitness_before_history": [b for b, a in gen_log],  # children, per generation
            "avg_fitness_after_history": [a for b, a in gen_log],
        }
        if error:
            result["error"] = error
        return result

    if not is_board_valid(copy_board(board)):
        return finish(False, "invalid_puzzle", None, [], 0, [], [],
                      "Invalid puzzle: unsupported size, bad numbers, or conflicting clues")

    fixed = get_fixed_cells(board)
    population, fitness_list = build_population(board, fixed, s, stats, deadline)

    history, steps, gen_log = [], [], []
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
            steps.append({"generation": generation, "fitness": current_best,
                          "board": copy_board(population[best_index])})

        # stop conditions
        if current_best == 0:
            return finish(True, "solved", copy_board(population[best_index]), steps,
                          generation, history, gen_log)
        if generation >= s["max_generations"]:
            return finish(False, "max_generations", best_board, steps, generation, history, gen_log)
        if deadline is not None and time.perf_counter() > deadline:
            return finish(False, "timeout", best_board, steps, generation, history, gen_log)

        # stuck: new random population
        if s["restart_after"] and no_improvement >= s["restart_after"]:
            population, fitness_list = build_population(board, fixed, s, stats, deadline)
            run_best_fitness = min(fitness_list)
            no_improvement = 0
            generation += 1
            continue

        # next generation
        order = sorted(range(len(population)), key=lambda i: fitness_list[i])
        new_population, new_fitness = [], []

        for i in order[:s["elite_count"]]:  # elitism
            new_population.append(copy_board(population[i]))
            new_fitness.append(fitness_list[i])

        before_sum = after_sum = children = 0
        while len(new_population) < s["population_size"]:
            p1 = select_parent(population, fitness_list, s["tournament_size"])
            p2 = select_parent(population, fitness_list, s["tournament_size"])

            if random.random() < s["crossover_rate"]:
                child = crossover(p1, p2)
            else:
                child = copy_board(p1)
            mutation(child, fixed, s["mutation_rate"])

            fit = calculate_fitness(child)
            stats["ga_evaluations"] += 1
            before_sum += fit

            if random.random() < s["ls_rate"]:
                fit = improve(child, fit, fixed, s, stats, deadline)  # the local search step

            after_sum += fit
            children += 1
            new_population.append(child)
            new_fitness.append(fit)

        gen_log.append((before_sum / children, after_sum / children) if children else (0, 0))
        population, fitness_list = new_population, new_fitness
        generation += 1
