import time

from core.board import SUBGRID_SIZES, copy_board
from core.validation import is_board_valid

N = 0
iterations = 0
backtracks = 0
steps = []
record = False
start_time = 0
timeLimit = None
cancel = None


class _Stop(Exception):
    pass


def isSafe(board, row, col, num):
    for j in range(N):
        if board[row][j] == num:
            return False

    for i in range(N):
        if board[i][col] == num:
            return False

    box_rows, box_cols = SUBGRID_SIZES[N]
    start_row = row - row % box_rows
    start_col = col - col % box_cols
    for i in range(box_rows):
        for j in range(box_cols):
            if board[start_row + i][start_col + j] == num:
                return False

    return True


def findEmpty(board):
    for i in range(N):
        for j in range(N):
            if board[i][j] == 0:
                return i, j
    return None


def addStep(action, row, col, num):
    if record:
        steps.append({"action": action, "row": row, "col": col, "value": num})


def solveSudoku(board):
    global iterations, backtracks

    cell = findEmpty(board)
    if cell is None:
        return True

    row, col = cell

    for num in range(1, N + 1):
        if (cancel is not None and cancel.is_set()) or \
           (timeLimit is not None and time.perf_counter() - start_time >= timeLimit):
            raise _Stop

        iterations += 1
        addStep("try", row, col, num)

        if isSafe(board, row, col, num):
            board[row][col] = num
            addStep("place", row, col, num)

            if solveSudoku(board):
                return True

            board[row][col] = 0
            backtracks += 1
            addStep("remove", row, col, num)
            addStep("backtrack", row, col, num)

    return False


def solve_backtracking(board, record_steps=False, time_limit=None, cancel_event=None):
    global N, iterations, backtracks, steps, record, start_time, timeLimit, cancel

    N, iterations, backtracks, steps = len(board), 0, 0, []
    record, cancel = record_steps, cancel_event
    start_time = time.perf_counter()
    timeLimit = time_limit

    def finish(solved, solution, status, message):
        return {
            "solved": solved,
            "solution": solution,
            "steps": steps,
            "execution_time": time.perf_counter() - start_time,
            "iterations": iterations,
            "metrics": {"backtracks": backtracks, "generations": None,
                        "fitness_evaluations": None},
            "status": status,
            "message": message,
        }

    if not is_board_valid(board):
        return finish(False, None, "invalid_puzzle",
                      "Invalid puzzle: bad size/values or conflicting given numbers.")

    work = copy_board(board)

    if findEmpty(work) is None:
        return finish(True, work, "already_solved", "The board is already solved.")

    try:
        solved = solveSudoku(work)
    except _Stop:
        if cancel_event is not None and cancel_event.is_set():
            return finish(False, None, "cancelled", "Solving was cancelled.")
        return finish(False, None, "timeout", f"Stopped after {time_limit} seconds.")

    if solved:
        return finish(True, work, "solved", "Solved with backtracking.")
    return finish(False, None, "unsolvable", "No solution exists for this puzzle.")
