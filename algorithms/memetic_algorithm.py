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


DEFAULT_SETTINGS = dict(GA_DEFAULT_SETTINGS)
DEFAULT_SETTINGS.update({
    "population_size": 100,
    "max_generations": 1000,
    "mutation_rate": 0.2,
    "elite_count": 2,
    "restart_after": 0,
    "ls_attempts": 30,
    "ls_rate": 1.0,
    "ls_initial": True,
})

stats = {}
deadline = None


def resetStats():
    global stats
    stats = {"ls_calls": 0, "ls_evaluations": 0, "ls_improvements": 0, "ls_total_gain": 0,
             "ga_evaluations": 0}


def localSearch(individual, fitness, fixed, settings):
    if settings["ls_attempts"] <= 0:
        return fitness
    _, new_fitness, evals, improvements = hill_climbing(
        individual, fixed, settings["ls_attempts"], fitness, deadline)
    stats["ls_calls"] += 1
    stats["ls_evaluations"] += evals
    stats["ls_improvements"] += improvements
    stats["ls_total_gain"] += fitness - new_fitness
    return new_fitness


def generateInitialPopulation(board, fixed, settings):
    population = create_population(board, fixed, settings["population_size"])
    fitness_list = [calculate_fitness(ind) for ind in population]
    stats["ga_evaluations"] += len(population)
    if settings["ls_initial"]:
        for i in range(len(population)):
            fitness_list[i] = localSearch(population[i], fitness_list[i], fixed, settings)
    return population, fitness_list


def selectElites(population, fitness_list, elite_count):
    order = sorted(range(len(population)), key=lambda i: fitness_list[i])
    elites = [copy_board(population[i]) for i in order[:elite_count]]
    elites_fitness = [fitness_list[i] for i in order[:elite_count]]
    return elites, elites_fitness


def createChild(population, fitness_list, fixed, settings):
    parent1 = select_parent(population, fitness_list, settings["tournament_size"], settings["selection"])
    parent2 = select_parent(population, fitness_list, settings["tournament_size"], settings["selection"])

    if random.random() < settings["crossover_rate"]:
        child = crossover(parent1, parent2)
    else:
        child = copy_board(parent1)
    mutation(child, fixed, settings["mutation_rate"])

    fit = calculate_fitness(child)
    stats["ga_evaluations"] += 1
    fit_before = fit

    if random.random() < settings["ls_rate"]:
        fit = localSearch(child, fit, fixed, settings)

    return child, fit, fit_before


def createNextGeneration(population, fitness_list, fixed, settings):
    new_population, new_fitness = selectElites(population, fitness_list, settings["elite_count"])

    before_sum = after_sum = children = 0
    while len(new_population) < settings["population_size"]:
        child, fit, fit_before = createChild(population, fitness_list, fixed, settings)
        before_sum += fit_before
        after_sum += fit
        children += 1
        new_population.append(child)
        new_fitness.append(fit)

    log = (before_sum / children, after_sum / children) if children else (0, 0)
    return new_population, new_fitness, log


def buildResult(solved, status, solution, steps, generation, history, gen_log, start_time, settings, error=None):
    evaluations = stats["ga_evaluations"] + stats["ls_evaluations"]
    result = make_result(solved, status, solution, steps, start_time,
                         generation, evaluations, history, settings)
    calls = stats["ls_calls"]
    result["metrics"]["local_search"] = {
        "calls": calls,
        "evaluations": stats["ls_evaluations"],
        "improvements": stats["ls_improvements"],
        "total_fitness_gain": stats["ls_total_gain"],
        "avg_gain_per_call": stats["ls_total_gain"] / calls if calls else 0,
        "avg_fitness_before_history": [b for b, a in gen_log],
        "avg_fitness_after_history": [a for b, a in gen_log],
    }
    if error:
        result["error"] = error
    return result


def memetic_algorithm(board, settings=None, record_steps=False, time_limit=None, seed=None, cancel_event=None):
    global deadline

    start_time = time.perf_counter()

    s = dict(DEFAULT_SETTINGS)
    if settings:
        s.update(settings)

    if seed is not None:
        random.seed(seed)

    deadline = start_time + time_limit if time_limit is not None else None
    resetStats()
    board = copy_board(board)

    if not is_board_valid(copy_board(board)):
        return buildResult(False, "invalid_puzzle", None, [], 0, [], [], start_time, s,
                           "Invalid puzzle: unsupported size, bad numbers, or conflicting clues")

    fixed = get_fixed_cells(board)
    population, fitness_list = generateInitialPopulation(board, fixed, s)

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

        if current_best == 0:
            return buildResult(True, "solved", copy_board(population[best_index]), steps,
                               generation, history, gen_log, start_time, s)
        if generation >= s["max_generations"]:
            return buildResult(False, "max_generations", best_board, steps, generation,
                               history, gen_log, start_time, s)
        if deadline is not None and time.perf_counter() > deadline:
            return buildResult(False, "timeout", best_board, steps, generation,
                               history, gen_log, start_time, s)
        if cancel_event is not None and cancel_event.is_set():
            return buildResult(False, "cancelled", best_board, steps, generation,
                               history, gen_log, start_time, s)

        if s["restart_after"] and no_improvement >= s["restart_after"]:
            population, fitness_list = generateInitialPopulation(board, fixed, s)
            run_best_fitness = min(fitness_list)
            no_improvement = 0
            generation += 1
            continue

        population, fitness_list, log = createNextGeneration(population, fitness_list, fixed, s)
        gen_log.append(log)
        generation += 1
