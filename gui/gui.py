import queue
import threading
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
TIME_LIMIT = 30

STATUS_TEXT = {
    "solved": "Puzzle solved",
    "already_solved": "The puzzle was already solved",
    "unsolvable": "This puzzle has no solution",
    "invalid": "The puzzle is invalid",
    "invalid_puzzle": "The puzzle is invalid",
    "timeout": "Time limit reached",
    "cancelled": "Solving stopped",
    "max_generations": "Maximum number of generations reached",
    "not_available": "This algorithm is not available",
    "error": "An error happened while solving",
    "bad_solution": "The algorithm returned a wrong solution",
}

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

slower_rect = pygame.Rect(INNER_X, PANEL_Y + 346, 100, 30)
faster_rect = pygame.Rect(INNER_X + 108, PANEL_Y + 346, 100, 30)
skip_rect = pygame.Rect(INNER_X, PANEL_Y + 382, 100, 30)
compare_rect = pygame.Rect(INNER_X + 108, PANEL_Y + 382, 100, 30)

SAMPLES_Y = GRID_Y + GRID_SIZE + 58
sample_rects = []
for i in range(3):
    sample_rects.append(pygame.Rect(GRID_X + 100 + i * 118, SAMPLES_Y, 110, 32))

state = {
    "mode": "edit",
    "board_size": 9,
    "board": [],
    "original_board": [],
    "selected_row": -1,
    "selected_col": -1,
    "algorithm": "Backtracking",
    "sample_index": -1,
    "result_queue": None,
    "cancel_event": None,
    "speed": 1.0,
    "comparison": [],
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
    state["cancel_event"] = None
    state["comparison"] = []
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
    clear_board()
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
    board[row][col] = 0
    if is_valid(board, row, col, number):
        board[row][col] = number
        state["original_board"][row][col] = number
        set_message("", TEXT_PRIMARY)
    else:
        board[row][col] = old_number
        set_message("That number conflicts with the row, column or box", ERROR_COLOR)


def keep_clues(new_board):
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

    from main import solve_async

    state["result_queue"] = queue.Queue()
    state["mode"] = "solving"
    state["cancel_event"] = threading.Event()
    state["selected_row"] = -1
    state["selected_col"] = -1
    set_message("Solving...", PRIMARY_BLUE)

    solve_async(state["algorithm"], copy_board(state["board"]), state["result_queue"],
                record_steps=True, time_limit=TIME_LIMIT,
                cancel_event=state["cancel_event"])


def get_message_color(status):
    if status == "solved" or status == "already_solved":
        return SUCCESS_COLOR
    elif status == "cancelled" or status == "timeout" or status == "max_generations" or status == "not_available":
        return WARNING_COLOR
    else:
        return ERROR_COLOR


def start_playback():
    state["mode"] = "playing"
    state["last_step_time"] = pygame.time.get_ticks()
    if state["algorithm"] == "Backtracking":
        state["step_delay"] = 100
    else:
        state["step_delay"] = 200
    state["steps_per_tick"] = max(1, len(state["steps"]) // 600)
    set_message("Showing the steps...", PRIMARY_BLUE)


def finish_playback():
    result = state["result"]
    solution = result.get("solution")
    if solution is not None:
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
            if state["original_board"][row][col] == 0:
                if action == "place":
                    state["board"][row][col] = step["value"]
                else:
                    state["board"][row][col] = 0
            state["highlight"] = None
        else:
            state["highlight"] = (row, col)
    else:
        state["board"] = keep_clues(step["board"])
        state["generation"] = step["generation"]
        state["fitness"] = step["fitness"]


def play_steps():
    if state["mode"] != "playing":
        return

    now = pygame.time.get_ticks()
    if now - state["last_step_time"] < state["step_delay"] / state["speed"]:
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

    if mode not in ("solving", "comparing") and clear_rect.collidepoint(pos):
        clear_board()

    if mode == "solving" or mode == "comparing":
        if pause_rect.collidepoint(pos) and state["cancel_event"] is not None:
            state["cancel_event"].set()
            set_message("Stopping...", WARNING_COLOR)
        return

    if slower_rect.collidepoint(pos):
        state["speed"] = max(0.25, state["speed"] / 2)
    if faster_rect.collidepoint(pos):
        state["speed"] = min(8.0, state["speed"] * 2)
    if mode in ("playing", "paused") and skip_rect.collidepoint(pos):
        while state["step_index"] < len(state["steps"]):
            do_step(state["steps"][state["step_index"]])
            state["step_index"] += 1
        finish_playback()
    if mode in ("edit", "done") and compare_rect.collidepoint(pos):
        compare_all()
        return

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


def compare_all():
    from main import solve
    if not is_board_valid(state["board"]):
        set_message(STATUS_TEXT["invalid"], ERROR_COLOR)
        return
    puzzle = copy_board(state["original_board"])
    reset_results()
    state["board"] = copy_board(puzzle)
    state["mode"] = "comparing"
    cancel = state["cancel_event"] = threading.Event()
    results = state["result_queue"] = queue.Queue()

    def worker():
        for name in ALGORITHMS:
            if cancel.is_set():
                break
            results.put((name, solve(name, copy_board(puzzle), time_limit=TIME_LIMIT,
                                     cancel_event=cancel)))
        results.put(None)

    threading.Thread(target=worker, daemon=True).start()
    set_message("Comparing the three algorithms...", PRIMARY_BLUE)


def check_comparison():
    while state["mode"] == "comparing" and not state["result_queue"].empty():
        item = state["result_queue"].get()
        if item is None:
            state["mode"] = "done"
            set_message("Comparison finished", SUCCESS_COLOR)
            return
        name, result = item
        ok = "solved" if result.get("solved") else str(result.get("status"))
        state["comparison"].append(name + ": " + ok + ", " + str(round(result.get("execution_time") or 0, 3)) + " s")
        if result.get("solved"):
            state["board"] = keep_clues(result["solution"])


def draw_conflicts(screen):
    size = state["board_size"]
    cell = get_cell_size(size)
    for r in range(size):
        for c in range(size):
            value = state["board"][r][c]
            if value and not state["original_board"][r][c] and not is_valid(state["board"], r, c, value):
                pygame.draw.rect(screen, ERROR_COLOR, (GRID_X + c * cell + 3, GRID_Y + r * cell + 3, cell - 6, cell - 6), 2)


def draw_fitness_graph(screen):
    result = state["result"]
    history = ((result or {}).get("metrics") or {}).get("best_fitness_history") or []
    if len(history) < 2 or state["mode"] == "solving":
        return
    area = pygame.Rect(INNER_X, PANEL_Y + 578, INNER_WIDTH, 44)
    draw_text(screen, "Best fitness per generation", state["small_font"], TEXT_SECONDARY, area.x, area.y - 18)
    pygame.draw.rect(screen, BORDER_COLOR, area, 1)
    top = max(1, max(history))
    points = [(area.x + 2 + i * (area.w - 4) / (len(history) - 1),
               area.bottom - 3 - value * (area.h - 6) / top) for i, value in enumerate(history)]
    pygame.draw.lines(screen, PRIMARY_BLUE, False, points, 2)


def draw_text(screen, text, font, color, x, y):
    text_surface = font.render(text, True, color)
    screen.blit(text_surface, (x, y))


def get_info_lines():
    result = state["result"]
    mode = state["mode"]
    status = "ready" if mode == "edit" else mode
    if mode == "done" and result is not None:
        status = str(result.get("status"))
    lines = ["Status: " + status + "   Speed: " + str(state["speed"]) + "x"]

    if state["comparison"]:
        return lines + state["comparison"]
    if result is not None:
        lines.append("Time: " + str(round(result.get("execution_time") or 0, 3)) + " s"
                     + "   Iterations: " + str(result.get("iterations")))
        metrics = result.get("metrics") or {}
        if metrics.get("backtracks") is not None:
            lines.append("Backtracks: " + str(metrics["backtracks"]))
        if metrics.get("generations") is not None:
            lines.append("Generations: " + str(metrics["generations"]))
            lines.append("Fitness evals: " + str(metrics.get("fitness_evaluations")))
        local_search = metrics.get("local_search")
        if local_search is not None:
            lines.append("LS calls: " + str(local_search["calls"])
                         + "   moves: " + str(local_search["improvements"]))
    if state["generation"] is not None:
        lines.append("Shown: gen " + str(state["generation"]) + ", fitness " + str(state["fitness"]))
    return lines


def draw_panel(screen):
    mouse_pos = pygame.mouse.get_pos()
    mode = state["mode"]
    normal_font = state["normal_font"]
    small_font = state["small_font"]

    panel_rect = pygame.Rect(PANEL_X, PANEL_Y, PANEL_WIDTH, PANEL_HEIGHT)
    pygame.draw.rect(screen, PANEL_COLOR, panel_rect, border_radius=8)
    pygame.draw.rect(screen, BORDER_COLOR, panel_rect, 1, border_radius=8)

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
    clear_enabled = (mode not in ("solving", "comparing"))
    busy = (mode in ("solving", "comparing"))

    draw_button(screen, start_rect, "Start", normal_font, start_rect.collidepoint(mouse_pos), start_enabled)
    draw_button(screen, pause_rect, "Stop" if busy else "Pause", normal_font,
                pause_rect.collidepoint(mouse_pos), pause_enabled or busy)
    draw_button(screen, resume_rect, "Resume", normal_font, resume_rect.collidepoint(mouse_pos), resume_enabled)
    draw_button(screen, reset_rect, "Reset", normal_font, reset_rect.collidepoint(mouse_pos), reset_enabled)
    draw_button(screen, clear_rect, "Clear", normal_font, clear_rect.collidepoint(mouse_pos), clear_enabled)

    playing = (mode in ("playing", "paused"))
    for rect, label, enabled in ((slower_rect, "Slower", True), (faster_rect, "Faster", True),
                                 (skip_rect, "Skip", playing), (compare_rect, "Compare", mode in ("edit", "done"))):
        draw_button(screen, rect, label, normal_font, rect.collidepoint(mouse_pos), enabled)

    y = PANEL_Y + 418
    for line in get_info_lines():
        draw_text(screen, line, small_font, TEXT_PRIMARY, INNER_X, y)
        y = y + 17


def draw_samples(screen):
    mouse_pos = pygame.mouse.get_pos()
    normal_font = state["normal_font"]
    draw_text(screen, "Samples", state["small_font"], TEXT_SECONDARY, GRID_X, SAMPLES_Y + 7)
    for i in range(len(sample_rects)):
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
    if state["algorithm"] != "Backtracking" and state["mode"] in ("playing", "paused", "done"):
        draw_conflicts(screen)

    draw_panel(screen)
    draw_samples(screen)
    draw_fitness_graph(screen)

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
        check_comparison()
        play_steps()
        draw_everything(screen)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
