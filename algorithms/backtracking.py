"""Backtracking solver for Sudoku (4x4, 6x6, 9x9).

Uses the shared core functions: find_empty, is_valid, is_board_valid,
copy_board, get_board_size.
"""

import time

from core.board import find_empty, copy_board, get_board_size
from core.validation import is_valid, is_board_valid


class _TimeLimitReached(Exception):
    pass


def solve_backtracking(board, record_steps=False, time_limit=None):
    """Solve a Sudoku puzzle with recursive backtracking.

    Args:
        board: 2D list (0 = empty). It is NOT modified.
        record_steps: True -> log every event for the GUI (uses more memory).
                      False -> fast mode for benchmarks (steps = []).
        time_limit: optional max seconds. If reached, returns status "timeout".

    Returns the unified result dict:
        {
          "solved": bool,
          "solution": 2D list or None,
          "steps": list of events (empty if record_steps=False),
          "execution_time": seconds,
          "iterations": number of numbers tried,
          "metrics": {"backtracks": int, "generations": None, "fitness_evaluations": None},
          "status": "solved" | "already_solved" | "unsolvable" | "invalid" | "timeout",
          "message": readable text,
        }

    Each step is a dict: {"action": "try" | "place" | "remove" | "backtrack",
                          "row": int, "col": int, "value": int}
    """
    start = time.perf_counter()
    state = {"iterations": 0, "backtracks": 0}
    steps = []

    def finish(solved, solution, status, message):
        return {
            "solved": solved,
            "solution": solution,
            "steps": steps,
            "execution_time": time.perf_counter() - start,
            "iterations": state["iterations"],
            "metrics": {
                "backtracks": state["backtracks"],
                "generations": None,
                "fitness_evaluations": None,
            },
            "status": status,
            "message": message,
        }

    # 1) Validate the puzzle first (shape, range, conflicts in given numbers)
    if not is_board_valid(board):
        return finish(False, None, "invalid",
                      "Invalid puzzle: bad size/values or conflicting given numbers.")

    work = copy_board(board)
    size = get_board_size(work)

    # 2) Already solved?
    if find_empty(work) is None:
        return finish(True, work, "already_solved", "The board is already solved.")

    # 3) Recursive search
    def solve():
        cell = find_empty(work)
        if cell is None:
            return True  # no empty cells left -> solved

        row, col = cell
        for num in range(1, size + 1):
            if time_limit is not None and time.perf_counter() - start >= time_limit:
                raise _TimeLimitReached

            state["iterations"] += 1
            if record_steps:
                steps.append({"action": "try", "row": row, "col": col, "value": num})

            if is_valid(work, row, col, num):
                work[row][col] = num
                if record_steps:
                    steps.append({"action": "place", "row": row, "col": col, "value": num})

                if solve():
                    return True

                # dead end below -> remove and go back
                work[row][col] = 0
                state["backtracks"] += 1
                if record_steps:
                    steps.append({"action": "remove", "row": row, "col": col, "value": num})
                    steps.append({"action": "backtrack", "row": row, "col": col, "value": num})

        return False

    try:
        solved = solve()
    except _TimeLimitReached:
        return finish(False, None, "timeout", f"Stopped after {time_limit} seconds.")

    if solved:
        return finish(True, work, "solved", "Solved with backtracking.")
    return finish(False, None, "unsolvable", "No solution exists for this puzzle.")
