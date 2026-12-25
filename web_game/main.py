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

WIDTH = 1050
HEIGHT = 900

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Connect Four - Browser Edition")

clock = pygame.time.Clock()

# ==========================================
# COLORS
# ==========================================

BG = (10, 12, 29)
BG_LIGHT = (19, 22, 48)

PURPLE = (125, 90, 255)
PURPLE_DARK = (55, 40, 115)

CYAN = (75, 225, 255)
CYAN_DARK = (25, 120, 160)

RED = (255, 75, 105)
RED_DARK = (145, 25, 65)

YELLOW = (255, 205, 75)
YELLOW_DARK = (160, 105, 25)

WHITE = (245, 247, 255)
MUTED = (145, 155, 185)

BOARD_COLOR = (30, 34, 75)
BOARD_BORDER = (110, 100, 210)

EMPTY_COLOR = (13, 16, 36)


# ==========================================
# FONTS
# ==========================================

title_font = pygame.font.SysFont("arial", 47, bold=True)
subtitle_font = pygame.font.SysFont("arial", 16)
heading_font = pygame.font.SysFont("arial", 21, bold=True)
status_font = pygame.font.SysFont("arial", 18, bold=True)
normal_font = pygame.font.SysFont("arial", 15)
small_font = pygame.font.SysFont("arial", 13)


# ==========================================
# BOARD SETTINGS
# ==========================================

CELL = 88
RADIUS = 34

BOARD_X = (WIDTH - COLS * CELL) // 2
BOARD_Y = 325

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

def draw_text(text, font, color, x, y, center=True):
    surface = font.render(text, True, color)

    if center:
        rect = surface.get_rect(center=(x, y))
    else:
        rect = surface.get_rect(topleft=(x, y))

    screen.blit(surface, rect)


def draw_glass_panel(rect, border_color, radius=18):
    panel = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)

    pygame.draw.rect(
        panel,
        (30, 32, 70, 210),
        (0, 0, rect[2], rect[3]),
        border_radius=radius,
    )

    pygame.draw.rect(
        panel,
        (*border_color, 180),
        (0, 0, rect[2], rect[3]),
        width=2,
        border_radius=radius,
    )

    screen.blit(panel, (rect[0], rect[1]))


def draw_background():
    screen.fill(BG)

    pygame.draw.circle(screen, (24, 22, 65), (80, 100), 180)
    pygame.draw.circle(screen, (20, 40, 70), (970, 730), 210)

    for x in range(30, WIDTH, 55):
        for y in range(25, HEIGHT, 55):
            pygame.draw.circle(screen, (30, 35, 65), (x, y), 1)


def draw_board_shadow():

    shadow = pygame.Surface(
        (BOARD_WIDTH + 35, BOARD_HEIGHT + 35),
        pygame.SRCALPHA,
    )

    pygame.draw.rect(
        shadow,
        (0, 0, 0, 100),
        (10, 10, BOARD_WIDTH + 15, BOARD_HEIGHT + 15),
        border_radius=28,
    )

    screen.blit(
        shadow,
        (BOARD_X - 10, BOARD_Y - 5),
    )


def create_board_layer():

    layer = pygame.Surface(
        (BOARD_WIDTH, BOARD_HEIGHT),
        pygame.SRCALPHA,
    )

    pygame.draw.rect(
        layer,
        BOARD_COLOR,
        (0, 0, BOARD_WIDTH, BOARD_HEIGHT),
        border_radius=22,
    )

    for row in range(ROWS):
        for col in range(COLS):

            x = col * CELL + CELL // 2
            y = row * CELL + CELL // 2

            pygame.draw.circle(
                layer,
                (0, 0, 0, 0),
                (x, y),
                RADIUS + 3,
            )

    pygame.draw.rect(
        layer,
        BOARD_BORDER,
        (0, 0, BOARD_WIDTH, BOARD_HEIGHT),
        width=4,
        border_radius=22,
    )

    return layer


BOARD_LAYER = create_board_layer()


def draw_empty_holes():

    for row in range(ROWS):
        for col in range(COLS):

            x = BOARD_X + col * CELL + CELL // 2
            y = BOARD_Y + row * CELL + CELL // 2

            pygame.draw.circle(
                screen,
                EMPTY_COLOR,
                (x, y),
                RADIUS,
            )

            pygame.draw.circle(
                screen,
                (35, 40, 75),
                (x, y),
                RADIUS,
                width=2,
            )


def draw_disc(x, y, piece, radius=RADIUS):

    if piece == PLAYER:
        main_color = RED
        dark_color = RED_DARK

    else:
        main_color = YELLOW
        dark_color = YELLOW_DARK

    pygame.draw.circle(
        screen,
        (5, 5, 15),
        (x + 3, y + 5),
        radius,
    )

    pygame.draw.circle(
        screen,
        dark_color,
        (x, y),
        radius,
    )

    pygame.draw.circle(
        screen,
        main_color,
        (x, y - 2),
        radius - 3,
    )

    pygame.draw.circle(
        screen,
        (255, 255, 255),
        (x - 10, y - 12),
        7,
    )

    pygame.draw.circle(
        screen,
        (255, 255, 255),
        (x - 10, y - 12),
        7,
        width=2,
    )


def draw_placed_pieces(board):

    for row in range(ROWS):
        for col in range(COLS):

            piece = board[row][col]

            if piece == 0:
                continue

            x = BOARD_X + col * CELL + CELL // 2
            y = BOARD_Y + row * CELL + CELL // 2

            draw_disc(x, y, piece)


BOARD_LAYER = create_board_layer()


def draw_result_overlay(message):

    overlay = pygame.Surface(
        (BOARD_WIDTH, BOARD_HEIGHT),
        pygame.SRCALPHA,
    )

    overlay.fill((5, 7, 20, 190))

    screen.blit(
        overlay,
        (BOARD_X, BOARD_Y),
    )

    card_width = 480
    card_height = 180

    card_x = (WIDTH - card_width) // 2
    card_y = BOARD_Y + (BOARD_HEIGHT - card_height) // 2

    card = pygame.Surface(
        (card_width, card_height),
        pygame.SRCALPHA,
    )

    pygame.draw.rect(
        card,
        (35, 30, 75, 245),
        (0, 0, card_width, card_height),
        border_radius=25,
    )

    pygame.draw.rect(
        card,
        (*CYAN, 220),
        (0, 0, card_width, card_height),
        width=2,
        border_radius=25,
    )

    screen.blit(card, (card_x, card_y))

    if "PLAYER 1 WINS" in message:
        result_color, heading = RED, "PLAYER 1 WINS!"

    elif "PLAYER 2 WINS" in message:
        result_color, heading = YELLOW, "PLAYER 2 WINS!"

    elif "YOU WIN" in message:

        result_color = RED
        heading = "YOU WIN!"

    elif "AI WINS" in message:

        result_color = YELLOW
        heading = "AI WINS!"

    else:

        result_color = CYAN
        heading = "IT'S A TIE!"

    draw_text(
        heading,
        title_font,
        result_color,
        WIDTH // 2,
        card_y + 55,
    )

    draw_text(
        "CLICK RESTART TO PLAY AGAIN",
        heading_font,
        WHITE,
        WIDTH // 2,
        card_y + 115,
    )

    draw_text(
        "ESC FOR MENU",
        small_font,
        MUTED,
        WIDTH // 2,
        card_y + 148,
    )


def draw_button(text, rect, color):
    if rect.collidepoint(pygame.mouse.get_pos()):
        color = tuple(min(c + 25, 255) for c in color)
    pygame.draw.rect(screen, (4, 6, 18), rect.move(0, 6), border_radius=16)
    pygame.draw.rect(screen, color, rect, border_radius=16)
    draw_text(text, heading_font, WHITE, *rect.center)


def draw_header():
    draw_text("CONNECT FOUR", title_font, WHITE, WIDTH // 2, 65)
    subtitle = ("HUMAN  VS  ARTIFICIAL INTELLIGENCE" if game_mode == "ai"
                else "ARCADE EDITION  |  PLAYER VS PLAYER")
    draw_text(subtitle, subtitle_font, CYAN, WIDTH // 2, 112)
    if game_mode == "ai":
        draw_text("AI STRATEGY: H2  |  MINIMAX DEPTH: 3",
                  small_font, MUTED, WIDTH // 2, 143)


def draw_player_cards():
    ai = game_mode == "ai"
    cards = [
        (115, PLAYER, RED, "HUMAN PLAYER" if ai else "PLAYER 1"),
        (585, AI, YELLOW, "AI OPPONENT" if ai else "PLAYER 2"),
    ]
    for x, piece, color, name in cards:
        active = current_piece == piece and not game_over
        draw_glass_panel((x, 175, 350, 82), color if active else PURPLE_DARK)
        pygame.draw.circle(screen, color, (x + 40, 216), 17)
        draw_text(name, heading_font, WHITE, x + 80, 196, center=False)
        label = "PLAYER 1" if piece == PLAYER else "PLAYER 2"
        if active:
            label = "THINKING..." if ai and piece == AI else "YOUR TURN"
        draw_text(label, small_font, color if active else MUTED,
                  x + 80, 226, center=False)


def draw_menu():
    draw_background()
    draw_text("CONNECT FOUR", title_font, WHITE, WIDTH // 2, 190)
    draw_text("CHOOSE YOUR GAME MODE", subtitle_font, CYAN, WIDTH // 2, 250)
    pvp_button = pygame.Rect(325, 360, 400, 70)
    ai_button = pygame.Rect(325, 460, 400, 70)
    draw_button("2 PLAYERS", pvp_button, (190, 60, 90))
    draw_button("1 PLAYER  |  VS AI", ai_button, (35, 140, 110))
    return pvp_button, ai_button


def result_text():
    if winner is None:
        return "DRAW!"
    if game_mode == "ai":
        return "YOU WIN!" if winner == PLAYER else "AI WINS!"
    return f"PLAYER {1 if winner == PLAYER else 2} WINS!"


def draw_game(falling_disc=None):
    draw_background()
    draw_header()
    draw_player_cards()

    menu_button = pygame.Rect(60, 270, 140, 42)
    reset_button = pygame.Rect(850, 270, 140, 42)
    draw_button("MENU", menu_button, (55, 60, 95))
    draw_button("RESTART", reset_button, (110, 55, 80))

    draw_glass_panel((250, 270, 550, 42), CYAN_DARK, radius=14)
    draw_text(result_text() if game_over else status_message,
              status_font, WHITE, WIDTH // 2, 291)

    draw_board_shadow()
    draw_empty_holes()
    draw_placed_pieces(board)

    if falling_disc is not None:
        draw_disc(*falling_disc)
    elif not game_over:
        mouse_x = pygame.mouse.get_pos()[0]
        col = (mouse_x - BOARD_X) // CELL
        if col in valid_columns():
            draw_disc(BOARD_X + col * CELL + CELL // 2, BOARD_Y - 28,
                      current_piece, radius=25)

    screen.blit(BOARD_LAYER, (BOARD_X, BOARD_Y))
    draw_text("CLICK A COLUMN TO DROP YOUR DISC",
              small_font, MUTED, WIDTH // 2, 875)

    if game_over:
        draw_result_overlay(result_text())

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

    start_y = BOARD_Y - CELL

    for y in range(start_y, target_y + 24, 24):

        draw_game(falling_disc=(x, min(y, target_y), piece))

        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)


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
            2,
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