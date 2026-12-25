
import asyncio
import math
import pygame

from board import (
    ROWS, COLS, PLAYER, AI,
    create_board,
    get_next_open_row,
    drop_piece
)
from minimax import minimax


# ==========================================
# INITIALIZATION
# ==========================================

pygame.init()

WIDTH = 760
HEIGHT = 760

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Connect Four - Browser Edition")

clock = pygame.time.Clock()

# ==========================================
# COLORS
# ==========================================

BACKGROUND = (12, 18, 35)
PANEL = (24, 34, 58)
BOARD_COLOR = (35, 75, 145)

WHITE = (245, 248, 255)
MUTED = (155, 170, 195)

RED = (255, 75, 95)
BLUE = (65, 155, 255)

EMPTY = (13, 22, 42)
GOLD = (255, 205, 85)

# ==========================================
# FONTS
# ==========================================

title_font = pygame.font.SysFont("arial", 43, bold=True)
button_font = pygame.font.SysFont("arial", 22, bold=True)
status_font = pygame.font.SysFont("arial", 20, bold=True)
small_font = pygame.font.SysFont("arial", 16)

# ==========================================
# BOARD SETTINGS
# ==========================================

CELL = 82

BOARD_X = (WIDTH - COLS * CELL) // 2
BOARD_Y = 220

BOARD_WIDTH = COLS * CELL
BOARD_HEIGHT = ROWS * CELL

# ==========================================
# GAME STATE
# ==========================================

game_mode = "menu"
board = create_board()

current_piece = PLAYER
game_over = False
winner = None
ai_thinking = False

status_message = "Choose your game mode"


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def draw_text(text, font, color, x, y):
    image = font.render(text, True, color)
    rect = image.get_rect(center=(x, y))
    screen.blit(image, rect)


def piece_color(piece):
    return RED if piece == PLAYER else BLUE


def valid_columns():
    return [
        col for col in range(COLS)
        if any(board[row][col] == 0 for row in range(ROWS))
    ]


def check_win(piece):
    # Horizontal
    for row in range(ROWS):
        for col in range(COLS - 3):
            if all(board[row][col + i] == piece for i in range(4)):
                return True

    # Vertical
    for row in range(ROWS - 3):
        for col in range(COLS):
            if all(board[row + i][col] == piece for i in range(4)):
                return True

    # Positive diagonal
    for row in range(3, ROWS):
        for col in range(COLS - 3):
            if all(board[row - i][col + i] == piece for i in range(4)):
                return True

    # Negative diagonal
    for row in range(ROWS - 3):
        for col in range(COLS - 3):
            if all(board[row + i][col + i] == piece for i in range(4)):
                return True

    return False


def start_game(mode):
    global board, game_mode, current_piece
    global game_over, winner, status_message

    board = create_board()
    game_mode = mode

    current_piece = PLAYER
    game_over = False
    winner = None

    if mode == "pvp":
        status_message = "RED PLAYER'S TURN"
    else:
        status_message = "YOUR TURN - RED"


def reset_game():
    start_game(game_mode)


# ==========================================
# DRAWING
# ==========================================

def draw_background():
    screen.fill(BACKGROUND)


def draw_button(text, rect, color):
    pygame.draw.rect(
        screen, color, rect, border_radius=13
    )

    pygame.draw.rect(
        screen, (105, 125, 165), rect,
        width=2, border_radius=13
    )

    draw_text(
        text, button_font, WHITE,
        rect.centerx, rect.centery
    )


def draw_menu():
    draw_background()

    draw_text(
        "CONNECT FOUR",
        title_font, WHITE,
        WIDTH // 2, 155
    )

    draw_text(
        "THE CLASSIC STRATEGY GAME",
        small_font, MUTED,
        WIDTH // 2, 205
    )

    pvp_button = pygame.Rect(180, 310, 400, 75)
    ai_button = pygame.Rect(180, 415, 400, 75)

    draw_button(
        "PLAYER VS PLAYER",
        pvp_button, (35, 95, 180)
    )

    draw_button(
        "HUMAN VS AI",
        ai_button, (105, 65, 165)
    )

    draw_text(
        "RED  vs  BLUE",
        button_font, RED,
        WIDTH // 2, 555
    )

    draw_text(
        "Browser Edition | Powered by Python",
        small_font, MUTED,
        WIDTH // 2, 635
    )

    return pvp_button, ai_button


def draw_board():
    board_rect = pygame.Rect(
        BOARD_X, BOARD_Y,
        BOARD_WIDTH, BOARD_HEIGHT
    )

    pygame.draw.rect(
        screen, BOARD_COLOR,
        board_rect, border_radius=18
    )

    for row in range(ROWS):
        for col in range(COLS):

            x = BOARD_X + col * CELL + CELL // 2

            y = (
                BOARD_Y
                + (ROWS - 1 - row) * CELL
                + CELL // 2
            )

            piece = board[row][col]

            color = (
                EMPTY if piece == 0
                else piece_color(piece)
            )

            pygame.draw.circle(
                screen, (8, 13, 27),
                (x, y + 3), 31
            )

            pygame.draw.circle(
                screen, color,
                (x, y), 29
            )

            if piece != 0:
                pygame.draw.circle(
                    screen, (255, 255, 255),
                    (x - 9, y - 9), 5
                )


def draw_game():
    draw_background()

    draw_text(
        "CONNECT FOUR",
        title_font, WHITE,
        WIDTH // 2, 65
    )

    # Top buttons
    menu_button = pygame.Rect(30, 140, 125, 48)
    reset_button = pygame.Rect(605, 140, 125, 48)

    draw_button("MENU", menu_button, (48, 62, 90))
    draw_button("RESTART", reset_button, (110, 65, 75))

    # Status
    if game_over:
        if winner is None:
            message = "IT'S A DRAW!"
        elif game_mode == "ai" and winner == PLAYER:
            message = "YOU WIN!"
        elif game_mode == "ai":
            message = "AI WINS!"
        elif winner == PLAYER:
            message = "RED PLAYER WINS!"
        else:
            message = "BLUE PLAYER WINS!"

        draw_text(
            message, status_font, GOLD,
            WIDTH // 2, 190
        )

    else:
        if game_mode == "ai" and current_piece == AI:
            message = "AI IS THINKING..."
        elif current_piece == PLAYER:
            message = "RED PLAYER'S TURN"
        else:
            message = "BLUE PLAYER'S TURN"

        draw_text(
            message, status_font, WHITE,
            WIDTH // 2, 190
        )

    # Hover indicator
    mouse_x, mouse_y = pygame.mouse.get_pos()

    if not game_over and not ai_thinking:
        if BOARD_X <= mouse_x < BOARD_X + BOARD_WIDTH:
            col = (mouse_x - BOARD_X) // CELL

            if col in valid_columns():
                pygame.draw.circle(
                    screen, piece_color(current_piece),
                    (BOARD_X + col * CELL + CELL // 2, BOARD_Y - 18),
                    12
                )

    draw_board()

    draw_text(
        "Connect four pieces to win",
        small_font, MUTED,
        WIDTH // 2, 735
    )

    return menu_button, reset_button


# ==========================================
# PIECE ANIMATION
# ==========================================

async def animate_drop(col, row, piece):
    x = BOARD_X + col * CELL + CELL // 2

    target_y = (
        BOARD_Y
        + (ROWS - 1 - row) * CELL
        + CELL // 2
    )

    start_y = BOARD_Y - 35

    for y in range(start_y, target_y + 1, 18):
        draw_game()

        pygame.draw.circle(
            screen, piece_color(piece),
            (x, min(y, target_y)), 29
        )

        pygame.display.flip()

        clock.tick(60)
        await asyncio.sleep(0)

    draw_game()
    pygame.display.flip()


# ==========================================
# MAKE A MOVE
# ==========================================

async def make_move(col, piece):
    global current_piece, game_over
    global winner, status_message

    if col not in valid_columns():
        return

    row = get_next_open_row(board, col)

    await animate_drop(col, row, piece)

    drop_piece(board, row, col, piece)

    if check_win(piece):
        game_over = True
        winner = piece
        return

    if not valid_columns():
        game_over = True
        winner = None
        return

    current_piece = AI if piece == PLAYER else PLAYER

    if game_mode == "pvp":
        status_message = (
            "RED PLAYER'S TURN"
            if current_piece == PLAYER
            else "BLUE PLAYER'S TURN"
        )
    else:
        status_message = (
            "YOUR TURN - RED"
            if current_piece == PLAYER
            else "AI TURN - BLUE"
        )


# ==========================================
# AI TURN
# ==========================================

async def ai_turn():
    global ai_thinking

    if game_over or current_piece != AI:
        return

    ai_thinking = True

    # Allow the browser to update the screen
    draw_game()
    pygame.display.flip()
    await asyncio.sleep(0)

    valid = valid_columns()

    if valid:
        col, score = minimax(
            board,
            3,
            -math.inf,
            math.inf,
            True,
            4,
            AI
        )

        if col not in valid:
            col = valid[0]

        await make_move(col, AI)

    ai_thinking = False


# ==========================================
# MAIN LOOP
# ==========================================

async def main():
    global game_mode, game_over

    running = True

    while running:

        if game_mode == "menu":
            pvp_button, ai_button = draw_menu()

        else:
            menu_button, reset_button = draw_game()

            # AI automatically plays after the human
            if (
                game_mode == "ai"
                and current_piece == AI
                and not game_over
                and not ai_thinking
            ):
                await ai_turn()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if game_mode != "menu":
                        game_mode = "menu"
                    else:
                        running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:

                if event.button != 1:
                    continue

                if game_mode == "menu":

                    if pvp_button.collidepoint(event.pos):
                        start_game("pvp")

                    elif ai_button.collidepoint(event.pos):
                        start_game("ai")

                else:

                    if menu_button.collidepoint(event.pos):
                        game_mode = "menu"

                    elif reset_button.collidepoint(event.pos):
                        reset_game()

                    elif (
                        not game_over
                        and not ai_thinking
                        and BOARD_X <= event.pos[0] < BOARD_X + BOARD_WIDTH
                    ):

                        if game_mode == "pvp" or current_piece == PLAYER:
                            col = (event.pos[0] - BOARD_X) // CELL

                            if col in valid_columns():
                                await make_move(
                                    col, current_piece
                                )

        pygame.display.flip()

        clock.tick(60)
        await asyncio.sleep(0)

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
