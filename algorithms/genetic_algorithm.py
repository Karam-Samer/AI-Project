import random
import time

from core.board import copy_board, SUBGRID_SIZES
from core.validation import is_board_valid
from algorithms.fitness import calculate_fitness


# Default settings (you can change any of them by passing your own dictionary)
DEFAULT_SETTINGS = {
    "population_size": 300,   # number of individuals in each generation
    "max_generations": 3000,  # stop after this many generations
    "crossover_rate": 0.9,    # chance to do crossover (otherwise copy parent 1)
    "mutation_rate": 0.3,     # chance to mutate each row of the child
    "tournament_size": 5,     # how many individuals compete in selection
    "elite_count": 4,         # best individuals copied to the next generation
    "restart_after": 250,     # restart the population if no improvement for this many generations (0 = never)
}


def get_fixed_cells(board):
    """True for the given numbers (cells that must not change)."""
    fixed = []
    for row in board:
        fixed.append([cell != 0 for cell in row])
    return fixed


def create_individual(board, fixed):
    """Fill the empty cells of each row with the missing numbers in random order."""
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


def select_parent(population, fitness_list, tournament_size):
    """Tournament selection: pick some random individuals and return the best one."""
    candidates = random.sample(range(len(population)), min(tournament_size, len(population)))
    best = candidates[0]
    for i in candidates:
        if fitness_list[i] < fitness_list[best]:
            best = i
    return population[best]


def crossover(parent1, parent2):
    """For each row, take it from parent 1 or parent 2 (50% each).
    Rows stay valid and the given numbers stay in place."""
    child = []
    for r in range(len(parent1)):
        if random.random() < 0.5:
            child.append(list(parent1[r]))
        else:
            child.append(list(parent2[r]))
    return child


def find_conflict_cells(individual, fixed, r):
    """Free cells in row r whose number also appears in the same column or box."""
    size = len(individual)
    box_rows, box_cols = SUBGRID_SIZES[size]
    start_row = (r // box_rows) * box_rows
    conflict_cells = []

    for c in range(size):
        if fixed[r][c]:
            continue
        number = individual[r][c]
        has_conflict = False

        # same column
        for other_row in range(size):
            if other_row != r and individual[other_row][c] == number:
                has_conflict = True

        # same box
        start_col = (c // box_cols) * box_cols
        for i in range(start_row, start_row + box_rows):
            for j in range(start_col, start_col + box_cols):
                if (i, j) != (r, c) and individual[i][j] == number:
                    has_conflict = True

        if has_conflict:
            conflict_cells.append(c)
    return conflict_cells


def mutation(individual, fixed, mutation_rate):
    """With some chance, swap two free cells in a row (changes the child in place).
    Most of the time the first cell is a cell that has a conflict, so the search is faster."""
    size = len(individual)
    for r in range(size):
        if random.random() >= mutation_rate:
            continue

        free_cells = [c for c in range(size) if not fixed[r][c]]
        if len(free_cells) < 2:
            continue

        first = None
        if random.random() < 0.7:
            conflict_cells = find_conflict_cells(individual, fixed, r)
            if conflict_cells:
                first = random.choice(conflict_cells)
        if first is None:
            first = random.choice(free_cells)

        others = [c for c in free_cells if c != first]
        second = random.choice(others)

        individual[r][first], individual[r][second] = individual[r][second], individual[r][first]
    return individual


def make_result(solved, status, solution, steps, start_time, generations, evaluations, history, settings):
    """Build the result in the shared team format."""
    return {
        "solved": solved,
        "status": status,  # "solved", "max_generations", "timeout" or "invalid_puzzle"
        "solution": solution,
        "steps": steps,
        "execution_time": time.perf_counter() - start_time,
        "iterations": generations,
        "metrics": {
            "backtracks": None,
            "generations": generations,
            "fitness_evaluations": evaluations,
            "best_fitness": history[-1] if history else None,
            "best_fitness_history": history,  # best fitness of each generation
            "settings": dict(settings),
        },
    }


def genetic_algorithm(board, settings=None, record_steps=False, time_limit=None, seed=None):
    """Solve the puzzle with a genetic algorithm. The input board is not changed.

    settings     : dictionary, any missing key uses DEFAULT_SETTINGS
    record_steps : True = save the best board of every generation (for the GUI)
    time_limit   : maximum seconds (None = no limit)
    seed         : give a number to get the same result every run
    """
    start_time = time.perf_counter()

    all_settings = dict(DEFAULT_SETTINGS)
    if settings:
        all_settings.update(settings)

    if seed is not None:
        random.seed(seed)

    board = copy_board(board)

    # check the puzzle first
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

    best_fitness = min(fitness_list)          # best fitness ever seen
    best_board = copy_board(population[fitness_list.index(best_fitness)])
    run_best_fitness = best_fitness           # best fitness since the last restart
    no_improvement = 0

    while True:
        # best individual of this generation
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

        # stop conditions
        if current_best == 0:
            return make_result(True, "solved", copy_board(population[best_index]), steps,
                               start_time, generation, evaluations, history, all_settings)

        if generation >= all_settings["max_generations"]:
            return make_result(False, "max_generations", best_board, steps,
                               start_time, generation, evaluations, history, all_settings)

        if time_limit is not None and time.perf_counter() - start_time > time_limit:
            return make_result(False, "timeout", best_board, steps,
                               start_time, generation, evaluations, history, all_settings)

        # stuck for a long time: start again with a new random population
        restart_after = all_settings["restart_after"]
        if restart_after and no_improvement >= restart_after:
            population = create_population(board, fixed, population_size)
            fitness_list = [calculate_fitness(ind) for ind in population]
            evaluations += len(population)
            run_best_fitness = min(fitness_list)
            no_improvement = 0
            generation += 1
            continue

        # build the next generation
        sorted_indexes = sorted(range(len(population)), key=lambda i: fitness_list[i])

        new_population = []
        new_fitness_list = []

        # elitism: keep the best individuals as they are
        for i in sorted_indexes[:all_settings["elite_count"]]:
            new_population.append(copy_board(population[i]))
            new_fitness_list.append(fitness_list[i])

        while len(new_population) < population_size:
            parent1 = select_parent(population, fitness_list, all_settings["tournament_size"])
            parent2 = select_parent(population, fitness_list, all_settings["tournament_size"])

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
