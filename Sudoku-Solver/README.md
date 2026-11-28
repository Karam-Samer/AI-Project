# Sudoku Solver – Core Module

## Overview
This module handles Sudoku board creation, copying, and validation. It supports 4x4, 6x6, and 9x9 Sudoku boards.

## Project Structure

```text
core/
    board.py
    validation.py

tests/
    test_board.py
```

## Board Module (`board.py`)

The board module provides the following functions:

- `create_empty_board(size)`: Creates an empty Sudoku board filled with zeros.
- `find_empty(board)`: Finds the first empty cell and returns its position.
- `copy_board(board)`: Creates an independent copy of the board.
- `get_board_size(board)`: Returns the board size.
- `is_board_complete(board)`: Checks whether the board has any empty cells.

## Validation Module (`validation.py`)

- `is_valid(board, row, col, num)`: Checks whether a number can be placed in a specific cell without conflicts.
- `is_board_valid(board)`: Checks the board for invalid sizes, incorrect row lengths, out-of-range numbers, and duplicate numbers.

Validation checks rows, columns, and subgrids.

## Supported Board Sizes

| Board Size | Subgrid Size |
|---|---|
| 4x4 | 2x2 |
| 6x6 | 2x3 |
| 9x9 | 3x3 |

## Testing

The module is tested using Pytest.

Run the tests with:

```bash
python -m pytest -v
```

The test suite contains 27 tests covering board creation, copying, empty cell detection, validation, and board completion.