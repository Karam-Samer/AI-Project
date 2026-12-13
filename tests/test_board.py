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


def test_create_empty_board_invalid_size():
    with pytest.raises(ValueError):
        create_empty_board(5)


def test_find_empty():
    board = [
        [1, 2, 3, 4],
        [3, 0, 1, 2],
        [2, 1, 4, 3],
        [4, 3, 2, 1]
    ]

    assert find_empty(board) == (1, 1)


def test_find_empty_full_board():
    board = [
        [1, 2, 3, 4],
        [3, 4, 1, 2],
        [2, 1, 4, 3],
        [4, 3, 2, 1]
    ]

    assert find_empty(board) is None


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


def test_get_board_size():
    board = create_empty_board(4)
    assert get_board_size(board) == 4


def test_is_valid_placement():
    board = [
        [1, 2, 3, 4],
        [3, 4, 0, 2],
        [2, 1, 4, 3],
        [4, 3, 2, 1]
    ]

    assert is_valid(board, 1, 2, 1) is True


def test_is_valid_duplicate():
    board = [
        [1, 2, 3, 4],
        [3, 4, 0, 2],
        [2, 1, 4, 3],
        [4, 3, 2, 1]
    ]

    assert is_valid(board, 1, 2, 4) is False


def test_is_valid_subgrid_conflict():
    board = create_empty_board(4)
    board[0][0] = 1

    assert is_valid(board, 1, 1, 1) is False


def test_is_board_valid():
    board = [
        [1, 2, 3, 4],
        [3, 4, 0, 2],
        [2, 1, 4, 3],
        [4, 3, 2, 1]
    ]

    assert is_board_valid(board) is True


def test_is_board_invalid():
    board = [
        [1, 2, 3, 4],
        [3, 4, 1, 2],
        [2, 1, 4, 3],
        [4, 3, 2, 2]
    ]

    assert is_board_valid(board) is False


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


def test_is_board_complete_with_empty_cell():
    board = [
        [1, 2, 3, 4],
        [3, 4, 0, 2],
        [2, 1, 4, 3],
        [4, 3, 2, 1]
    ]

    assert is_board_complete(board) is False


def test_is_board_complete_full():
    board = [
        [1, 2, 3, 4],
        [3, 4, 1, 2],
        [2, 1, 4, 3],
        [4, 3, 2, 1]
    ]

    assert is_board_complete(board) is True


def test_create_empty_6x6_board():
    board = create_empty_board(6)

    assert len(board) == 6
    assert all(len(row) == 6 for row in board)
    assert all(cell == 0 for row in board for cell in row)


def test_create_empty_9x9_board():
    board = create_empty_board(9)

    assert len(board) == 9
    assert all(len(row) == 9 for row in board)
    assert all(cell == 0 for row in board for cell in row)


def test_is_valid_6x6_subgrid():
    board = create_empty_board(6)
    board[0][0] = 5

    assert is_valid(board, 1, 2, 5) is False


def test_is_valid_different_6x6_subgrid():
    board = create_empty_board(6)
    board[0][0] = 5

    assert is_valid(board, 2, 3, 5) is True


def test_is_valid_9x9_subgrid():
    board = create_empty_board(9)
    board[0][0] = 7

    assert is_valid(board, 2, 2, 7) is False


def test_is_valid_different_9x9_subgrid():
    board = create_empty_board(9)
    board[0][0] = 7

    assert is_valid(board, 3, 3, 7) is True


def test_is_board_invalid_number_range():
    board = create_empty_board(4)
    board[0][0] = 5

    assert is_board_valid(board) is False


def test_is_board_invalid_row_length():
    board = [
        [0, 0, 0, 0],
        [0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0]
    ]

    assert is_board_valid(board) is False


def test_is_board_invalid_row_count():
    board = [
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0]
    ]

    assert is_board_valid(board) is False


def test_empty_board_is_valid():
    board = create_empty_board(4)

    assert is_board_valid(board) is True


def test_is_board_invalid_column_duplicate():
    board = create_empty_board(4)

    board[0][0] = 2
    board[2][0] = 2

    assert is_board_valid(board) is False


def test_is_board_invalid_row_duplicate():
    board = create_empty_board(4)

    board[1][0] = 3
    board[1][3] = 3

    assert is_board_valid(board) is False


def test_is_board_invalid_subgrid_duplicate():
    board = create_empty_board(4)

    board[0][0] = 4
    board[1][1] = 4

    assert is_board_valid(board) is False
