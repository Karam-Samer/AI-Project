# styles.py
# Constants for the Sudoku GUI (colors are RGB tuples)

# ---------- Window settings ----------
WINDOW_WIDTH = 900
WINDOW_HEIGHT = 760
WINDOW_TITLE = "Sudoku Solver"
FPS = 60

# ---------- Main colors ----------
BACKGROUND_COLOR = (245, 247, 250)    # light gray
PANEL_COLOR = (255, 255, 255)         # white
PRIMARY_BLUE = (37, 99, 235)
HOVER_BLUE = (29, 78, 216)            # darker blue for button hover

TEXT_PRIMARY = (31, 41, 55)           # dark gray
TEXT_SECONDARY = (107, 114, 128)      # medium gray

BORDER_COLOR = (209, 213, 219)
GRID_LINE_COLOR = (156, 163, 175)     # thin lines between cells
BOX_LINE_COLOR = (55, 65, 81)         # thick lines around boxes

# ---------- Sudoku cell colors ----------
CELL_COLOR = (255, 255, 255)
SELECTED_CELL_COLOR = (147, 197, 253)
HIGHLIGHT_CELL_COLOR = (224, 236, 255)

# ---------- Number colors ----------
ORIGINAL_NUMBER_COLOR = (31, 41, 55)  # numbers from the puzzle
SOLVED_NUMBER_COLOR = (37, 99, 235)   # numbers entered by the solver

# ---------- Status colors ----------
SUCCESS_COLOR = (22, 163, 74)         # green
WARNING_COLOR = (217, 119, 6)         # orange
ERROR_COLOR = (220, 38, 38)           # red

# ---------- Button colors ----------
BUTTON_COLOR = (37, 99, 235)
BUTTON_TEXT_COLOR = (255, 255, 255)
BUTTON_DISABLED_COLOR = (209, 213, 219)

# ---------- Layout ----------
MARGIN = 40

GRID_SIZE = 540                       # board size in pixels (divisible by 4, 6 and 9)
GRID_X = MARGIN                       # top-left corner of the board
GRID_Y = 90
CELL_PADDING = 4                      # space between a cell edge and what is drawn inside

THIN_LINE_WIDTH = 1
THICK_LINE_WIDTH = 3

PANEL_X = GRID_X + GRID_SIZE + MARGIN # right panel (buttons and info)
PANEL_Y = GRID_Y
PANEL_WIDTH = WINDOW_WIDTH - PANEL_X - MARGIN
PANEL_HEIGHT = WINDOW_HEIGHT - PANEL_Y - MARGIN

# ---------- Fonts ----------
FONT_NAME = "arial"
TITLE_FONT_SIZE = 36
HEADING_FONT_SIZE = 26
NORMAL_FONT_SIZE = 20
SMALL_FONT_SIZE = 15