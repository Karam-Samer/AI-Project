from algorithms.backtracking import solve_backtracking
from core.board import create_empty_board, copy_board, is_board_complete
from core.validation import is_board_valid

PUZZLE_4 = [
    [1, 0, 0, 4],
    [0, 4, 1, 0],
    [2, 0, 0, 3],
    [0, 3, 2, 0],
]

PUZZLE_6 = [
    [1, 0, 3, 0, 5, 0],
    [0, 5, 0, 1, 0, 3],
    [2, 0, 1, 0, 6, 0],
    [0, 6, 0, 2, 0, 1],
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

SOLVED_4 = [[1, 2, 3, 4], [3, 4, 1, 2], [2, 1, 4, 3], [4, 3, 2, 1]]

# valid-looking givens but cell (0,3) has no possible number
UNSOLVABLE_4 = [
    [1, 2, 3, 0],
    [0, 0, 0, 4],
    [0, 0, 0, 0],
    [0, 0, 0, 0],
]


def check_solution(puzzle, result):
    sol = result["solution"]
    assert result["solved"] is True
    assert is_board_complete(sol)
    assert is_board_valid(sol)
    # given clues must be unchanged
    for r in range(len(puzzle)):
        for c in range(len(puzzle)):
            if puzzle[r][c] != 0:
                assert sol[r][c] == puzzle[r][c]


def test_solve_4x4():
    result = solve_backtracking(PUZZLE_4)
    check_solution(PUZZLE_4, result)
    assert result["status"] == "solved"


def test_solve_6x6():
    result = solve_backtracking(PUZZLE_6)
    check_solution(PUZZLE_6, result)


def test_solve_9x9():
    result = solve_backtracking(PUZZLE_9)
    check_solution(PUZZLE_9, result)
    assert result["iterations"] > 0


def test_solve_empty_boards():
    for size in (4, 6, 9):
        board = create_empty_board(size)
        result = solve_backtracking(board)
        check_solution(board, result)


def test_already_solved():
    result = solve_backtracking(SOLVED_4)
    assert result["solved"] is True
    assert result["status"] == "already_solved"
    assert result["iterations"] == 0
    assert result["solution"] == SOLVED_4


def test_unsolvable():
    result = solve_backtracking(UNSOLVABLE_4)
    assert result["solved"] is False
    assert result["solution"] is None
    assert result["status"] == "unsolvable"


def test_invalid_puzzle_conflict():
    board = create_empty_board(4)
    board[0][0] = 1
    board[0][3] = 1
    result = solve_backtracking(board)
    assert result["solved"] is False
    assert result["status"] == "invalid"
    assert result["iterations"] == 0


def test_invalid_puzzle_bad_size():
    result = solve_backtracking([[0, 0], [0, 0]])
    assert result["solved"] is False
    assert result["status"] == "invalid"


def test_input_board_not_modified():
    original = copy_board(PUZZLE_9)
    solve_backtracking(PUZZLE_9, record_steps=True)
    assert PUZZLE_9 == original


def test_fast_mode_has_no_steps():
    result = solve_backtracking(PUZZLE_4, record_steps=False)
    assert result["steps"] == []


def test_record_steps_mode():
    result = solve_backtracking(PUZZLE_9, record_steps=True)
    steps = result["steps"]
    assert len(steps) > 0
    actions = {s["action"] for s in steps}
    assert {"try", "place"} <= actions
    assert all({"action", "row", "col", "value"} <= set(s) for s in steps)
    assert sum(1 for s in steps if s["action"] == "try") == result["iterations"]
    assert sum(1 for s in steps if s["action"] == "backtrack") == result["metrics"]["backtracks"]


def test_backtracks_counted():
    result = solve_backtracking(PUZZLE_9)
    assert result["metrics"]["backtracks"] > 0


def test_result_format():
    result = solve_backtracking(PUZZLE_4)
    assert {"solved", "solution", "steps", "execution_time", "iterations", "metrics"} <= set(result)
    assert {"backtracks", "generations", "fitness_evaluations"} <= set(result["metrics"])
    assert result["metrics"]["generations"] is None
    assert result["metrics"]["fitness_evaluations"] is None
    assert result["execution_time"] >= 0


def test_time_limit():
    result = solve_backtracking(create_empty_board(9), time_limit=0)
    assert result["solved"] is False
    assert result["status"] == "timeout"
