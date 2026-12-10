# gui.py
# Main window of the Sudoku Solver: events, buttons, solving and step playback

import queue
import pygame
from core.board import SUPPORTED_SIZES, create_empty_board, copy_board
from core.validation import is_valid, is_board_valid
from data.sample_puzzles import SAMPLE_PUZZLES
from gui.styles import (
    WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE, FPS,
    BACKGROUND_COLOR, PANEL_COLOR, PRIMARY_BLUE,
    TEXT_PRIMARY, TEXT_SECONDARY, BORDER_COLOR,
    SUCCESS_COLOR, WARNING_COLOR, ERROR_COLOR,
    GRID_X, GRID_Y, GRID_SIZE,
    PANEL_X, PANEL_Y, PANEL_WIDTH, PANEL_HEIGHT,
    FONT_NAME, TITLE_FONT_SIZE, NORMAL_FONT_SIZE, SMALL_FONT_SIZE,
)
from gui.components import (
    get_cell_size, get_number_font, draw_board_background,
    draw_highlighted_cell, draw_selected_cell, draw_grid,
    draw_numbers, draw_button,
)

ALGORITHMS = ["Backtracking", "GA", "MA"]
DIGITS = ["1", "2", "3", "4", "5", "6", "7", "8", "9"]
TIME_LIMIT = 30  # seconds for the algorithm

STATUS_TEXT = {
    "solved": "Puzzle solved",
    "already_solved": "The puzzle was already solved",
    "unsolvable": "This puzzle has no solution",
    "invalid": "The puzzle is invalid",
    "invalid_puzzle": "The puzzle is invalid",
    "timeout": "Time limit reached",
    "max_generations": "Maximum number of generations reached",
    "not_available": "This algorithm is not available",
    "error": "An error happened while solving",
    "bad_solution": "The algorithm returned a wrong solution",
}

# ---------- Button positions (inside the right panel) ----------
INNER_X = PANEL_X + 16
INNER_WIDTH = PANEL_WIDTH - 32

size_rects = []
for i in range(len(SUPPORTED_SIZES)):
    size_rects.append(pygame.Rect(INNER_X + i * 72, PANEL_Y + 34, 64, 30))

algorithm_rects = []
for i in range(len(ALGORITHMS)):
    algorithm_rects.append(pygame.Rect(INNER_X, PANEL_Y + 94 + i * 36, INNER_WIDTH, 30))

start_rect = pygame.Rect(INNER_X, PANEL_Y + 214, 100, 36)
pause_rect = pygame.Rect(INNER_X + 108, PANEL_Y + 214, 100, 36)
resume_rect = pygame.Rect(INNER_X, PANEL_Y + 258, 100, 36)
reset_rect = pygame.Rect(INNER_X + 108, PANEL_Y + 258, 100, 36)
clear_rect = pygame.Rect(INNER_X, PANEL_Y + 302, INNER_WIDTH, 36)

# sample buttons (below the message, under the grid)
SAMPLES_Y = GRID_Y + GRID_SIZE + 58
sample_rects = []
for i in range(2):
    sample_rects.append(pygame.Rect(GRID_X + 100 + i * 118, SAMPLES_Y, 110, 32))

# ---------- All the changing data of the program ----------
# mode is one of: "edit", "solving", "playing", "paused", "done"
state = {
    "mode": "edit",
    "board_size": 9,
    "board": [],
    "original_board": [],
    "selected_row": -1,
    "selected_col": -1,
    "algorithm": "Backtracking",
    "sample_index": -1,  # -1 means no sample is loaded
    "result_queue": None,
    "result": None,
    "steps": [],
    "step_index": 0,
    "last_step_time": 0,
    "step_delay": 15,
    "steps_per_tick": 5,
    "highlight": None,
    "generation": None,
    "fitness": None,
    "message": "",
    "message_color": TEXT_PRIMARY,
    "title_font": None,
    "normal_font": None,
    "small_font": None,
    "number_font": None,
}


def set_message(text, color):
    state["message"] = text
    state["message_color"] = color


def reset_results():
    state["result_queue"] = None
    state["result"] = None
    state["steps"] = []
    state["step_index"] = 0
    state["highlight"] = None
    state["generation"] = None
    state["fitness"] = None


def clear_board():
    size = state["board_size"]
    state["board"] = create_empty_board(size)
    state["original_board"] = create_empty_board(size)
    state["selected_row"] = -1
    state["selected_col"] = -1
    state["sample_index"] = -1
    state["mode"] = "edit"
    reset_results()
    set_message("Click a cell and type a number", TEXT_SECONDARY)


def reset_board():
    state["board"] = copy_board(state["original_board"])
    state["mode"] = "edit"
    reset_results()
    set_message("Puzzle restored", TEXT_SECONDARY)


def change_size(new_size):
    state["board_size"] = new_size
    state["number_font"] = get_number_font(new_size)
    clear_board()


def load_sample(index):
    sample = SAMPLE_PUZZLES[state["board_size"]][index]
    clear_board()  # removes the old board, results, steps and highlight
    # copies, so editing does not change the original sample
    state["board"] = copy_board(sample["board"])
    state["original_board"] = copy_board(sample["board"])
    state["sample_index"] = index
    set_message(sample["name"] + " loaded", TEXT_SECONDARY)


def enter_number(number):
    row = state["selected_row"]
    col = state["selected_col"]
    if row < 0:
        set_message("Select a cell first", WARNING_COLOR)
        return

    board = state["board"]
    old_number = board[row][col]
    board[row][col] = 0  # empty the cell before checking
    if is_valid(board, row, col, number):
        board[row][col] = number
        state["original_board"][row][col] = number
        set_message("", TEXT_PRIMARY)
    else:
        board[row][col] = old_number
        set_message("That number conflicts with the row, column or box", ERROR_COLOR)


def keep_clues(new_board):
    # copy of new_board where the original puzzle numbers are put back
    board = copy_board(new_board)
    size = state["board_size"]
    for row in range(size):
        for col in range(size):
            if state["original_board"][row][col] != 0:
                board[row][col] = state["original_board"][row][col]
    return board


def start_solving():
    if not is_board_valid(state["board"]):
        set_message("The puzzle has conflicting numbers", ERROR_COLOR)
        return

    # imported here because main.py also imports gui.py
    from main import solve_async

    state["result_queue"] = queue.Queue()
    state["mode"] = "solving"
    state["selected_row"] = -1
    state["selected_col"] = -1
    set_message("Solving...", PRIMARY_BLUE)

    # the algorithm gets a copy, so it cannot change our board
    solve_async(state["algorithm"], copy_board(state["board"]), state["result_queue"],
                record_steps=True, time_limit=TIME_LIMIT)


def get_message_color(status):
    if status == "solved" or status == "already_solved":
        return SUCCESS_COLOR
    elif status == "timeout" or status == "max_generations" or status == "not_available":
        return WARNING_COLOR
    else:
        return ERROR_COLOR


def start_playback():
    state["mode"] = "playing"
    state["last_step_time"] = pygame.time.get_ticks()
    if state["algorithm"] == "Backtracking":
        state["step_delay"] = 100
        state["steps_per_tick"] = 1
    else:
        state["step_delay"] = 200
        state["steps_per_tick"] = 1
    set_message("Showing the steps...", PRIMARY_BLUE)


def finish_playback():
    result = state["result"]
    solution = result.get("solution")
    if solution is not None:
        # show the solution if it was solved, or if there were no steps to play
        if result.get("solved") or len(state["steps"]) == 0:
            state["board"] = keep_clues(solution)

    state["highlight"] = None
    state["mode"] = "done"

    status = result.get("status")
    text = result.get("message")
    if not text:
        text = result.get("error")
    if not text:
        text = STATUS_TEXT.get(status, str(status))
    set_message(text, get_message_color(status))


def check_queue():
    if state["mode"] != "solving":
        return
    if state["result_queue"].empty():
        return

    result = state["result_queue"].get()
    state["result"] = result
    steps = result.get("steps")
    if steps is None:
        steps = []
    state["steps"] = steps
    state["step_index"] = 0

    if len(steps) > 0:
        start_playback()
    else:
        finish_playback()


def do_step(step):
    if state["algorithm"] == "Backtracking":
        action = step["action"]
        row = step["row"]
        col = step["col"]
        if action == "place" or action == "remove":
            if state["original_board"][row][col] == 0:  # never change the clues
                if action == "place":
                    state["board"][row][col] = step["value"]
                else:
                    state["board"][row][col] = 0
            state["highlight"] = None
        else:  # "try" or "backtrack"
            state["highlight"] = (row, col)
    else:
        state["board"] = keep_clues(step["board"])
        state["generation"] = step["generation"]
        state["fitness"] = step["fitness"]


def play_steps():
    if state["mode"] != "playing":
        return

    now = pygame.time.get_ticks()
    if now - state["last_step_time"] < state["step_delay"]:
        return
    state["last_step_time"] = now

    for i in range(state["steps_per_tick"]):
        if state["step_index"] >= len(state["steps"]):
            break
        do_step(state["steps"][state["step_index"]])
        state["step_index"] = state["step_index"] + 1

    if state["step_index"] >= len(state["steps"]):
        finish_playback()


def handle_click(pos):
    mode = state["mode"]
    x, y = pos

    if mode == "edit":
        for i in range(len(SUPPORTED_SIZES)):
            if size_rects[i].collidepoint(pos) and SUPPORTED_SIZES[i] != state["board_size"]:
                change_size(SUPPORTED_SIZES[i])
        for i in range(len(ALGORITHMS)):
            if algorithm_rects[i].collidepoint(pos):
                state["algorithm"] = ALGORITHMS[i]
        if GRID_X <= x < GRID_X + GRID_SIZE and GRID_Y <= y < GRID_Y + GRID_SIZE:
            cell_size = get_cell_size(state["board_size"])
            state["selected_col"] = (x - GRID_X) // cell_size
            state["selected_row"] = (y - GRID_Y) // cell_size
        if start_rect.collidepoint(pos):
            start_solving()

    if mode == "playing" and pause_rect.collidepoint(pos):
        state["mode"] = "paused"
        set_message("Paused", WARNING_COLOR)

    if mode == "paused" and resume_rect.collidepoint(pos):
        state["mode"] = "playing"
        state["last_step_time"] = pygame.time.get_ticks()
        set_message("Showing the steps...", PRIMARY_BLUE)

    if (mode == "playing" or mode == "paused" or mode == "done") and reset_rect.collidepoint(pos):
        reset_board()

    if mode != "solving" and clear_rect.collidepoint(pos):
        clear_board()

    if mode != "solving":
        for i in range(len(sample_rects)):
            if sample_rects[i].collidepoint(pos):
                load_sample(i)


def handle_key(event):
    if state["mode"] != "edit":
        return

    row = state["selected_row"]
    col = state["selected_col"]
    if event.key == pygame.K_BACKSPACE or event.key == pygame.K_DELETE:
        if row >= 0:
            state["board"][row][col] = 0
            state["original_board"][row][col] = 0
            set_message("", TEXT_PRIMARY)
    elif event.unicode in DIGITS:
        number = int(event.unicode)
        if number <= state["board_size"]:
            enter_number(number)
        else:
            set_message("Only numbers 1 to " + str(state["board_size"]) + " are allowed", WARNING_COLOR)


def draw_text(screen, text, font, color, x, y):
    text_surface = font.render(text, True, color)
    screen.blit(text_surface, (x, y))


def get_info_lines():
    size = state["board_size"]
    result = state["result"]
    mode = state["mode"]

    if mode == "edit":
        status = "ready"
    elif mode == "done":
        status = str(result.get("status"))
    else:
        status = mode

    lines = []
    lines.append("Algorithm: " + state["algorithm"])
    lines.append("Board: " + str(size) + "x" + str(size))
    lines.append("Status: " + status)

    if result is not None:
        execution_time = result.get("execution_time")
        if execution_time is None:
            lines.append("Time: -")
        else:
            lines.append("Time: " + str(round(execution_time, 3)) + " s")

        iterations = result.get("iterations")
        if iterations is None:
            lines.append("Iterations: -")
        else:
            lines.append("Iterations: " + str(iterations))

        metrics = result.get("metrics")
        if metrics is None:
            metrics = {}
        if metrics.get("backtracks") is not None:
            lines.append("Backtracks: " + str(metrics["backtracks"]))
        if metrics.get("generations") is not None:
            lines.append("Generations: " + str(metrics["generations"]))
        if metrics.get("fitness_evaluations") is not None:
            lines.append("Fitness evals: " + str(metrics["fitness_evaluations"]))
        local_search = metrics.get("local_search")
        if local_search is not None:
            lines.append("Local Search calls: " + str(local_search["calls"]))
            lines.append("LS evaluations: " + str(local_search["evaluations"]))
            lines.append("LS improvements: " + str(local_search["improvements"]))            

    if state["generation"] is not None:
        lines.append("Generation: " + str(state["generation"]))
        lines.append("Fitness: " + str(state["fitness"]))

    return lines


def draw_panel(screen):
    mouse_pos = pygame.mouse.get_pos()
    mode = state["mode"]
    normal_font = state["normal_font"]
    small_font = state["small_font"]

    panel_rect = pygame.Rect(PANEL_X, PANEL_Y, PANEL_WIDTH, PANEL_HEIGHT)
    pygame.draw.rect(screen, PANEL_COLOR, panel_rect, border_radius=8)
    pygame.draw.rect(screen, BORDER_COLOR, panel_rect, 1, border_radius=8)

    # the selected size / algorithm is blue, the others are gray
    draw_text(screen, "Board size", small_font, TEXT_SECONDARY, INNER_X, PANEL_Y + 12)
    for i in range(len(SUPPORTED_SIZES)):
        size = SUPPORTED_SIZES[i]
        text = str(size) + "x" + str(size)
        is_selected = (size == state["board_size"])
        is_hovered = size_rects[i].collidepoint(mouse_pos)
        draw_button(screen, size_rects[i], text, normal_font, is_hovered, is_selected)

    draw_text(screen, "Algorithm", small_font, TEXT_SECONDARY, INNER_X, PANEL_Y + 72)
    for i in range(len(ALGORITHMS)):
        is_selected = (ALGORITHMS[i] == state["algorithm"])
        is_hovered = algorithm_rects[i].collidepoint(mouse_pos)
        draw_button(screen, algorithm_rects[i], ALGORITHMS[i], normal_font, is_hovered, is_selected)

    start_enabled = (mode == "edit")
    pause_enabled = (mode == "playing")
    resume_enabled = (mode == "paused")
    reset_enabled = (mode == "playing" or mode == "paused" or mode == "done")
    clear_enabled = (mode != "solving")

    draw_button(screen, start_rect, "Start", normal_font, start_rect.collidepoint(mouse_pos), start_enabled)
    draw_button(screen, pause_rect, "Pause", normal_font, pause_rect.collidepoint(mouse_pos), pause_enabled)
    draw_button(screen, resume_rect, "Resume", normal_font, resume_rect.collidepoint(mouse_pos), resume_enabled)
    draw_button(screen, reset_rect, "Reset", normal_font, reset_rect.collidepoint(mouse_pos), reset_enabled)
    draw_button(screen, clear_rect, "Clear", normal_font, clear_rect.collidepoint(mouse_pos), clear_enabled)

    y = PANEL_Y + 350
    for line in get_info_lines():
        draw_text(screen, line, small_font, TEXT_PRIMARY, INNER_X, y)
        y = y + 20


def draw_samples(screen):
    mouse_pos = pygame.mouse.get_pos()
    normal_font = state["normal_font"]
    draw_text(screen, "Samples", state["small_font"], TEXT_SECONDARY, GRID_X, SAMPLES_Y + 7)
    for i in range(len(sample_rects)):
        # the loaded sample is blue, the other one is gray
        is_selected = (i == state["sample_index"])
        is_hovered = sample_rects[i].collidepoint(mouse_pos)
        draw_button(screen, sample_rects[i], "Sample " + str(i + 1), normal_font, is_hovered, is_selected)


def draw_everything(screen):
    size = state["board_size"]
    screen.fill(BACKGROUND_COLOR)
    draw_text(screen, WINDOW_TITLE, state["title_font"], PRIMARY_BLUE, GRID_X, 25)

    draw_board_background(screen)
    if state["highlight"] is not None:
        draw_highlighted_cell(screen, state["highlight"][0], state["highlight"][1], size)
    if state["mode"] == "edit":
        draw_selected_cell(screen, state["selected_row"], state["selected_col"], size)
    draw_grid(screen, size)
    draw_numbers(screen, state["board"], state["original_board"], size, state["number_font"])

    draw_panel(screen)
    draw_samples(screen)

    message = state["message"]
    if len(message) > 70:
        message = message[:67] + "..."
    draw_text(screen, message, state["normal_font"], state["message_color"], GRID_X, GRID_Y + GRID_SIZE + 14)


def run():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption(WINDOW_TITLE)
    clock = pygame.time.Clock()

    state["title_font"] = pygame.font.SysFont(FONT_NAME, TITLE_FONT_SIZE)
    state["normal_font"] = pygame.font.SysFont(FONT_NAME, NORMAL_FONT_SIZE)
    state["small_font"] = pygame.font.SysFont(FONT_NAME, SMALL_FONT_SIZE)
    change_size(state["board_size"])

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                handle_click(event.pos)
            elif event.type == pygame.KEYDOWN:
                handle_key(event)

        check_queue()
        play_steps()
        draw_everything(screen)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()