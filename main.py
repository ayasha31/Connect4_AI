
import pygame

from board import (
    ROWS, COLS, PLAYER, AI,
    create_board, get_valid_locations,
    get_next_open_row, drop_piece, winning_move
)


# =========================================================
# INITIAL SETTINGS
# =========================================================

pygame.init()

WIDTH = 1050
HEIGHT = 900

CELL = 88
RADIUS = 34

BOARD_WIDTH = COLS * CELL
BOARD_HEIGHT = ROWS * CELL

BOARD_X = (WIDTH - BOARD_WIDTH) // 2
BOARD_Y = 325

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Connect Four | Player vs Player")

clock = pygame.time.Clock()


# =========================================================
# COLORS
# =========================================================

BG = (10, 12, 29)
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


# =========================================================
# FONTS
# =========================================================

title_font = pygame.font.SysFont("arial", 47, bold=True)
subtitle_font = pygame.font.SysFont("arial", 16)
heading_font = pygame.font.SysFont("arial", 21, bold=True)
status_font = pygame.font.SysFont("arial", 18, bold=True)
normal_font = pygame.font.SysFont("arial", 15)
small_font = pygame.font.SysFont("arial", 13)


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def draw_text(text, font, color, x, y, center=True):

    surface = font.render(text, True, color)

    if center:
        rect = surface.get_rect(center=(x, y))
    else:
        rect = surface.get_rect(topleft=(x, y))

    screen.blit(surface, rect)


def draw_glass_panel(rect, border_color, radius=18):

    panel = pygame.Surface(
        (rect[2], rect[3]),
        pygame.SRCALPHA
    )

    pygame.draw.rect(
        panel,
        (30, 32, 70, 210),
        (0, 0, rect[2], rect[3]),
        border_radius=radius
    )

    pygame.draw.rect(
        panel,
        (*border_color, 180),
        (0, 0, rect[2], rect[3]),
        width=2,
        border_radius=radius
    )

    screen.blit(panel, (rect[0], rect[1]))


# =========================================================
# BACKGROUND
# =========================================================

def draw_background():

    screen.fill(BG)

    pygame.draw.circle(
        screen,
        (24, 22, 65),
        (80, 100),
        180
    )

    pygame.draw.circle(
        screen,
        (20, 40, 70),
        (970, 730),
        210
    )

    for x in range(30, WIDTH, 55):
        for y in range(25, HEIGHT, 55):

            pygame.draw.circle(
                screen,
                (30, 35, 65),
                (x, y),
                1
            )


# =========================================================
# HEADER
# =========================================================

def draw_header():

    draw_text(
        "CONNECT FOUR",
        title_font,
        WHITE,
        WIDTH // 2,
        65
    )

    draw_text(
        "ARCADE EDITION  |  PLAYER VS PLAYER",
        subtitle_font,
        CYAN,
        WIDTH // 2,
        112
    )

    draw_text(
        "TWO PLAYERS  •  ONE BOARD  •  FOUR IN A ROW",
        small_font,
        MUTED,
        WIDTH // 2,
        143
    )


# =========================================================
# PLAYER CARDS
# =========================================================

def draw_player_cards(turn, game_over):

    player1_active = turn == PLAYER and not game_over
    player2_active = turn == AI and not game_over

    # Player 1
    draw_glass_panel(
        (115, 175, 350, 82),
        RED if player1_active else PURPLE_DARK
    )

    pygame.draw.circle(
        screen,
        RED,
        (155, 216),
        17
    )

    draw_text(
        "PLAYER 1",
        heading_font,
        WHITE,
        195,
        205,
        center=False
    )

    draw_text(
        "YOUR TURN" if player1_active else "RED PLAYER",
        small_font,
        RED if player1_active else MUTED,
        195,
        231,
        center=False
    )

    # Player 2
    draw_glass_panel(
        (585, 175, 350, 82),
        YELLOW if player2_active else PURPLE_DARK
    )

    pygame.draw.circle(
        screen,
        YELLOW,
        (625, 216),
        17
    )

    draw_text(
        "PLAYER 2",
        heading_font,
        WHITE,
        665,
        205,
        center=False
    )

    draw_text(
        "YOUR TURN" if player2_active else "YELLOW PLAYER",
        small_font,
        YELLOW if player2_active else MUTED,
        665,
        231,
        center=False
    )


# =========================================================
# STATUS PANEL
# =========================================================

def draw_status(message):

    draw_glass_panel(
        (250, 270, 550, 42),
        CYAN_DARK,
        radius=14
    )

    draw_text(
        message,
        status_font,
        WHITE,
        WIDTH // 2,
        291
    )


# =========================================================
# DISC DRAWING
# =========================================================

def draw_disc(x, y, piece, radius=RADIUS):

    if piece == PLAYER:
        main_color = RED
        dark_color = RED_DARK
    else:
        main_color = YELLOW
        dark_color = YELLOW_DARK

    # Shadow
    pygame.draw.circle(
        screen,
        (5, 5, 15),
        (x + 3, y + 5),
        radius
    )

    # Main disc
    pygame.draw.circle(
        screen,
        dark_color,
        (x, y),
        radius
    )

    pygame.draw.circle(
        screen,
        main_color,
        (x, y - 2),
        radius - 3
    )

    # Highlight
    pygame.draw.circle(
        screen,
        (255, 255, 255),
        (x - 10, y - 12),
        7
    )


# =========================================================
# BOARD SHADOW
# =========================================================

def draw_board_shadow():

    shadow = pygame.Surface(
        (BOARD_WIDTH + 35, BOARD_HEIGHT + 35),
        pygame.SRCALPHA
    )

    pygame.draw.rect(
        shadow,
        (0, 0, 0, 100),
        (10, 10, BOARD_WIDTH + 15, BOARD_HEIGHT + 15),
        border_radius=28
    )

    screen.blit(
        shadow,
        (BOARD_X - 10, BOARD_Y - 5)
    )


# =========================================================
# TRANSPARENT BOARD LAYER
# =========================================================

def create_board_layer():

    layer = pygame.Surface(
        (BOARD_WIDTH, BOARD_HEIGHT),
        pygame.SRCALPHA
    )

    pygame.draw.rect(
        layer,
        BOARD_COLOR,
        (0, 0, BOARD_WIDTH, BOARD_HEIGHT),
        border_radius=22
    )

    # Transparent holes
    for row in range(ROWS):
        for col in range(COLS):

            x = col * CELL + CELL // 2
            y = row * CELL + CELL // 2

            pygame.draw.circle(
                layer,
                (0, 0, 0, 0),
                (x, y),
                RADIUS + 3
            )

    pygame.draw.rect(
        layer,
        BOARD_BORDER,
        (0, 0, BOARD_WIDTH, BOARD_HEIGHT),
        width=4,
        border_radius=22
    )

    return layer


BOARD_LAYER = create_board_layer()


# =========================================================
# EMPTY HOLES
# =========================================================

def draw_empty_holes():

    for row in range(ROWS):
        for col in range(COLS):

            x = BOARD_X + col * CELL + CELL // 2
            y = BOARD_Y + row * CELL + CELL // 2

            pygame.draw.circle(
                screen,
                EMPTY_COLOR,
                (x, y),
                RADIUS
            )

            pygame.draw.circle(
                screen,
                (35, 40, 75),
                (x, y),
                RADIUS,
                width=2
            )


# =========================================================
# PLACED PIECES
# =========================================================

def draw_placed_pieces(board):

    for row in range(ROWS):
        for col in range(COLS):

            piece = board[row][col]

            if piece == 0:
                continue

            x = BOARD_X + col * CELL + CELL // 2
            y = BOARD_Y + row * CELL + CELL // 2

            draw_disc(x, y, piece)


# =========================================================
# HOVER PREVIEW
# =========================================================

def draw_hover(board, hover_col, turn):

    if hover_col is None:
        return

    if hover_col not in get_valid_locations(board):
        return

    x = BOARD_X + hover_col * CELL + CELL // 2
    y = BOARD_Y - 28

    draw_disc(x, y, turn, radius=25)


# =========================================================
# RESULT OVERLAY
# =========================================================

def draw_result_overlay(message):

    overlay = pygame.Surface(
        (BOARD_WIDTH, BOARD_HEIGHT),
        pygame.SRCALPHA
    )

    overlay.fill((5, 7, 20, 190))

    screen.blit(
        overlay,
        (BOARD_X, BOARD_Y)
    )

    card_width = 480
    card_height = 180

    card_x = (WIDTH - card_width) // 2
    card_y = BOARD_Y + (BOARD_HEIGHT - card_height) // 2

    card = pygame.Surface(
        (card_width, card_height),
        pygame.SRCALPHA
    )

    pygame.draw.rect(
        card,
        (35, 30, 75, 245),
        (0, 0, card_width, card_height),
        border_radius=25
    )

    pygame.draw.rect(
        card,
        (*CYAN, 220),
        (0, 0, card_width, card_height),
        width=2,
        border_radius=25
    )

    screen.blit(card, (card_x, card_y))

    if "PLAYER 1 WINS" in message:

        heading = "PLAYER 1 WINS!"
        result_color = RED

    elif "PLAYER 2 WINS" in message:

        heading = "PLAYER 2 WINS!"
        result_color = YELLOW

    else:

        heading = "IT'S A TIE!"
        result_color = CYAN

    draw_text(
        heading,
        title_font,
        result_color,
        WIDTH // 2,
        card_y + 55
    )

    draw_text(
        "PRESS R TO PLAY AGAIN",
        heading_font,
        WHITE,
        WIDTH // 2,
        card_y + 115
    )

    draw_text(
        "ESC TO EXIT",
        small_font,
        MUTED,
        WIDTH // 2,
        card_y + 148
    )


# =========================================================
# DRAW GAME
# =========================================================

def draw_board(
    board,
    message,
    turn,
    hover_col=None,
    falling_disc=None,
    game_over=False
):

    draw_background()
    draw_header()
    draw_player_cards(turn, game_over)
    draw_status(message)

    draw_board_shadow()
    draw_empty_holes()

    # Pieces behind transparent board holes
    draw_placed_pieces(board)

    if falling_disc is not None:

        x, y, piece = falling_disc
        draw_disc(x, y, piece)

    # Hover preview
    if not game_over:
        draw_hover(board, hover_col, turn)

    # Board goes in front of the discs
    screen.blit(
        BOARD_LAYER,
        (BOARD_X, BOARD_Y)
    )

    # Footer
    draw_text(
        "CLICK A COLUMN TO DROP YOUR DISC",
        small_font,
        MUTED,
        WIDTH // 2,
        875
    )

    draw_text(
        "R  RESTART",
        small_font,
        CYAN,
        130,
        875
    )

    draw_text(
        "ESC  EXIT",
        small_font,
        RED,
        WIDTH - 130,
        875
    )

    # Result must be drawn last
    if game_over:
        draw_result_overlay(message)

    pygame.display.flip()


# =========================================================
# SMOOTH DISC ANIMATION
# =========================================================

def animate_drop(board, col, piece):

    row = get_next_open_row(board, col)

    if row is None:
        return "success"

    x = BOARD_X + col * CELL + CELL // 2

    target_y = BOARD_Y + row * CELL + CELL // 2
    start_y = BOARD_Y - CELL

    distance = target_y - start_y
    duration = 350

    start_time = pygame.time.get_ticks()

    while True:

        current_time = pygame.time.get_ticks()

        progress = min(
            (current_time - start_time) / duration,
            1
        )

        # Smooth falling movement
        eased = 1 - (1 - progress) ** 3

        y = start_y + distance * eased

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return "quit"

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    return "quit"

        draw_board(
            board,
            "DROPPING DISC...",
            piece,
            falling_disc=(x, int(y), piece)
        )

        clock.tick(60)

        if progress >= 1:
            break

    return "success"


# =========================================================
# RESTART
# =========================================================

def restart_game():

    return (
        create_board(),
        PLAYER,
        "PLAYER 1'S TURN",
        False
    )


# =========================================================
# MAIN GAME LOOP
# =========================================================

board, turn, message, game_over = restart_game()

running = True

while running:

    clock.tick(60)

    mouse_x, mouse_y = pygame.mouse.get_pos()

    hover_col = None

    if (
        BOARD_X <= mouse_x < BOARD_X + BOARD_WIDTH
        and BOARD_Y <= mouse_y < BOARD_Y + BOARD_HEIGHT
    ):

        hover_col = (mouse_x - BOARD_X) // CELL

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:

                running = False

            elif event.key == pygame.K_r:

                board, turn, message, game_over = restart_game()

        elif (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and not game_over
        ):

            if (
                BOARD_X <= event.pos[0] < BOARD_X + BOARD_WIDTH
                and BOARD_Y <= event.pos[1] < BOARD_Y + BOARD_HEIGHT
            ):

                col = (event.pos[0] - BOARD_X) // CELL

                if col in get_valid_locations(board):

                    result = animate_drop(
                        board,
                        col,
                        turn
                    )

                    if result == "quit":

                        running = False
                        break

                    row = get_next_open_row(board, col)

                    drop_piece(
                        board,
                        row,
                        col,
                        turn
                    )

                    # Check winner
                    if winning_move(board, turn):

                        if turn == PLAYER:
                            message = "PLAYER 1 WINS! PRESS R"
                        else:
                            message = "PLAYER 2 WINS! PRESS R"

                        game_over = True

                    # Check draw
                    elif not get_valid_locations(board):

                        message = "DRAW! PRESS R TO RESTART"
                        game_over = True

                    # Switch player
                    else:

                        turn = AI if turn == PLAYER else PLAYER

                        if turn == PLAYER:
                            message = "PLAYER 1'S TURN"
                        else:
                            message = "PLAYER 2'S TURN"

    if not running:
        break

    draw_board(
        board,
        message,
        turn,
        hover_col if not game_over else None,
        game_over=game_over
    )


# =========================================================
# CLOSE GAME
# =========================================================

pygame.quit()

print("Player vs Player game closed.")
