# Sudoku Solver: Backtracking, Genetic Algorithm and Memetic Algorithm

A Sudoku solver written in Python that solves 4x4, 6x6 and 9x9 puzzles with three different algorithms and compares them:

- **Backtracking**: a systematic search that places numbers and goes back when it reaches a dead end.
- **Genetic Algorithm (GA)**: an evolutionary search that improves a population of candidate boards.
- **Memetic Algorithm (MA)**: a GA that also improves every new board with a local search (hill climbing).

The project was made for the course **AI310 & CS361 Artificial Intelligence** (Fall 2026-2027), project 12.

## Features

- Three solvers behind one common interface and one common result format.
- Board sizes 4x4, 6x6 and 9x9 (sub-grids 2x2, 2x3 and 3x3).
- The given numbers of a puzzle are never changed by the GA or the MA.
- A solution is accepted only after every row, column and sub-grid is checked.
- A benchmark that runs all algorithms on the same puzzles and reports success rate, time and algorithm-specific numbers.
- A fast mode for benchmarks and a mode that records every step for the GUI.
- Pygame GUI: step playback (pause, speed, skip, stop), conflict highlighting, fitness graph and a Compare button.

## Project structure

```
.
├── main.py                  # common solve() entry point + program start
├── run_all.py               # runs the tests and then the benchmark
├── core/
│   ├── board.py             # board helpers, supported sizes, sub-grid sizes
│   └── validation.py        # is_valid(), is_board_valid()
├── algorithms/
│   ├── backtracking.py      # solve_backtracking()
│   ├── genetic_algorithm.py # genetic_algorithm() and the GA operators
│   ├── fitness.py           # calculate_fitness()
│   ├── memetic_algorithm.py # memetic_algorithm()
│   └── local_search.py      # hill_climbing()
├── gui/
│   └── gui.py               # Pygame interface
├── evaluation/
│   ├── benchmark.py         # benchmark runner and dataset loading
│   └── metrics.py           # summary table and failure report
└── tests/                   # pytest tests for each part
```

## Installation

Python 3.9 or newer is recommended.

```bash
git clone https://github.com/Karam-Samer/AI-Project.git
cd AI-Project
pip install -r requirements.txt
```

## Usage

### Start the program

```bash
python main.py
```

This starts the GUI. While the GUI is not finished, it runs the benchmark instead.

### Run the tests and the benchmark together

```bash
python run_all.py
```

It asks for the number of runs and the time limit for each board size (press Enter to use the default), runs `pytest`, and then the benchmark. You can also give all six values directly: `python run_all.py 20 5 20 10 10 10` (runs and time limit for 4x4, then 6x6, then 9x9).

### Run only the tests

```bash
python -m pytest tests -q
```

### Run only the benchmark

```bash
python -m evaluation.benchmark 20 10     # 20 puzzles per size, 10 seconds per puzzle
python -m evaluation.benchmark 5 10 10 10 20 20  # runs and time limit for 4x4, 6x6, 9x9
```

The benchmark prints one table per board size with: number of runs, success rate, average time, average iterations, backtracks, generations and fitness evaluations. A list of the failed runs and the reason for each failure is printed after the table.

## Solving a puzzle from code

All algorithms are called through `solve()` in `main.py`:

```python
from main import solve

puzzle = [
    [1, 0, 0, 0],
    [0, 0, 3, 0],
    [0, 4, 0, 0],
    [0, 0, 0, 2],
]   # 0 means an empty cell

result = solve("GA", puzzle, record_steps=False, time_limit=10)
print(result["solved"], result["status"])
print(result["solution"])
```

The algorithm name is `"Backtracking"`, `"GA"` or `"MA"`. Extra keyword arguments are passed to the algorithm, for example `solve("GA", puzzle, settings={"population_size": 200}, seed=1)`.

### Result format

Every algorithm returns the same dictionary:

```python
{
    "solved": True,
    "status": "solved",          # see the list below
    "solution": [...],           # 2D list, or the best board found if not solved
    "steps": [...],              # filled only when record_steps=True
    "execution_time": 0.25,      # seconds
    "iterations": 120,
    "metrics": {
        "backtracks": None,           # Backtracking
        "generations": 90,            # GA and MA
        "fitness_evaluations": 26940  # GA and MA
        # plus extra numbers for each algorithm (best fitness history, settings, ...)
    },
}
```

Possible values of `status`: `solved`, `max_generations`, `timeout`, `invalid_puzzle`, `not_available`, `bad_solution` and `error`.

Do not compare `iterations` between algorithms: one iteration means a different thing in each of them. Compare execution time, success rate over many puzzles, and the algorithm-specific numbers.

## The algorithms

### Backtracking

Finds the first empty cell, tries the allowed numbers, and goes back when no number fits. It is complete: it always finds a solution if one exists. It can record every event (try, place, remove, backtrack) for the GUI.

### Genetic Algorithm

- **Chromosome**: a full board. Every row contains each number from 1 to N exactly once, and the given numbers stay in place. So only column and sub-grid conflicts are possible.
- **Fitness**: the number of conflicts in the columns and sub-grids (0 means solved). Lower is better.
- **Selection**: tournament selection.
- **Crossover**: each row of the child comes from one of the two parents.
- **Mutation**: swaps two free cells inside a row. Most of the time the first cell is chosen from the cells that have a conflict.
- **Elitism and restart**: the best individuals are copied to the next generation, and the population is restarted if there is no improvement for many generations (our addition to the lecture GA). Selection: tournament, roulette wheel or ranking (`selection` setting).
- **Stop**: fitness 0, maximum generations, or time limit.

Default settings (`DEFAULT_SETTINGS` in `algorithms/genetic_algorithm.py`):

| Setting | Value | Meaning |
|---|---|---|
| `population_size` | 300 | individuals in each generation |
| `max_generations` | 3000 | stop after this many generations |
| `crossover_rate` | 0.9 | chance to do crossover |
| `mutation_rate` | 0.3 | chance to mutate each row of a child |
| `tournament_size` | 5 | individuals that compete in selection |
| `elite_count` | 4 | best individuals kept unchanged |
| `restart_after` | 250 | generations without improvement before a restart (0 = never) |

### Memetic Algorithm

The same as the GA, with steepest-ascent hill climbing on every child: all swaps inside the rows are evaluated, the best one is taken, and it stops at a local optimum. The MA does not use restarts. It never changes the given numbers. Its settings are in `algorithms/memetic_algorithm.py`.

### Limits

The GA and the MA are random algorithms. They can stop without a solution (`max_generations` or `timeout`), especially on hard 9x9 puzzles, and their results change from one run to another. Backtracking does not have this problem. The benchmark therefore reports the success rate over many puzzles, not the result of one run.

## Data

The benchmark loads puzzles from CSV files in the `data/` folder (columns `puzzle` and `solution`, empty cells are `0`). The files are part of the repo, so no download and no internet connection are needed:

| Size | File | Puzzles |
|---|---|---|
| 4x4 | `data/sudoku_4x4.csv` | 60 puzzles with a unique solution |
| 6x6 | `data/sudoku_6x6.csv` | 100 puzzles with a unique solution |
| 9x9 | `data/sudoku_sample.csv` | 60 puzzles with a unique solution (30 easier with 36 empty cells, 30 harder with 45) |

Puzzles are picked at random for each benchmark run, and every algorithm is tested on the same puzzles.

## Experiments

`python experiments.py 10 15` (runs, time limit) compares the selection methods, population sizes, mutation rates, and GA with MA. It prints the numbers and opens the charts in matplotlib windows. See also [the design diagrams](docs/DIAGRAMS.md).

## Project status

| Part | Status |
|---|---|
| Core (board and validation) | done |
| Backtracking | done |
| Genetic Algorithm | done |
| Memetic Algorithm | done |
| Benchmark and metrics | done |
| Pygame GUI | done |

## Team

| Member | Part |
|---|---|
| [Fares2772](https://github.com/Fares2772) | Core: board and validation |
| [Ziad Goda](https://github.com/Ziad-Goda-74) | Backtracking algorithm |
| [Karam Alatwan](https://github.com/Karam-Samer) | Genetic Algorithm and fitness function |
| [kamal15072](https://github.com/kamal15072) | Memetic Algorithm and local search |
| [yaseenhamdy001-spec](https://github.com/yaseenhamdy001-spec) | Pygame GUI |
| [saadeldaly](https://github.com/saadeldaly) | Integration, metrics, benchmark and tests |

## Working with Git

- One branch for each part, for example `feature/backtracking`.
- Small and clear commits.
- A pull request to review changes before they are merged into `main`.
- Do not change another member's files without telling them.
