import csv
import os
import random
import sys
from main import ALGORITHMS, solve
from evaluation.metrics import summarize, format_table, format_failures

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE_PATHS = {
    4: os.path.join(ROOT_DIR, "data", "sudoku_4x4.csv"),
    6: os.path.join(ROOT_DIR, "data", "sudoku_6x6.csv"),
    9: os.path.join(ROOT_DIR, "data", "sudoku_sample.csv"),
}


def parse_board(text, size=9):
    return [[int(text[r * size + c]) for c in range(size)] for r in range(size)]


def load_puzzles(n=20, size=9, shuffle=False):
    with open(SAMPLE_PATHS[size], "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if shuffle:
        random.seed(0)
        rows = random.sample(rows, min(n, len(rows)))
    else:
        rows = rows[:n]
    return [(parse_board(row["puzzle"], size), parse_board(row["solution"], size)) for row in rows]


def run_benchmark(names, n=10, time_limit=10, size=9):
    puzzles = load_puzzles(n, size=size, shuffle=True)
    summaries = {}
    for name in names:
        results = []
        unavailable = False
        for puzzle, solution in puzzles:
            result = solve(name, puzzle, record_steps=False, time_limit=time_limit)
            if result.get("status") == "not_available":
                unavailable = True
                break
            if result["solved"]:
                result["matches_solution"] = (result["solution"] == solution)
            results.append(result)
        summaries[name] = {"status": "not_available"} if unavailable else summarize(results)
    return summaries


def main():
    configs = [(4, 10, 5.0), (6, 10, 10.0), (9, 5, 10.0)]
    if __name__ == "__main__":
        if len(sys.argv) == 7:
            configs = [
                (4, int(sys.argv[1]), float(sys.argv[2])),
                (6, int(sys.argv[3]), float(sys.argv[4])),
                (9, int(sys.argv[5]), float(sys.argv[6])),
            ]
        elif len(sys.argv) in (2, 3):
            n = int(sys.argv[1])
            t = float(sys.argv[2]) if len(sys.argv) == 3 else 10.0
            configs = [(4, n, t), (6, n, t), (9, n, t)]
    for size, n, time_limit in configs:
        print(f"\n=== {size}x{size} (runs={n}, time_limit={time_limit}s) ===")
        summaries = run_benchmark(list(ALGORITHMS.keys()), n=n, time_limit=time_limit, size=size)
        print(format_table(summaries))
        failures = format_failures(summaries)
        if failures:
            print(failures)


if __name__ == "__main__":
    main()
