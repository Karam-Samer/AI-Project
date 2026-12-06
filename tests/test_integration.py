import importlib
import queue
import pytest
from core.board import copy_board, is_board_complete
from core.validation import is_board_valid
from main import ALGORITHMS, solve, solve_async
from evaluation.metrics import summarize
from evaluation.benchmark import load_puzzles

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

EASY_9, EASY_9_SOL = load_puzzles(21)[20]


def has_algo(name):
    mod_path, fn_name = ALGORITHMS[name]
    try:
        return hasattr(importlib.import_module(mod_path), fn_name)
    except ImportError:
        return False


def test_standard_result_keys():
    result = solve("GA", PUZZLE_4, time_limit=10, seed=1)
    for key in ("solved", "solution", "steps", "execution_time", "iterations", "metrics"):
        assert key in result
    for key in ("backtracks", "generations", "fitness_evaluations"):
        assert key in result["metrics"]


@pytest.mark.parametrize(
    "name",
    [
        pytest.param("Backtracking", marks=pytest.mark.skipif(not has_algo("Backtracking"), reason="not pushed yet")),
        pytest.param("GA"),
        pytest.param("MA", marks=pytest.mark.skipif(not has_algo("MA"), reason="not pushed yet")),
    ],
)
def test_easy_9x9_all_algorithms(name):
    kwargs = {"seed": 1} if name == "GA" else {}
    result = solve(name, EASY_9, time_limit=15, **kwargs)
    sol = result["solution"]
    assert result["solved"] is True
    assert is_board_complete(sol) and is_board_valid(copy_board(sol))
    assert all(sol[r][c] == EASY_9[r][c] for r in range(9) for c in range(9) if EASY_9[r][c] != 0)


def test_conflicting_puzzle():
    bad = [[1, 1, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
    result = solve("GA", bad, time_limit=5, seed=1)
    assert result["solved"] is False
    assert result["status"] == "invalid_puzzle"


def test_unsolvable_puzzle():
    unsolvable = [[1, 2, 0, 0], [0, 0, 3, 4], [0, 0, 0, 0], [0, 0, 0, 0]]
    result = solve("GA", unsolvable, time_limit=1, seed=1)
    assert result["solved"] is False


def test_4x4_and_6x6():
    r4 = solve("GA", PUZZLE_4, time_limit=10, seed=1)
    r6 = solve("GA", PUZZLE_6, time_limit=10, seed=1)
    assert r4["solved"] is True and is_board_valid(copy_board(r4["solution"]))
    assert r6["solved"] is True and is_board_valid(copy_board(r6["solution"]))


def test_missing_algorithm():
    result = solve("Unknown", PUZZLE_4)
    assert result["solved"] is False and result["status"] == "not_available"
    if not has_algo("Backtracking"):
        assert solve("Backtracking", PUZZLE_4)["status"] == "not_available"


def test_solve_async():
    q = queue.Queue()
    solve_async("GA", PUZZLE_4, q, record_steps=True, time_limit=10, seed=1)
    result = q.get(timeout=10)
    assert result["solved"] is True
    assert len(result["steps"]) > 0


def test_summarize():
    runs = [
        {"solved": True, "execution_time": 1.0, "iterations": 10, "metrics": {"backtracks": None, "generations": 10, "fitness_evaluations": 100}},
        {"solved": False, "execution_time": 3.0, "iterations": 30, "metrics": {"backtracks": None, "generations": 30, "fitness_evaluations": 300}},
    ]
    s = summarize(runs)
    assert s["success_rate"] == 50.0
    assert s["execution_time"] == 2.0 and s["iterations"] == 20.0
    assert s["backtracks"] is None and s["generations"] == 20.0 and s["fitness_evaluations"] == 200.0


def test_dataset_puzzle_matches_solution():
    result = solve("GA", EASY_9, time_limit=10, seed=1)
    assert result["solved"] is True
    assert result["solution"] == EASY_9_SOL
