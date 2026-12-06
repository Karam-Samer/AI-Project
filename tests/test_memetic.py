import random
import unittest

from core.validation import is_board_valid
from algorithms.fitness import calculate_fitness
from algorithms.genetic_algorithm import genetic_algorithm, get_fixed_cells, create_individual
from algorithms.local_search import hill_climbing
from algorithms.memetic_algorithm import memetic_algorithm

PUZZLE_4 = [
    [1, 0, 0, 0],
    [0, 0, 3, 0],
    [0, 4, 0, 0],
    [0, 0, 0, 2],
]

PUZZLE_6 = [
    [1, 0, 0, 0, 5, 0],
    [0, 5, 0, 1, 0, 3],
    [2, 0, 1, 0, 0, 4],
    [0, 6, 0, 2, 3, 0],
    [3, 0, 2, 0, 4, 0],
    [0, 4, 0, 3, 0, 2],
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


def keeps_givens(puzzle, solution):
    return all(puzzle[r][c] == 0 or puzzle[r][c] == solution[r][c]
               for r in range(len(puzzle)) for c in range(len(puzzle)))


class TestLocalSearch(unittest.TestCase):
    def test_never_worse_and_givens_fixed(self):
        random.seed(1)
        fixed = get_fixed_cells(PUZZLE_9)
        for _ in range(20):
            ind = create_individual(PUZZLE_9, fixed)
            before = calculate_fitness(ind)
            ind, after, evals, improvements = hill_climbing(ind, fixed, 50, before)
            self.assertLessEqual(after, before)
            self.assertEqual(after, calculate_fitness(ind))
            self.assertTrue(keeps_givens(PUZZLE_9, ind))
            for row in ind:  # rows still contain each number once
                self.assertEqual(sorted(row), list(range(1, 10)))


class TestMemetic(unittest.TestCase):
    def test_solves_4x4(self):
        res = memetic_algorithm(PUZZLE_4, seed=1)
        self.assertTrue(res["solved"])
        self.assertTrue(is_board_valid(res["solution"]))
        self.assertTrue(keeps_givens(PUZZLE_4, res["solution"]))

    def test_solves_6x6(self):
        res = memetic_algorithm(PUZZLE_6, seed=1, time_limit=30)
        self.assertTrue(res["solved"])
        self.assertTrue(keeps_givens(PUZZLE_6, res["solution"]))

    def test_9x9_runs_and_keeps_givens(self):
        res = memetic_algorithm(PUZZLE_9, seed=1, time_limit=10)
        self.assertIn(res["status"], ("solved", "timeout", "max_generations"))
        self.assertTrue(keeps_givens(PUZZLE_9, res["solution"]))
        self.assertIn("local_search", res["metrics"])

    def test_input_not_changed(self):
        copy = [row[:] for row in PUZZLE_4]
        memetic_algorithm(PUZZLE_4, seed=1)
        self.assertEqual(copy, PUZZLE_4)

    def test_invalid_puzzle(self):
        bad = [[1, 1, 0, 0], [0] * 4, [0] * 4, [0] * 4]
        res = memetic_algorithm(bad)
        self.assertEqual(res["status"], "invalid_puzzle")

    def test_same_seed_same_result(self):
        a = memetic_algorithm(PUZZLE_6, seed=5)
        b = memetic_algorithm(PUZZLE_6, seed=5)
        self.assertEqual(a["solution"], b["solution"])
        self.assertEqual(a["iterations"], b["iterations"])


def compare(puzzle, name, runs=5, time_limit=20):
    """GA vs MA on the same puzzle, same seeds."""
    print(f"\n=== {name} ===")
    print(f"{'algo':<6}{'solved':<8}{'generations':<13}{'evaluations':<13}{'time(s)':<9}{'best fitness'}")
    for label, fn in (("GA", genetic_algorithm), ("MA", memetic_algorithm)):
        for seed in range(runs):
            res = fn(puzzle, seed=seed, time_limit=time_limit)
            m = res["metrics"]
            print(f"{label:<6}{str(res['solved']):<8}{res['iterations']:<13}"
                  f"{m['fitness_evaluations']:<13}{res['execution_time']:<9.2f}{m['best_fitness']}")
    ma = memetic_algorithm(puzzle, seed=0, time_limit=time_limit)
    ls = ma["metrics"]["local_search"]
    print(f"MA local search: {ls['calls']} calls, {ls['improvements']} improving swaps, "
          f"avg gain per call {ls['avg_gain_per_call']:.2f}")


if __name__ == "__main__":
    import sys
    if "compare" in sys.argv:
        compare(PUZZLE_4, "4x4")
        compare(PUZZLE_6, "6x6")
        compare(PUZZLE_9, "9x9")
    else:
        unittest.main()
