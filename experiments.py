import statistics
import sys

import matplotlib.pyplot as plt

from algorithms.genetic_algorithm import genetic_algorithm
from algorithms.memetic_algorithm import memetic_algorithm
from data.sample_puzzles import SAMPLE_PUZZLES

EXPERIMENTS = [
    ("selection", "GA", [("tournament", {"selection": "tournament"}), ("roulette", {"selection": "roulette"}),
                         ("rank", {"selection": "rank"})]),
    ("population", "GA", [(str(n), {"population_size": n}) for n in (100, 300, 600)]),
    ("mutation", "GA", [(str(m), {"mutation_rate": m}) for m in (0.1, 0.3, 0.6)]),
    ("algorithm", "both", [("GA", {}), ("MA", {})]),
]


def main():
    runs = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    limit = float(sys.argv[2]) if len(sys.argv) > 2 else 15
    puzzle = SAMPLE_PUZZLES[9][0]["board"]
    rows = []
    for name, algorithm, cases in EXPERIMENTS:
        for label, settings in cases:
            solver = memetic_algorithm if label == "MA" else genetic_algorithm
            results = [solver(puzzle, settings=settings, time_limit=limit, seed=seed) for seed in range(runs)]
            times = [r["execution_time"] for r in results]
            fitness = [r["metrics"]["best_fitness"] for r in results]
            rows.append({"experiment": name, "case": label, "runs": runs,
                         "success_percent": round(100 * sum(r["solved"] for r in results) / runs),
                         "mean_time": round(statistics.mean(times), 2), "best_time": round(min(times), 2),
                         "worst_time": round(max(times), 2), "time_variance": round(statistics.pvariance(times), 2),
                         "mean_best_fitness": round(statistics.mean(fitness), 2)})
            print(rows[-1], flush=True)

    for name, _, _ in EXPERIMENTS:
        part = [r for r in rows if r["experiment"] == name]
        figure, axes = plt.subplots(1, 2, figsize=(9, 3.5))
        figure.canvas.manager.set_window_title(name)
        for axis, key in zip(axes, ("success_percent", "mean_time")):
            axis.bar([r["case"] for r in part], [r[key] for r in part])
            axis.set_title(name + ": " + key.replace("_", " "))
        figure.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
