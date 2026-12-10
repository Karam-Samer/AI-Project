# components.py
# Simple drawing functions for the Sudoku GUI
# This file only draws. Events and game logic are in gui.py

import pygame
from core.board import SUPPORTED_SIZES, SUBGRID_SIZES
from gui.styles import (
    GRID_X, GRID_Y, GRID_SIZE, CELL_PADDING, FONT_NAME,
    CELL_COLOR, SELECTED_CELL_COLOR, HIGHLIGHT_CELL_COLOR,
    GRID_LINE_COLOR, BOX_LINE_COLOR, THIN_LINE_WIDTH, THICK_LINE_WIDTH,
    ORIGINAL_NUMBER_COLOR, SOLVED_NUMBER_COLOR,
    PRIMARY_BLUE, HOVER_BLUE, TEXT_SECONDARY,
    BUTTON_COLOR, BUTTON_TEXT_COLOR, BUTTON_DISABLED_COLOR,
)


def get_cell_size(board_size):
    if board_size not in SUPPORTED_SIZES:
        raise ValueError("Unsupported board size: " + str(board_size))

    # 540 divides evenly by 4, 6 and 9
    return GRID_SIZE // board_size


def get_box_size(board_size):
    # returns (rows in a box, columns in a box) from core.board
    if board_size not in SUPPORTED_SIZES:
        raise ValueError("Unsupported board size: " + str(board_size))

    return SUBGRID_SIZES[board_size]


def get_cell_rect(row, col, board_size):
    cell_size = get_cell_size(board_size)
    x = GRID_X + col * cell_size
    y = GRID_Y + row * cell_size
    return pygame.Rect(x, y, cell_size, cell_size)


def get_number_font(board_size):
    # bigger numbers for bigger cells
    cell_size = get_cell_size(board_size)
    font_size = cell_size // 2
    if font_size < 12:
        font_size = 12  # never smaller than 12
    return pygame.font.SysFont(FONT_NAME, font_size)


def check_board_dimensions(board, board_size):
    # the board must be a square list of lists with board_size rows and columns
    if board_size not in SUPPORTED_SIZES:
        raise ValueError("Unsupported board size: " + str(board_size))

    if len(board) != board_size:
        raise ValueError("Board does not have " + str(board_size) + " rows")

    for row in board:
        if len(row) != board_size:
            raise ValueError("Board does not have " + str(board_size) + " columns")


def draw_board_background(screen):
    board_rect = pygame.Rect(GRID_X, GRID_Y, GRID_SIZE, GRID_SIZE)
    pygame.draw.rect(screen, CELL_COLOR, board_rect)


def draw_highlighted_cell(screen, row, col, board_size):
    if row < 0 or row >= board_size or col < 0 or col >= board_size:
        return  # cell is outside the board

    cell_rect = get_cell_rect(row, col, board_size)
    pygame.draw.rect(screen, HIGHLIGHT_CELL_COLOR, cell_rect)


def draw_selected_cell(screen, row, col, board_size):
    if row < 0 or row >= board_size or col < 0 or col >= board_size:
        return  # cell is outside the board

    cell_rect = get_cell_rect(row, col, board_size)
    pygame.draw.rect(screen, SELECTED_CELL_COLOR, cell_rect)

    # blue border drawn a little inside the cell so the grid lines do not cover it
    border_rect = cell_rect.inflate(-CELL_PADDING, -CELL_PADDING)
    pygame.draw.rect(screen, PRIMARY_BLUE, border_rect, 3)


def draw_grid(screen, board_size):
    cell_size = get_cell_size(board_size)
    box_rows, box_cols = get_box_size(board_size)
    top = GRID_Y
    bottom = GRID_Y + GRID_SIZE
    left = GRID_X
    right = GRID_X + GRID_SIZE

    # thin lines first
    for i in range(board_size + 1):
        position = i * cell_size
        if i % box_cols != 0:
            x = GRID_X + position
            pygame.draw.line(screen, GRID_LINE_COLOR, (x, top), (x, bottom), THIN_LINE_WIDTH)
        if i % box_rows != 0:
            y = GRID_Y + position
            pygame.draw.line(screen, GRID_LINE_COLOR, (left, y), (right, y), THIN_LINE_WIDTH)

    # thick lines (box borders) on top
    for i in range(board_size + 1):
        position = i * cell_size
        if i % box_cols == 0:
            x = GRID_X + position
            pygame.draw.line(screen, BOX_LINE_COLOR, (x, top), (x, bottom), THICK_LINE_WIDTH)
        if i % box_rows == 0:
            y = GRID_Y + position
            pygame.draw.line(screen, BOX_LINE_COLOR, (left, y), (right, y), THICK_LINE_WIDTH)


def draw_numbers(screen, board, original_board, board_size, font):
    check_board_dimensions(board, board_size)
    check_board_dimensions(original_board, board_size)

    for row in range(board_size):
        for col in range(board_size):
            number = board[row][col]
            if number == 0:
                continue  # empty cell

            # original numbers are dark, solver numbers are blue
            if original_board[row][col] != 0:
                color = ORIGINAL_NUMBER_COLOR
            else:
                color = SOLVED_NUMBER_COLOR

            text = font.render(str(number), True, color)
            cell_rect = get_cell_rect(row, col, board_size)
            text_rect = text.get_rect(center=cell_rect.center)
            screen.blit(text, text_rect)


def draw_button(screen, rect, text, font, is_hovered, is_enabled):
    if not is_enabled:
        button_color = BUTTON_DISABLED_COLOR
        text_color = TEXT_SECONDARY
    elif is_hovered:
        button_color = HOVER_BLUE
        text_color = BUTTON_TEXT_COLOR
    else:
        button_color = BUTTON_COLOR
        text_color = BUTTON_TEXT_COLOR

    pygame.draw.rect(screen, button_color, rect, border_radius=8)

    text_surface = font.render(text, True, text_color)
    text_rect = text_surface.get_rect(center=rect.center)
    screen.blit(text_surface, text_rect)