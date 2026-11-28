
from core.board import SUBGRID_SIZES


def is_valid(board, row, col, num):
    size = len(board)

    # Check the row
    for c in range(size):
        if c != col and board[row][c] == num:
            return False

    # Check the column
    for r in range(size):
        if r != row and board[r][col] == num:
            return False

    # Get subgrid dimensions
    box_rows, box_cols = SUBGRID_SIZES[size]

    start_row = (row // box_rows) * box_rows
    start_col = (col // box_cols) * box_cols

    # Check the subgrid
    for r in range(start_row, start_row + box_rows):
        for c in range(start_col, start_col + box_cols):
            if (r, c) != (row, col) and board[r][c] == num:
                return False

    return True


def is_board_valid(board):
    size = len(board)

    # Check if board size is supported
    if size not in SUBGRID_SIZES:
        return False

    # Check if all rows have the correct length
    for row in board:
        if len(row) != size:
            return False

    # Check every cell
    for row in range(size):
        for col in range(size):
            num = board[row][col]

            # Empty cells are allowed
            if num == 0:
                continue

            # Check number range
            if num < 1 or num > size:
                return False

            # Temporarily remove the number
            board[row][col] = 0

            valid = is_valid(board, row, col, num)

            # Restore the original number
            board[row][col] = num

            if not valid:
                return False

    return True
