
import math
import pygame
import sys

from board import (
    ROWS,
    COLS,
    PLAYER,
    AI,
    create_board,
    get_valid_locations,
    get_next_open_row,
    drop_piece,
    winning_move,
)

from minimax import minimax


# =========================================================
# INITIAL SETTINGS
# =========================================================

HEURISTIC_ID = 1

pygame.init()

WIDTH = 1050
HEIGHT = 900

CELL = 88
RADIUS = 34

BOARD_WIDTH = COLS * CELL
BOARD_HEIGHT = ROWS * CELL

BOARD_X = (WIDTH - BOARD_WIDTH) // 2
BOARD_Y = 325

DEPTH = 3
AI_DELAY = 850

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Connect Four | Human vs AI")

clock = pygame.time.Clock()


# =========================================================
# COLORS
# =========================================================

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


# =========================================================
# BACKGROUND
# =========================================================

def draw_background():
    screen.fill(BG)

    pygame.draw.circle(screen, (24, 22, 65), (80, 100), 180)
    pygame.draw.circle(screen, (20, 40, 70), (970, 730), 210)

    for x in range(30, WIDTH, 55):
        for y in range(25, HEIGHT, 55):
            pygame.draw.circle(screen, (30, 35, 65), (x, y), 1)


# =========================================================
# GRAPHICAL HEURISTIC SELECTION PAGE
# =========================================================

def choose_heuristic():

    options = [
        (1, "H1 - BASIC PATTERN",
         "Evaluates groups of connected pieces.", (75, 125, 230)),

        (2, "H2 - CENTER PREFERENCE",
         "Gives more importance to the center.", (25, 155, 190)),

        (3, "H3 - THREAT-BASED",
         "Focuses on winning and blocking threats.", (190, 75, 115)),

        (4, "H4 - STRATEGIC COMBINED",
         "Combines multiple evaluation strategies.", (125, 90, 220)),
    ]

    card_w, card_h = 370, 145

    positions = [
        pygame.Rect(125, 300, card_w, card_h),
        pygame.Rect(555, 300, card_w, card_h),
        pygame.Rect(125, 485, card_w, card_h),
        pygame.Rect(555, 485, card_w, card_h),
    ]

    back_button = pygame.Rect(425, 690, 200, 55)

    while True:

        draw_background()

        draw_text(
            "CHOOSE YOUR AI STRATEGY",
            title_font,
            WHITE,
            WIDTH // 2,
            105,
        )

        draw_text(
            "Select how your AI opponent will think",
            subtitle_font,
            CYAN,
            WIDTH // 2,
            155,
        )

        mouse_pos = pygame.mouse.get_pos()

        for (number, heading, description, color), rect in zip(
            options, positions
        ):

            hovered = rect.collidepoint(mouse_pos)

            panel_color = (
                tuple(min(channel + 18, 255) for channel in color)
                if hovered else color
            )

            pygame.draw.rect(
                screen,
                (4, 6, 18),
                rect.move(0, 7),
                border_radius=20,
            )

            pygame.draw.rect(
                screen,
                (27, 31, 65),
                rect,
                border_radius=20,
            )

            pygame.draw.rect(
                screen,
                panel_color,
                rect,
                width=2,
                border_radius=20,
            )

            number_circle = (rect.x + 55, rect.y + 53)

            pygame.draw.circle(
                screen,
                panel_color,
                number_circle,
                27,
            )

            draw_text(
                str(number),
                heading_font,
                WHITE,
                *number_circle,
            )

            draw_text(
                heading,
                heading_font,
                WHITE,
                rect.x + 215,
                rect.y + 48,
            )

            draw_text(
                description,
                small_font,
                MUTED,
                rect.x + 215,
                rect.y + 82,
            )

            draw_text(
                "CLICK TO SELECT",
                small_font,
                CYAN,
                rect.centerx,
                rect.bottom - 22,
            )

        # Back button
        back_hover = back_button.collidepoint(mouse_pos)

        back_color = (
            (85, 90, 125) if back_hover else (55, 60, 95)
        )

        pygame.draw.rect(
            screen,
            back_color,
            back_button,
            border_radius=15,
        )

        draw_text(
            "BACK",
            heading_font,
            WHITE,
            back_button.centerx,
            back_button.centery,
        )

        draw_text(
            "H1  •  H2  •  H3  •  H4",
            small_font,
            MUTED,
            WIDTH // 2,
            785,
        )

        pygame.display.flip()
        clock.tick(60)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return None

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    return None

                if pygame.K_1 <= event.key <= pygame.K_4:
                    return event.key - pygame.K_0

            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    for (number, _, _, _), rect in zip(
                        options, positions
                    ):

                        if rect.collidepoint(event.pos):
                            return number

                    if back_button.collidepoint(event.pos):
                        return None


# =========================================================
# HEADER
# =========================================================

def draw_header():

    draw_text(
        "CONNECT FOUR",
        title_font,
        WHITE,
        WIDTH // 2,
        65,
    )

    draw_text(
        "HUMAN  VS  ARTIFICIAL INTELLIGENCE",
        subtitle_font,
        CYAN,
        WIDTH // 2,
        112,
    )

    draw_text(
        f"AI STRATEGY: H{HEURISTIC_ID}  |  MINIMAX DEPTH: {DEPTH}",
        small_font,
        MUTED,
        WIDTH // 2,
        143,
    )


# =========================================================
# PLAYER INFORMATION
# =========================================================

def draw_player_cards(turn, game_over):

    human_active = turn == PLAYER and not game_over
    ai_active = turn == AI and not game_over

    # Human card
    human_border = RED if human_active else PURPLE_DARK

    draw_glass_panel(
        (115, 175, 350, 82),
        human_border,
    )

    pygame.draw.circle(screen, RED, (155, 216), 17)

    draw_text(
        "HUMAN PLAYER",
        heading_font,
        WHITE,
        195,
        205,
        center=False,
    )

    draw_text(
        "YOUR TURN" if human_active else "PLAYER 1",
        small_font,
        RED if human_active else MUTED,
        195,
        231,
        center=False,
    )

    # AI card
    ai_border = YELLOW if ai_active else PURPLE_DARK

    draw_glass_panel(
        (585, 175, 350, 82),
        ai_border,
    )

    pygame.draw.circle(screen, YELLOW, (625, 216), 17)

    draw_text(
        "AI OPPONENT",
        heading_font,
        WHITE,
        665,
        205,
        center=False,
    )

    draw_text(
        "THINKING..." if ai_active else "PLAYER 2",
        small_font,
        YELLOW if ai_active else MUTED,
        665,
        231,
        center=False,
    )


# =========================================================
# STATUS MESSAGE
# =========================================================

def draw_status(message):

    draw_glass_panel(
        (250, 270, 550, 42),
        CYAN_DARK,
        radius=14,
    )

    draw_text(
        message,
        status_font,
        WHITE,
        WIDTH // 2,
        291,
    )


# =========================================================
# BOARD SHADOW
# =========================================================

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


# =========================================================
# BOARD LAYER
# Transparent holes allow discs to appear behind the board.
# =========================================================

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


# =========================================================
# DRAW EMPTY HOLES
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
                RADIUS,
            )

            pygame.draw.circle(
                screen,
                (35, 40, 75),
                (x, y),
                RADIUS,
                width=2,
            )


# =========================================================
# DRAW DISC
# =========================================================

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


# =========================================================
# DRAW PLACED PIECES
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

def draw_hover(board, mouse_x):

    col = (pygame.mouse.get_pos()[0] - BOARD_X) // CELL

    if 0 <= col < COLS:

        if col in get_valid_locations(board):

            x = BOARD_X + col * CELL + CELL // 2
            y = BOARD_Y - 28

            draw_disc(x, y, PLAYER, radius=25)


# =========================================================
# DRAW GAME
# =========================================================

def draw_game(
    board,
    message,
    turn,
    hover_col=None,
    falling_disc=None,
    game_over=False,
):

    draw_background()
    draw_header()
    draw_player_cards(turn, game_over)
    draw_status(message)

    draw_board_shadow()
    draw_empty_holes()

    # Draw pieces before the board layer.
    draw_placed_pieces(board)

    # Falling disc
    if falling_disc is not None:

        x, y, piece = falling_disc
        draw_disc(x, y, piece)

    # Hover preview
    if hover_col is not None and not game_over:

        if 0 <= hover_col < COLS:

            x = BOARD_X + hover_col * CELL + CELL // 2
            y = BOARD_Y - 28

            draw_disc(x, y, PLAYER, radius=25)

    # Board layer on top
    screen.blit(
        BOARD_LAYER,
        (BOARD_X, BOARD_Y),
    )

    # Footer
    draw_text(
        "CLICK A COLUMN TO DROP YOUR DISC",
        small_font,
        MUTED,
        WIDTH // 2,
        875,
    )

    draw_text(
        "R  RESTART",
        small_font,
        CYAN,
        130,
        875,
    )

    draw_text(
        "ESC  EXIT",
        small_font,
        RED,
        WIDTH - 130,
        875,
    )

    if game_over:
        draw_result_overlay(message)

    pygame.display.flip()


# =========================================================
# RESULT OVERLAY
# =========================================================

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

    if "YOU WIN" in message:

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
        "PRESS R TO PLAY AGAIN",
        heading_font,
        WHITE,
        WIDTH // 2,
        card_y + 115,
    )

    draw_text(
        "ESC TO EXIT",
        small_font,
        MUTED,
        WIDTH // 2,
        card_y + 148,
    )


# =========================================================
# DISC DROP ANIMATION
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
            1,
        )

        eased = 1 - (1 - progress) ** 3

        y = start_y + distance * eased

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                return "quit"

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    return "quit"

        draw_game(
            board,
            "DROPPING DISC...",
            piece,
            falling_disc=(x, int(y), piece),
        )

        clock.tick(60)

        if progress >= 1:
            break

    return "success"


# =========================================================
# RESTART GAME
# =========================================================

def restart_game():

    return (
        create_board(),
        PLAYER,
        "YOUR TURN - CHOOSE A COLUMN",
        False,
        0,
    )


# =========================================================
# MAIN GAME LOOP
# =========================================================

def main():

    board, turn, message, game_over, ai_start_time = restart_game()

    running = True

    while running:

        clock.tick(60)

        mouse_x, mouse_y = pygame.mouse.get_pos()

        hover_col = None

        if (
            turn == PLAYER
            and not game_over
            and BOARD_X <= mouse_x < BOARD_X + BOARD_WIDTH
            and BOARD_Y <= mouse_y < BOARD_Y + BOARD_HEIGHT
        ):

            hover_col = (mouse_x - BOARD_X) // CELL

        # ---------------------------------------------
        # EVENTS
        # ---------------------------------------------

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    running = False

                if event.key == pygame.K_r:

                    board, turn, message, game_over, ai_start_time = (
                        restart_game()
                    )

            if (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and turn == PLAYER
                and not game_over
            ):

                mouse_x, mouse_y = event.pos

                if (
                    BOARD_X <= mouse_x < BOARD_X + BOARD_WIDTH
                    and BOARD_Y <= mouse_y < BOARD_Y + BOARD_HEIGHT
                ):

                    col = (mouse_x - BOARD_X) // CELL

                    if col in get_valid_locations(board):

                        result = animate_drop(
                            board,
                            col,
                            PLAYER,
                        )

                        if result == "quit":

                            running = False
                            break

                        row = get_next_open_row(board, col)

                        drop_piece(
                            board,
                            row,
                            col,
                            PLAYER,
                        )

                        # Check human win
                        if winning_move(board, PLAYER):

                            message = "YOU WIN! PRESS R TO PLAY AGAIN"
                            game_over = True

                        # Check tie
                        elif len(get_valid_locations(board)) == 0:

                            message = "DRAW! PRESS R TO PLAY AGAIN"
                            game_over = True

                        else:

                            turn = AI
                            message = "AI IS THINKING..."
                            ai_start_time = pygame.time.get_ticks()

        if not running:
            break

        # ---------------------------------------------
        # AI TURN
        # ---------------------------------------------

        if turn == AI and not game_over:

            current_time = pygame.time.get_ticks()

            if current_time - ai_start_time >= AI_DELAY:

                valid_locations = get_valid_locations(board)

                if valid_locations:

                    col, score = minimax(
                        board,
                        DEPTH,
                        -math.inf,
                        math.inf,
                        True,
                        HEURISTIC_ID,
                        AI,
                    )

                    # Fallback if Minimax returns invalid column
                    if col not in valid_locations:
                        col = valid_locations[0]

                    result = animate_drop(
                        board,
                        col,
                        AI,
                    )

                    if result == "quit":

                        running = False
                        break

                    row = get_next_open_row(board, col)

                    drop_piece(
                        board,
                        row,
                        col,
                        AI,
                    )

                    # Check AI win
                    if winning_move(board, AI):

                        message = "AI WINS! PRESS R TO PLAY AGAIN"
                        game_over = True

                    # Check tie
                    elif len(get_valid_locations(board)) == 0:

                        message = "DRAW! PRESS R TO PLAY AGAIN"
                        game_over = True

                    else:

                        turn = PLAYER
                        message = "YOUR TURN - CHOOSE A COLUMN"

        # ---------------------------------------------
        # DRAW
        # ---------------------------------------------

        draw_game(
            board,
            message,
            turn,
            hover_col if turn == PLAYER and not game_over else None,
            game_over=game_over,
        )

    pygame.quit()


# =========================================================
# RUN
# =========================================================

if __name__ == "__main__":

    # Direct launch from menu.py with a heuristic argument.
    # Example: python human_vs_ai.py 4 starts H4 immediately.

    if len(sys.argv) > 1:

        try:

            selected_heuristic = int(sys.argv[1])

            if selected_heuristic not in (1, 2, 3, 4):
                raise ValueError("Heuristic must be between 1 and 4.")

            HEURISTIC_ID = selected_heuristic

            main()

        except ValueError as error:

            print("Invalid AI strategy:", error)

    else:

        # Direct launch without an argument opens the
        # graphical H1-H4 selection screen.

        selected_heuristic = choose_heuristic()

        if selected_heuristic is not None:

            HEURISTIC_ID = selected_heuristic
            main()

    pygame.quit()
