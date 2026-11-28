
# Supported Sudoku sizes
SUPPORTED_SIZES = [4, 6, 9]

# Subgrid dimensions for each Sudoku size
SUBGRID_SIZES = {
    4: (2, 2),
    6: (2, 3),
    9: (3, 3)
}

def create_empty_board(size):
    if size not in SUPPORTED_SIZES:
        raise ValueError("Unsupported Sudoku size")

    board = []

    for row in range(size):
        board.append([0] * size)

    return board

def find_empty(board):
    for row in range(len(board)):
        for col in range(len(board[row])):
            if board[row][col] == 0:
                return (row, col)

    return None

def copy_board(board):
    return [row[:] for row in board]

def get_board_size(board):
    return len(board)

def is_board_complete(board):
    for row in board:
        for cell in row:
            if cell == 0:
                return False

    return True