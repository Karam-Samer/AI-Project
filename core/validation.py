from core.board import SUBGRID_SIZES


def is_valid(board, row, col, num):
    size = len(board)

    for c in range(size):
        if c != col and board[row][c] == num:
            return False

    for r in range(size):
        if r != row and board[r][col] == num:
            return False

    box_rows, box_cols = SUBGRID_SIZES[size]

    start_row = (row // box_rows) * box_rows
    start_col = (col // box_cols) * box_cols

    for r in range(start_row, start_row + box_rows):
        for c in range(start_col, start_col + box_cols):
            if (r, c) != (row, col) and board[r][c] == num:
                return False

    return True


def is_board_valid(board):
    size = len(board)

    if size not in SUBGRID_SIZES:
        return False

    for row in board:
        if len(row) != size:
            return False

    for row in range(size):
        for col in range(size):
            num = board[row][col]

            if num == 0:
                continue

            if num < 1 or num > size:
                return False

            if not is_valid(board, row, col, num):
                return False

    return True
