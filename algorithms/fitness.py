"""Fitness function for the Sudoku Genetic Algorithm.

Fitness = number of conflicts in the board.
Lower is better. 0 means the board is a correct solution.

In our chromosome every row already has the numbers 1..N once,
so the row conflicts are always 0. We still count them so the function
works for any board.
"""

from core.board import SUBGRID_SIZES


def count_missing(numbers, size):
    """How many numbers from 1..size are missing (a duplicate means a missing number)."""
    return size - len(set(numbers))


def row_conflicts(board):
    size = len(board)
    total = 0
    for row in board:
        total += count_missing(row, size)
    return total


def column_conflicts(board):
    size = len(board)
    total = 0
    for col in range(size):
        column = [board[row][col] for row in range(size)]
        total += count_missing(column, size)
    return total


def box_conflicts(board):
    size = len(board)
    box_rows, box_cols = SUBGRID_SIZES[size]
    total = 0
    for start_row in range(0, size, box_rows):
        for start_col in range(0, size, box_cols):
            box = []
            for r in range(start_row, start_row + box_rows):
                for c in range(start_col, start_col + box_cols):
                    box.append(board[r][c])
            total += count_missing(box, size)
    return total


def calculate_fitness(board):
    """Total number of conflicts (rows + columns + boxes). 0 = solved."""
    return row_conflicts(board) + column_conflicts(board) + box_conflicts(board)
