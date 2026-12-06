"""Tests for the Genetic Algorithm.
Run from the project root:  python -m pytest tests/test_genetic.py -v
"""

import random

from algorithms.fitness import (
    calculate_fitness, row_conflicts, column_conflicts, box_conflicts,
)
from algorithms.genetic_algorithm import (
    DEFAULT_SETTINGS, genetic_algorithm, get_fixed_cells, create_individual,
    create_population, select_parent, crossover, mutation,
)

PUZZLE_4 = [
    [1, 0, 0, 0],
    [0, 0, 3, 0],
    [0, 4, 0, 0],
    [0, 0, 0, 2],
]

PUZZLE_6 = [
    [1, 0, 0, 0, 0, 0],
    [0, 0, 3, 0, 0, 0],
    [0, 0, 0, 4, 0, 0],
    [0, 0, 0, 0, 5, 0],
    [0, 0, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0],
]

PUZZLE_9 = [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9],
]

SOLVED_4 = [
    [1, 2, 3, 4],
    [3, 4, 1, 2],
    [2, 1, 4, 3],
    [4, 3, 2, 1],
]


def check_solution(puzzle, solution):
    """The solution must have fitness 0 and keep every given number."""
    assert calculate_fitness(solution) == 0
    for r in range(len(puzzle)):
        for c in range(len(puzzle)):
            if puzzle[r][c] != 0:
                assert solution[r][c] == puzzle[r][c]


# ---------------- fitness tests ----------------

def test_fitness_of_solved_board_is_zero():
    assert calculate_fitness(SOLVED_4) == 0


def test_fitness_counts_column_conflicts():
    board = [row[:] for row in SOLVED_4]
    board[0][0], board[0][1] = board[0][1], board[0][0]
    assert column_conflicts(board) > 0
    assert calculate_fitness(board) > 0


def test_fitness_counts_box_conflicts():
    board = [
        [1, 1, 3, 4],
        [3, 4, 1, 2],
        [2, 3, 4, 1],
        [4, 2, 2, 3],
    ]
    assert box_conflicts(board) > 0


def test_fitness_counts_row_conflicts():
    board = [row[:] for row in SOLVED_4]
    board[0][0] = 2
    assert row_conflicts(board) > 0


# ---------------- operator tests ----------------

def check_rows_and_fixed(individual, puzzle, fixed):
    size = len(puzzle)
    for r in range(size):
        assert sorted(individual[r]) == list(range(1, size + 1))
        for c in range(size):
            if fixed[r][c]:
                assert individual[r][c] == puzzle[r][c]


def test_individuals_are_valid_for_all_sizes():
    for puzzle in (PUZZLE_4, PUZZLE_6, PUZZLE_9):
        fixed = get_fixed_cells(puzzle)
        for individual in create_population(puzzle, fixed, 20):
            check_rows_and_fixed(individual, puzzle, fixed)


def test_crossover_and_mutation_keep_individual_valid():
    for puzzle in (PUZZLE_4, PUZZLE_6, PUZZLE_9):
        fixed = get_fixed_cells(puzzle)
        parent1 = create_individual(puzzle, fixed)
        parent2 = create_individual(puzzle, fixed)
        for _ in range(100):
            child = crossover(parent1, parent2)
            mutation(child, fixed, 1.0)
            check_rows_and_fixed(child, puzzle, fixed)
            parent1 = child


def test_select_parent_prefers_better_individual():
    population = ["bad", "good"]
    fitness_list = [10, 0]
    for _ in range(20):
        assert select_parent(population, fitness_list, 2) == "good"


# ---------------- algorithm tests ----------------

def test_solve_4x4():
    result = genetic_algorithm(PUZZLE_4, seed=0)
    assert result["solved"] is True
    assert result["status"] == "solved"
    check_solution(PUZZLE_4, result["solution"])


def test_solve_6x6():
    result = genetic_algorithm(PUZZLE_6, seed=0)
    assert result["solved"] is True
    check_solution(PUZZLE_6, result["solution"])


def test_solve_9x9_easy():
    # The GA is random, so we try a few seeds and need at least one success.
    solved_results = []
    for seed in range(3):
        result = genetic_algorithm(PUZZLE_9, seed=seed, time_limit=20)
        if result["solved"]:
            solved_results.append(result)
    assert len(solved_results) >= 1
    check_solution(PUZZLE_9, solved_results[0]["solution"])


def test_input_board_is_not_changed():
    original = [row[:] for row in PUZZLE_6]
    genetic_algorithm(PUZZLE_6, seed=0)
    assert PUZZLE_6 == original


def test_result_format():
    result = genetic_algorithm(PUZZLE_4, seed=0)
    for key in ("solved", "solution", "steps", "execution_time", "iterations", "metrics"):
        assert key in result

    metrics = result["metrics"]
    assert metrics["generations"] == result["iterations"]
    assert metrics["fitness_evaluations"] >= DEFAULT_SETTINGS["population_size"]
    assert len(metrics["best_fitness_history"]) == result["iterations"] + 1
    assert metrics["best_fitness_history"][-1] == 0
    assert result["execution_time"] >= 0


def test_best_fitness_does_not_get_worse():
    # without restart, the best fitness can only go down or stay the same (elitism)
    result = genetic_algorithm(PUZZLE_6, settings={"restart_after": 0}, seed=5)
    history = result["metrics"]["best_fitness_history"]
    for i in range(len(history) - 1):
        assert history[i + 1] <= history[i]


def test_record_steps():
    fast = genetic_algorithm(PUZZLE_4, seed=0, record_steps=False)
    slow = genetic_algorithm(PUZZLE_4, seed=0, record_steps=True)
    assert fast["steps"] == []
    assert len(slow["steps"]) == slow["iterations"] + 1
    assert "generation" in slow["steps"][0]
    assert "fitness" in slow["steps"][0]
    assert "board" in slow["steps"][0]


def test_stops_at_max_generations():
    settings = {"population_size": 10, "max_generations": 2, "restart_after": 0}
    result = genetic_algorithm(PUZZLE_9, settings=settings, seed=0)
    assert result["solved"] is False
    assert result["status"] == "max_generations"
    assert result["iterations"] == 2
    assert result["solution"] is not None  # best board found so far


def test_stops_at_time_limit():
    result = genetic_algorithm(PUZZLE_9, settings={"max_generations": 10 ** 9}, seed=0, time_limit=0.2)
    if not result["solved"]:
        assert result["status"] == "timeout"


def test_already_solved_board():
    result = genetic_algorithm(SOLVED_4, seed=0)
    assert result["solved"] is True
    assert result["iterations"] == 0
    assert result["solution"] == SOLVED_4


def test_conflicting_puzzle_is_rejected():
    bad_puzzle = [
        [1, 1, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ]
    result = genetic_algorithm(bad_puzzle, seed=0)
    assert result["solved"] is False
    assert result["status"] == "invalid_puzzle"


def test_wrong_number_range_is_rejected():
    bad_puzzle = [[5, 0, 0, 0]] + [[0, 0, 0, 0] for _ in range(3)]
    result = genetic_algorithm(bad_puzzle, seed=0)
    assert result["status"] == "invalid_puzzle"


def test_same_seed_gives_same_result():
    first = genetic_algorithm(PUZZLE_6, seed=42)
    second = genetic_algorithm(PUZZLE_6, seed=42)
    assert first["solution"] == second["solution"]
    assert first["metrics"]["fitness_evaluations"] == second["metrics"]["fitness_evaluations"]
