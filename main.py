import threading
from algorithms.backtracking import solve_backtracking
from algorithms.genetic_algorithm import genetic_algorithm
from algorithms.memetic_algorithm import memetic_algorithm
from core.board import copy_board, is_board_complete
from core.validation import is_board_valid

ALGORITHMS = {
    "Backtracking": solve_backtracking,
    "GA": genetic_algorithm,
    "MA": memetic_algorithm,
}


def make_result(status, error=None):
    result = {
        "solved": False,
        "status": status,
        "solution": None,
        "steps": [],
        "execution_time": 0.0,
        "iterations": None,
        "metrics": {
            "backtracks": None,
            "generations": None,
            "fitness_evaluations": None,
        },
    }
    if error is not None:
        result["error"] = error
    return result


def is_valid_solution(puzzle, solution):
    if not solution or not is_board_valid(copy_board(solution)) or not is_board_complete(solution):
        return False
    size = len(puzzle)
    if len(solution) != size:
        return False
    for r in range(size):
        if len(solution[r]) != size:
            return False
        for c in range(size):
            if puzzle[r][c] != 0 and solution[r][c] != puzzle[r][c]:
                return False
    return True


def solve(name, board, record_steps=False, time_limit=None, **kwargs):
    if name not in ALGORITHMS:
        return make_result("not_available")
    fn = ALGORITHMS[name]

    puzzle = copy_board(board)
    if not is_board_valid(copy_board(puzzle)):
        return make_result("invalid_puzzle")

    try:
        result = fn(copy_board(puzzle), record_steps=record_steps, time_limit=time_limit, **kwargs)
    except (ValueError, TypeError, KeyError, IndexError) as e:
        return make_result("error", str(e))

    for key in ("solved", "solution", "steps", "execution_time", "iterations"):
        result.setdefault(key, None)
    if not isinstance(result.get("metrics"), dict):
        result["metrics"] = {}
    for key in ("backtracks", "generations", "fitness_evaluations"):
        result["metrics"].setdefault(key, None)

    if result["solved"] and not is_valid_solution(puzzle, result["solution"]):
        result["solved"] = False
        result["status"] = "bad_solution"
    return result


def solve_async(name, board, queue, record_steps=True, time_limit=None, **kwargs):
    def worker():
        queue.put(solve(name, board, record_steps=record_steps, time_limit=time_limit, **kwargs))

    thread = threading.Thread(target=worker, daemon=True)
    thread.start()
    return thread


def main():
    from gui.gui import run
    run()


if __name__ == "__main__":
    main()
