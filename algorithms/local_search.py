import random
import time

from algorithms.fitness import calculate_fitness
from algorithms.genetic_algorithm import find_conflict_cells


def hill_climbing(individual, fixed, max_attempts=30, fitness=None, deadline=None):
    """Hill Climbing on one individual (changed in place).

    One step = swap two free cells in one row. Rows stay valid permutations and
    the given numbers never move. The swap is kept only if the fitness gets
    better, otherwise it is undone.

    max_attempts : maximum number of swaps to try
    fitness      : current fitness of the individual (calculated if None)
    deadline     : time.perf_counter() value after which we stop (None = no limit)

    Returns (individual, new_fitness, evaluations_used, improvements)
    """
    size = len(individual)
    if fitness is None:
        fitness = calculate_fitness(individual)

    free_by_row = {}
    for r in range(size):
        free = [c for c in range(size) if not fixed[r][c]]
        if len(free) >= 2:
            free_by_row[r] = free
    rows = list(free_by_row)

    evaluations = 0
    improvements = 0

    for _ in range(max_attempts):
        if fitness == 0 or not rows:
            break
        if deadline is not None and time.perf_counter() > deadline:
            break

        r = random.choice(rows)
        free = free_by_row[r]

        # most of the time start from a cell that has a conflict
        first = None
        if random.random() < 0.7:
            conflict_cells = find_conflict_cells(individual, fixed, r)
            if conflict_cells:
                first = random.choice(conflict_cells)
        if first is None:
            first = random.choice(free)
        second = random.choice([c for c in free if c != first])

        individual[r][first], individual[r][second] = individual[r][second], individual[r][first]
        new_fitness = calculate_fitness(individual)
        evaluations += 1

        if new_fitness < fitness:
            fitness = new_fitness
            improvements += 1
        else:  # not better: undo the swap
            individual[r][first], individual[r][second] = individual[r][second], individual[r][first]

    return individual, fitness, evaluations, improvements
