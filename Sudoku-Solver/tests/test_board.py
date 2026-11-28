
import pytest

from core.board import (
    create_empty_board,
    find_empty,
    copy_board,
    get_board_size,
    is_board_complete
)

from core.validation import (
    is_valid,
    is_board_valid
)


# Test 1: Create an empty 4x4 board
def test_create_empty_board():
    board = create_empty_board(4)

    assert len(board) == 4
    assert len(board[0]) == 4
    assert board == [
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0]
    ]


# Test 2: Reject unsupported board size
def test_create_empty_board_invalid_size():
    with pytest.raises(ValueError):
        create_empty_board(5)


# Test 3: Find the first empty cell
def test_find_empty():
    board = [
        [1, 2, 3, 4],
        [3, 0, 1, 2],
        [2, 1, 4, 3],
        [4, 3, 2, 1]
    ]

    assert find_empty(board) == (1, 1)


# Test 4: Check a full board
def test_find_empty_full_board():
    board = [
        [1, 2, 3, 4],
        [3, 4, 1, 2],
        [2, 1, 4, 3],
        [4, 3, 2, 1]
    ]

    assert find_empty(board) is None


# Test 5: Copy board independently
def test_copy_board():
    board = [
        [1, 2, 3, 4],
        [3, 4, 1, 2],
        [2, 1, 4, 3],
        [4, 3, 2, 1]
    ]

    copied = copy_board(board)
    copied[0][0] = 5

    assert board[0][0] == 1
    assert copied[0][0] == 5


# Test 6: Get board size
def test_get_board_size():
    board = create_empty_board(4)
    assert get_board_size(board) == 4


# Test 7: Check a valid number placement
def test_is_valid_placement():
    board = [
        [1, 2, 3, 4],
        [3, 4, 0, 2],
        [2, 1, 4, 3],
        [4, 3, 2, 1]
    ]

    assert is_valid(board, 1, 2, 1) is True


# Test 8: Reject duplicate numbers
def test_is_valid_duplicate():
    board = [
        [1, 2, 3, 4],
        [3, 4, 0, 2],
        [2, 1, 4, 3],
        [4, 3, 2, 1]
    ]

    assert is_valid(board, 1, 2, 4) is False


# Test 9: Reject duplicate in subgrid only
def test_is_valid_subgrid_conflict():
    board = create_empty_board(4)
    board[0][0] = 1

    assert is_valid(board, 1, 1, 1) is False


# Test 10: Check a valid board
def test_is_board_valid():
    board = [
        [1, 2, 3, 4],
        [3, 4, 0, 2],
        [2, 1, 4, 3],
        [4, 3, 2, 1]
    ]

    assert is_board_valid(board) is True


# Test 11: Reject an invalid board
def test_is_board_invalid():
    board = [
        [1, 2, 3, 4],
        [3, 4, 1, 2],
        [2, 1, 4, 3],
        [4, 3, 2, 2]
    ]

    assert is_board_valid(board) is False


# Test 12: Make sure validation does not change the original board
def test_is_board_valid_preserves_original():
    board = [
        [1, 2, 3, 4],
        [3, 4, 0, 2],
        [2, 1, 4, 3],
        [4, 3, 2, 1]
    ]

    original = copy_board(board)
    is_board_valid(board)

    assert board == original


# Test 13: An incomplete board is not complete
def test_is_board_complete_with_empty_cell():
    board = [
        [1, 2, 3, 4],
        [3, 4, 0, 2],
        [2, 1, 4, 3],
        [4, 3, 2, 1]
    ]

    assert is_board_complete(board) is False


# Test 14: A full board is complete
def test_is_board_complete_full():
    board = [
        [1, 2, 3, 4],
        [3, 4, 1, 2],
        [2, 1, 4, 3],
        [4, 3, 2, 1]
    ]

    assert is_board_complete(board) is True


# Test 15: Create an empty 6x6 board
def test_create_empty_6x6_board():
    board = create_empty_board(6)

    assert len(board) == 6
    assert all(len(row) == 6 for row in board)
    assert all(cell == 0 for row in board for cell in row)


# Test 16: Create an empty 9x9 board
def test_create_empty_9x9_board():
    board = create_empty_board(9)

    assert len(board) == 9
    assert all(len(row) == 9 for row in board)
    assert all(cell == 0 for row in board for cell in row)


# Test 17: Check 6x6 subgrid validation
def test_is_valid_6x6_subgrid():
    board = create_empty_board(6)
    board[0][0] = 5

    assert is_valid(board, 1, 2, 5) is False


# Test 18: Allow the same number in a different 6x6 subgrid
def test_is_valid_different_6x6_subgrid():
    board = create_empty_board(6)
    board[0][0] = 5

    assert is_valid(board, 2, 3, 5) is True


# Test 19: Check 9x9 subgrid validation
def test_is_valid_9x9_subgrid():
    board = create_empty_board(9)
    board[0][0] = 7

    assert is_valid(board, 2, 2, 7) is False


# Test 20: Allow the same number in a different 9x9 subgrid
def test_is_valid_different_9x9_subgrid():
    board = create_empty_board(9)
    board[0][0] = 7

    assert is_valid(board, 3, 3, 7) is True


# Test 21: Reject a number outside the allowed range
def test_is_board_invalid_number_range():
    board = create_empty_board(4)
    board[0][0] = 5

    assert is_board_valid(board) is False


# Test 22: Reject a board with an incorrect row length
def test_is_board_invalid_row_length():
    board = [
        [0, 0, 0, 0],
        [0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0]
    ]

    assert is_board_valid(board) is False


# Test 23: Reject a board with an incorrect number of rows
def test_is_board_invalid_row_count():
    board = [
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0]
    ]

    assert is_board_valid(board) is False


# Test 24: An empty board is valid
def test_empty_board_is_valid():
    board = create_empty_board(4)

    assert is_board_valid(board) is True


# Test 25: Reject duplicate numbers in the same column
def test_is_board_invalid_column_duplicate():
    board = create_empty_board(4)

    board[0][0] = 2
    board[2][0] = 2

    assert is_board_valid(board) is False


# Test 26: Reject duplicate numbers in the same row
def test_is_board_invalid_row_duplicate():
    board = create_empty_board(4)

    board[1][0] = 3
    board[1][3] = 3

    assert is_board_valid(board) is False


# Test 27: Reject duplicate numbers in the same subgrid
def test_is_board_invalid_subgrid_duplicate():
    board = create_empty_board(4)

    board[0][0] = 4
    board[1][1] = 4

    assert is_board_valid(board) is False