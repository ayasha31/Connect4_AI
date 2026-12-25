
import asyncio
import math
import pygame

from board import (
    ROWS,
    COLS,
    PLAYER,
    AI,
    create_board,
    get_next_open_row,
    drop_piece,
)
from minimax import minimax


# =========================================================
# INITIALIZATION
# =========================================================

pygame.init()

WIDTH = 1050
HEIGHT = 900

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("CONNECT FOUR | AI EDITION")

clock = pygame.time.Clock()

FPS = 60

# =========================================================
# COLORS
# =========================================================

BG = (12, 15, 35)
BG_LIGHT = (22, 24, 52)

PURPLE = (91, 70, 180)
PURPLE_LIGHT = (126, 100, 230)
PURPLE_DARK = (53, 43, 115)

CYAN = (65, 225, 240)
CYAN_DARK = (30, 155, 180)

WHITE = (245, 246, 255)
MUTED = (145, 151, 185)

RED = (255, 75, 105)
RED_DARK = (180, 35, 75)

YELLOW = (255, 205, 75)
YELLOW_DARK = (190, 130, 35)

PANEL = (24, 27, 57)
PANEL_LIGHT = (34, 37, 75)

BLACK = (5, 8, 22)

# =========================================================
# FONTS
# =========================================================

FONT_TITLE = pygame.font.SysFont("arial", 52, bold=True)
FONT_SUBTITLE = pygame.font.SysFont("arial", 17, bold=True)
FONT_LARGE = pygame.font.SysFont("arial", 31, bold=True)
FONT_MEDIUM = pygame.font.SysFont("arial", 23, bold=True)
FONT_NORMAL = pygame.font.SysFont("arial", 18)
FONT_SMALL = pygame.font.SysFont("arial", 14, bold=True)
FONT_TINY = pygame.font.SysFont("arial", 12)

# =========================================================
# LAYOUT
# =========================================================

BOARD_X = 175
BOARD_Y = 295

CELL = 100

BOARD_WIDTH = COLS * CELL
BOARD_HEIGHT = ROWS * CELL

BOARD_RECT = pygame.Rect(
    BOARD_X,
    BOARD_Y,
    BOARD_WIDTH,
    BOARD_HEIGHT
)

# =========================================================
# GAME STATE
# =========================================================

game_mode = "menu"

board = create_board()

current_piece = PLAYER

game_over = False
winner = None

ai_thinking = False
animating = False

selected_heuristic = 2

status_message = "CHOOSE YOUR GAME MODE"

running = True

# =========================================================
# BUTTONS
# =========================================================

PVP_BUTTON = pygame.Rect(275, 470, 500, 70)
AI_BUTTON = pygame.Rect(275, 565, 500, 70)

MENU_BUTTON = pygame.Rect(340, 790, 160, 48)
RESTART_BUTTON = pygame.Rect(550, 790, 160, 48)

HEURISTIC_BUTTONS = [
    pygame.Rect(215, 685, 140, 45),
    pygame.Rect(375, 685, 140, 45),
    pygame.Rect(535, 685, 140, 45),
    pygame.Rect(695, 685, 140, 45),
]

# =========================================================
# HELPERS
# =========================================================

def valid_columns():
    return [
        col for col in range(COLS)
        if board[0][col] == 0
    ]


def check_win(piece):
    # Horizontal
    for row in range(ROWS):
        for col in range(COLS - 3):
            if all(
                board[row][col + i] == piece
                for i in range(4)
            ):
                return True

    # Vertical
    for row in range(ROWS - 3):
        for col in range(COLS):
            if all(
                board[row + i][col] == piece
                for i in range(4)
            ):
                return True

    # Positive diagonal
    for row in range(ROWS - 3):
        for col in range(COLS - 3):
            if all(
                board[row + i][col + i] == piece
                for i in range(4)
            ):
                return True

    # Negative diagonal
    for row in range(3, ROWS):
        for col in range(COLS - 3):
            if all(
                board[row - i][col + i] == piece
                for i in range(4)
            ):
                return True

    return False


def board_is_full():
    return len(valid_columns()) == 0


def start_game(mode):
    global board
    global game_mode
    global current_piece
    global game_over
    global winner
    global ai_thinking
    global animating
    global status_message

    board = create_board()

    game_mode = mode

    current_piece = PLAYER

    game_over = False
    winner = None

    ai_thinking = False
    animating = False

    if mode == "pvp":
        status_message = "RED PLAYER'S TURN"
    else:
        status_message = "YOUR TURN"


def draw_text(
    surface,
    text,
    font,
    color,
    x,
    y,
    center=True
):
    image = font.render(text, True, color)

    rect = image.get_rect()

    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)

    surface.blit(image, rect)


# =========================================================
# BACKGROUND
# =========================================================

def draw_background():
    screen.fill(BG)

    # Ambient lighting
    pygame.draw.circle(
        screen,
        (31, 25, 78),
        (90, 80),
        240
    )

    pygame.draw.circle(
        screen,
        (27, 36, 78),
        (950, 820),
        260
    )

    pygame.draw.circle(
        screen,
        (23, 45, 73),
        (850, 100),
        170
    )

    # Subtle background dots
    for x in range(25, WIDTH, 50):
        for y in range(25, HEIGHT, 50):
            pygame.draw.circle(
                screen,
                (35, 39, 70),
                (x, y),
                1
            )


# =========================================================
# GLASS PANELS
# =========================================================

def draw_glass_panel(rect, radius=18):
    shadow = rect.move(0, 7)

    pygame.draw.rect(
        screen,
        (7, 9, 25),
        shadow,
        border_radius=radius
    )

    pygame.draw.rect(
        screen,
        PANEL,
        rect,
        border_radius=radius
    )

    pygame.draw.rect(
        screen,
        (58, 62, 110),
        rect,
        width=1,
        border_radius=radius
    )


# =========================================================
# HEADER
# =========================================================

def draw_header():
    draw_text(
        screen,
        "CONNECT FOUR",
        FONT_TITLE,
        WHITE,
        WIDTH // 2,
        65
    )

    draw_text(
        screen,
        "STRATEGY • INTELLIGENCE • VICTORY",
        FONT_SUBTITLE,
        CYAN,
        WIDTH // 2,
        112
    )

    pygame.draw.line(
        screen,
        (55, 61, 105),
        (260, 145),
        (790, 145),
        1
    )


# =========================================================
# BUTTON DRAWING
# =========================================================

def draw_button(rect, text, mouse_pos, color=PURPLE):
    hovered = rect.collidepoint(mouse_pos)

    button_color = (
        PURPLE_LIGHT if hovered else color
    )

    pygame.draw.rect(
        screen,
        (7, 9, 25),
        rect.move(0, 5),
        border_radius=14
    )

    pygame.draw.rect(
        screen,
        button_color,
        rect,
        border_radius=14
    )

    if hovered:
        pygame.draw.rect(
            screen,
            CYAN,
            rect,
            width=2,
            border_radius=14
        )

    draw_text(
        screen,
        text,
        FONT_MEDIUM,
        WHITE,
        rect.centerx,
        rect.centery
    )


# =========================================================
# HEURISTIC SELECTION
# =========================================================

def draw_heuristic_selector(mouse_pos):
    draw_text(
        screen,
        "SELECT AI STRATEGY",
        FONT_SMALL,
        MUTED,
        WIDTH // 2,
        655
    )

    names = ["H1", "H2", "H3", "H4"]

    descriptions = [
        "BASIC",
        "CENTER",
        "THREAT",
        "SMART"
    ]

    for i, rect in enumerate(HEURISTIC_BUTTONS):
        selected = selected_heuristic == i + 1
        hovered = rect.collidepoint(mouse_pos)

        color = (
            CYAN_DARK if selected
            else PURPLE_LIGHT if hovered
            else PANEL_LIGHT
        )

        pygame.draw.rect(
            screen,
            color,
            rect,
            border_radius=10
        )

        pygame.draw.rect(
            screen,
            CYAN if selected else (65, 70, 115),
            rect,
            width=2 if selected else 1,
            border_radius=10
        )

        draw_text(
            screen,
            names[i],
            FONT_SMALL,
            WHITE,
            rect.centerx,
            rect.centery - 7
        )

        draw_text(
            screen,
            descriptions[i],
            FONT_TINY,
            WHITE,
            rect.centerx,
            rect.centery + 11
        )


# =========================================================
# MENU
# =========================================================

def draw_menu():
    mouse_pos = pygame.mouse.get_pos()

    draw_header()

    draw_glass_panel(
        pygame.Rect(215, 190, 620, 230)
    )

    draw_text(
        screen,
        "WELCOME TO THE GAME",
        FONT_LARGE,
        WHITE,
        WIDTH // 2,
        245
    )

    draw_text(
        screen,
        "Connect four pieces to win.",
        FONT_NORMAL,
        MUTED,
        WIDTH // 2,
        295
    )

    draw_text(
        screen,
        "Choose your opponent and start playing.",
        FONT_NORMAL,
        MUTED,
        WIDTH // 2,
        325
    )

    # Decorative pieces
    pygame.draw.circle(
        screen,
        RED,
        (390, 375),
        17
    )

    pygame.draw.circle(
        screen,
        YELLOW,
        (430, 375),
        17
    )

    pygame.draw.circle(
        screen,
        CYAN,
        (470, 375),
        17
    )

    draw_button(
        PVP_BUTTON,
        "2 PLAYERS  |  PLAYER VS PLAYER",
        mouse_pos
    )

    draw_button(
        AI_BUTTON,
        "1 PLAYER  |  HUMAN VS AI",
        mouse_pos,
        color=(48, 105, 145)
    )

    draw_heuristic_selector(mouse_pos)

    draw_text(
        screen,
        "MINIMAX AI • ALPHA-BETA PRUNING",
        FONT_SMALL,
        CYAN,
        WIDTH // 2,
        770
    )

    draw_text(
        screen,
        "PYTHON • PYGAME • CONNECT FOUR",
        FONT_TINY,
        MUTED,
        WIDTH // 2,
        810
    )


# =========================================================
# PLAYER CARDS
# =========================================================

def draw_player_card(
    rect,
    title,
    subtitle,
    piece_color,
    active
):
    draw_glass_panel(rect)

    border_color = CYAN if active else (58, 62, 105)

    pygame.draw.rect(
        screen,
        border_color,
        rect,
        width=2 if active else 1,
        border_radius=18
    )

    pygame.draw.circle(
        screen,
        piece_color,
        (rect.x + 42, rect.centery),
        17
    )

    pygame.draw.circle(
        screen,
        WHITE,
        (rect.x + 36, rect.centery - 6),
        5
    )

    draw_text(
        screen,
        title,
        FONT_MEDIUM,
        WHITE,
        rect.x + 75,
        rect.y + 30,
        center=False
    )

    draw_text(
        screen,
        subtitle,
        FONT_SMALL,
        MUTED,
        rect.x + 75,
        rect.y + 65,
        center=False
    )


def draw_player_cards():
    left = pygame.Rect(175, 170, 330, 95)
    right = pygame.Rect(545, 170, 330, 95)

    if game_mode == "pvp":
        draw_player_card(
            left,
            "RED PLAYER",
            "PLAYER 1",
            RED,
            current_piece == PLAYER and not game_over
        )

        draw_player_card(
            right,
            "YELLOW PLAYER",
            "PLAYER 2",
            YELLOW,
            current_piece == AI and not game_over
        )

    else:
        draw_player_card(
            left,
            "YOU",
            "PLAYER",
            RED,
            current_piece == PLAYER and not game_over
        )

        draw_player_card(
            right,
            "AI OPPONENT",
            f"STRATEGY H{selected_heuristic}",
            YELLOW,
            current_piece == AI and not game_over
        )


# =========================================================
# BOARD LAYER
# =========================================================

def create_board_layer():
    layer = pygame.Surface(
        (BOARD_WIDTH, BOARD_HEIGHT),
        pygame.SRCALPHA
    )

    pygame.draw.rect(
        layer,
        PURPLE,
        (0, 0, BOARD_WIDTH, BOARD_HEIGHT),
        border_radius=25
    )

    pygame.draw.rect(
        layer,
        PURPLE_LIGHT,
        (0, 0, BOARD_WIDTH, BOARD_HEIGHT),
        width=4,
        border_radius=25
    )

    # Transparent holes allow the pieces to appear behind
    # the board surface.
    for row in range(ROWS):
        for col in range(COLS):
            x = col * CELL + CELL // 2
            y = row * CELL + CELL // 2

            pygame.draw.circle(
                layer,
                (0, 0, 0, 0),
                (x, y),
                37
            )

    return layer


BOARD_LAYER = create_board_layer()


def draw_board_shadow():
    shadow_rect = BOARD_RECT.move(0, 12)

    pygame.draw.rect(
        screen,
        BLACK,
        shadow_rect,
        border_radius=27
    )


# =========================================================
# GAME PIECES
# =========================================================

def draw_disc(x, y, color, radius=34):
    dark_color = (
        RED_DARK if color == RED else YELLOW_DARK
    )

    pygame.draw.circle(
        screen,
        dark_color,
        (int(x), int(y + 3)),
        radius + 2
    )

    pygame.draw.circle(
        screen,
        color,
        (int(x), int(y)),
        radius
    )

    pygame.draw.circle(
        screen,
        WHITE,
        (int(x - radius * 0.28), int(y - radius * 0.32)),
        max(4, radius // 5)
    )

    pygame.draw.arc(
        screen,
        dark_color,
        (
            int(x - radius * 0.65),
            int(y - radius * 0.65),
            radius * 1.3,
            radius * 1.3
        ),
        math.pi * 0.1,
        math.pi * 0.9,
        3
    )


def draw_placed_pieces():
    for row in range(ROWS):
        for col in range(COLS):
            piece = board[row][col]

            if piece == 0:
                continue

            color = RED if piece == PLAYER else YELLOW

            x = BOARD_X + col * CELL + CELL // 2
            y = BOARD_Y + row * CELL + CELL // 2

            draw_disc(x, y, color)


def draw_hover_piece():
    if game_over or ai_thinking or animating:
        return

    if game_mode == "ai" and current_piece == AI:
        return

    mouse_x, mouse_y = pygame.mouse.get_pos()

    if not BOARD_RECT.collidepoint(mouse_x, mouse_y):
        return

    col = (mouse_x - BOARD_X) // CELL

    if col not in valid_columns():
        return

    color = RED if current_piece == PLAYER else YELLOW

    x = BOARD_X + col * CELL + CELL // 2
    y = BOARD_Y - 45

    draw_disc(x, y, color, 29)


# =========================================================
# BOARD DRAWING
# =========================================================

def draw_board():
    draw_board_shadow()

    # Draw pieces first so they appear behind the board.
    draw_placed_pieces()

    # The board surface has transparent holes.
    screen.blit(
        BOARD_LAYER,
        (BOARD_X, BOARD_Y)
    )

    draw_hover_piece()


# =========================================================
# STATUS
# =========================================================

def draw_status():
    rect = pygame.Rect(300, 270, 450, 40)

    if game_over:
        color = CYAN
    elif ai_thinking:
        color = YELLOW
    else:
        color = WHITE

    draw_text(
        screen,
        status_message,
        FONT_SMALL,
        color,
        WIDTH // 2,
        rect.centery
    )


# =========================================================
# RESULT OVERLAY
# =========================================================

def draw_result_overlay():
    if not game_over:
        return

    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    overlay.fill((5, 7, 20, 175))

    screen.blit(overlay, (0, 0))

    panel = pygame.Rect(265, 350, 520, 210)

    draw_glass_panel(panel)

    if winner is None:
        title = "IT'S A DRAW!"
        color = CYAN

    elif winner == PLAYER:
        title = (
            "RED PLAYER WINS!"
            if game_mode == "pvp"
            else "YOU WIN!"
        )
        color = RED

    else:
        title = (
            "YELLOW PLAYER WINS!"
            if game_mode == "pvp"
            else "AI WINS!"
        )
        color = YELLOW

    draw_text(
        screen,
        title,
        FONT_LARGE,
        color,
        WIDTH // 2,
        410
    )

    draw_text(
        screen,
        "WELL PLAYED!",
        FONT_NORMAL,
        MUTED,
        WIDTH // 2,
        460
    )


# =========================================================
# GAME SCREEN
# =========================================================

def draw_game():
    mouse_pos = pygame.mouse.get_pos()

    draw_header()
    draw_player_cards()
    draw_status()
    draw_board()

    draw_button(
        MENU_BUTTON,
        "MAIN MENU",
        mouse_pos,
        color=(48, 75, 120)
    )

    draw_button(
        RESTART_BUTTON,
        "RESTART",
        mouse_pos,
        color=(48, 105, 145)
    )

    draw_result_overlay()


# =========================================================
# ANIMATED DROP
# =========================================================

async def animate_drop(col, row, piece):
    global animating

    animating = True

    x = BOARD_X + col * CELL + CELL // 2

    # Board row 0 is the top and ROWS - 1 is the bottom.
    target_y = BOARD_Y + row * CELL + CELL // 2

    color = RED if piece == PLAYER else YELLOW

    y = BOARD_Y - 45
    velocity = 0

    gravity = 1.5

    while y < target_y:
        velocity += gravity
        y += velocity

        if y > target_y:
            y = target_y

        draw_background()
        draw_header()
        draw_player_cards()
        draw_status()

        draw_board_shadow()

        # Existing pieces and moving piece are drawn
        # before the transparent board layer.
        draw_placed_pieces()

        draw_disc(x, y, color)

        screen.blit(
            BOARD_LAYER,
            (BOARD_X, BOARD_Y)
        )

        pygame.display.flip()

        clock.tick(FPS)

        await asyncio.sleep(0)

    animating = False


# =========================================================
# MOVE LOGIC
# =========================================================

async def make_move(col, piece):
    global current_piece
    global game_over
    global winner
    global status_message

    if col not in valid_columns():
        return False

    row = get_next_open_row(board, col)

    if row is None:
        return False

    await animate_drop(col, row, piece)

    drop_piece(board, row, col, piece)

    if check_win(piece):
        game_over = True
        winner = piece

        if game_mode == "pvp":
            status_message = (
                "RED PLAYER WINS!"
                if piece == PLAYER
                else "YELLOW PLAYER WINS!"
            )
        else:
            status_message = (
                "YOU WIN!"
                if piece == PLAYER
                else "AI WINS!"
            )

        return True

    if board_is_full():
        game_over = True
        winner = None
        status_message = "GAME DRAW!"
        return True

    current_piece = AI if piece == PLAYER else PLAYER

    if game_mode == "pvp":
        status_message = (
            "RED PLAYER'S TURN"
            if current_piece == PLAYER
            else "YELLOW PLAYER'S TURN"
        )
    else:
        status_message = (
            "YOUR TURN"
            if current_piece == PLAYER
            else "AI IS THINKING..."
        )

    return True


# =========================================================
# AI TURN
# =========================================================

async def ai_turn():
    global ai_thinking
    global status_message

    if game_mode != "ai":
        return

    if current_piece != AI or game_over:
        return

    ai_thinking = True
    status_message = "AI IS THINKING..."

    draw_background()
    draw_game()
    pygame.display.flip()

    await asyncio.sleep(0.5)

    result = minimax(
        board,
        3,
        -math.inf,
        math.inf,
        True,
        selected_heuristic,
        AI
    )

    col = result[0]

    if col not in valid_columns():
        columns = valid_columns()

        if columns:
            col = columns[len(columns) // 2]
        else:
            ai_thinking = False
            return

    ai_thinking = False

    await make_move(col, AI)


# =========================================================
# INPUT
# =========================================================

async def handle_click(position):
    global selected_heuristic

    if game_mode == "menu":
        if PVP_BUTTON.collidepoint(position):
            start_game("pvp")
            return

        if AI_BUTTON.collidepoint(position):
            start_game("ai")
            return

        for i, rect in enumerate(HEURISTIC_BUTTONS):
            if rect.collidepoint(position):
                selected_heuristic = i + 1
                return

        return

    if MENU_BUTTON.collidepoint(position):
        start_game("menu")
        return

    if RESTART_BUTTON.collidepoint(position):
        mode = game_mode
        start_game(mode)
        return

    if game_over or ai_thinking or animating:
        return

    if game_mode == "ai" and current_piece == AI:
        return

    mouse_x, mouse_y = position

    if not BOARD_RECT.collidepoint((mouse_x, mouse_y)):
        return

    col = (mouse_x - BOARD_X) // CELL

    if col not in valid_columns():
        return

    await make_move(col, current_piece)


# =========================================================
# MAIN LOOP
# =========================================================

async def main():
    global running

    while running:
        clock.tick(FPS)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    await handle_click(event.pos)

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    if game_mode != "menu":
                        start_game("menu")

                elif event.key == pygame.K_r:
                    if game_mode != "menu":
                        start_game(game_mode)

        if game_mode == "ai":
            if current_piece == AI and not game_over:
                if not ai_thinking and not animating:
                    await ai_turn()

        draw_background()

        if game_mode == "menu":
            draw_menu()
        else:
            draw_game()

        pygame.display.flip()

        await asyncio.sleep(0)

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
