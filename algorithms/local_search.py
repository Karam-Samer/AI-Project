import random
import time

from algorithms.fitness import calculate_fitness


def hill_climbing(individual, fixed, max_attempts=30, fitness=None, deadline=None):
    size = len(individual)
    if fitness is None:
        fitness = calculate_fitness(individual)
    evaluations = 0
    improvements = 0

    for _ in range(max_attempts):
        if fitness == 0 or (deadline is not None and time.perf_counter() > deadline):
            break
        best_fitness, best_move = fitness, None
        for r in range(size):
            row = individual[r]
            free = [c for c in range(size) if not fixed[r][c]]
            for i, a in enumerate(free):
                for b in free[i + 1:]:
                    row[a], row[b] = row[b], row[a]
                    child_fitness = calculate_fitness(individual)
                    evaluations += 1
                    row[a], row[b] = row[b], row[a]
                    if child_fitness < best_fitness:
                        best_fitness, best_move = child_fitness, (r, a, b)
        if best_move is None:
            break
        r, a, b = best_move
        individual[r][a], individual[r][b] = individual[r][b], individual[r][a]
        fitness = best_fitness
        improvements += 1

    return individual, fitness, evaluations, improvements
