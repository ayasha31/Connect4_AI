
import pygame

from board import (
    ROWS, COLS, PLAYER, AI,
    create_board, get_valid_locations,
    get_next_open_row, drop_piece, winning_move
)

pygame.init()

# -------------------------------
# WINDOW SETTINGS
# -------------------------------

WIDTH = 760
HEIGHT = 730
CELL = 82

BOARD_WIDTH = COLS * CELL
BOARD_HEIGHT = ROWS * CELL

BOARD_X = (WIDTH - BOARD_WIDTH) // 2
BOARD_Y = 165

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Connect Four | Player vs Player")

clock = pygame.time.Clock()

title_font = pygame.font.SysFont("Segoe UI", 38, bold=True)
subtitle_font = pygame.font.SysFont("Segoe UI", 16)
status_font = pygame.font.SysFont("Segoe UI", 21, bold=True)
small_font = pygame.font.SysFont("Segoe UI", 15)

# -------------------------------
# COLORS
# -------------------------------

BACKGROUND = (13, 18, 38)
PANEL = (25, 34, 61)

BOARD_BLUE = (39, 105, 205)
BOARD_DARK = (25, 65, 145)

RED = (255, 83, 105)
RED_LIGHT = (255, 145, 155)

YELLOW = (255, 205, 65)
YELLOW_LIGHT = (255, 235, 145)

HOLE = (12, 19, 42)
WHITE = (245, 248, 255)
MUTED = (155, 170, 200)

# -------------------------------
# DRAW PLAYER DISC
# -------------------------------

def draw_disc(x, y, color, highlight):

    radius = CELL // 2 - 10

    pygame.draw.circle(
        screen,
        (8, 15, 35),
        (x + 2, y + 5),
        radius
    )

    pygame.draw.circle(
        screen,
        color,
        (x, y),
        radius
    )

    pygame.draw.circle(
        screen,
        highlight,
        (x, y),
        radius - 5,
        3
    )

    pygame.draw.circle(
        screen,
        highlight,
        (x - 9, y - 10),
        5
    )


# -------------------------------
# DRAW GAME BOARD
# -------------------------------

def draw_board(board, message, turn, hover_col=None):

    screen.fill(BACKGROUND)

    # Decorative background
    pygame.draw.circle(
        screen, (20, 29, 55), (30, 40), 100
    )

    pygame.draw.circle(
        screen, (20, 29, 55), (730, 650), 130
    )

    # Title
    title = title_font.render(
        "CONNECT FOUR", True, WHITE
    )

    screen.blit(
        title,
        title.get_rect(center=(WIDTH // 2, 43))
    )

    subtitle = subtitle_font.render(
        "ARCADE EDITION  |  PLAYER VS PLAYER",
        True, MUTED
    )

    screen.blit(
        subtitle,
        subtitle.get_rect(center=(WIDTH // 2, 82))
    )

    # Player indicators
    pygame.draw.rect(
        screen, PANEL,
        (95, 105, 570, 42),
        border_radius=15
    )

    player_color = RED if turn == PLAYER else YELLOW

    pygame.draw.circle(
        screen,
        player_color,
        (WIDTH // 2 - 145, 126),
        10
    )

    status = status_font.render(
        message, True, WHITE
    )

    screen.blit(
        status,
        status.get_rect(center=(WIDTH // 2 + 35, 126))
    )

    # Board shadow
    pygame.draw.rect(
        screen, (5, 10, 25),
        (
            BOARD_X + 6,
            BOARD_Y + 9,
            BOARD_WIDTH,
            BOARD_HEIGHT
        ),
        border_radius=22
    )

    # Main board
    pygame.draw.rect(
        screen, BOARD_BLUE,
        (
            BOARD_X,
            BOARD_Y,
            BOARD_WIDTH,
            BOARD_HEIGHT
        ),
        border_radius=22
    )

    pygame.draw.rect(
        screen, BOARD_DARK,
        (
            BOARD_X,
            BOARD_Y,
            BOARD_WIDTH,
            BOARD_HEIGHT
        ),
        width=5,
        border_radius=22
    )

    # Mouse hover preview
    if hover_col is not None:

        if hover_col in get_valid_locations(board):

            preview_x = (
                BOARD_X + hover_col * CELL + CELL // 2
            )

            preview_color = RED if turn == PLAYER else YELLOW
            preview_highlight = (
                RED_LIGHT if turn == PLAYER else YELLOW_LIGHT
            )

            draw_disc(
                preview_x,
                BOARD_Y - 30,
                preview_color,
                preview_highlight
            )

    # Draw cells and pieces
    for row in range(ROWS):

        for col in range(COLS):

            x = BOARD_X + col * CELL + CELL // 2
            y = BOARD_Y + row * CELL + CELL // 2

            pygame.draw.circle(
                screen,
                HOLE,
                (x, y),
                CELL // 2 - 9
            )

            pygame.draw.circle(
                screen,
                BOARD_DARK,
                (x, y),
                CELL // 2 - 9,
                2
            )

            if board[row][col] == PLAYER:

                draw_disc(
                    x, y, RED, RED_LIGHT
                )

            elif board[row][col] == AI:

                draw_disc(
                    x, y, YELLOW, YELLOW_LIGHT
                )

    # Instructions
    instruction = small_font.render(
        "CLICK A COLUMN TO DROP  |  R: RESTART  |  ESC: EXIT",
        True, MUTED
    )

    screen.blit(
        instruction,
        instruction.get_rect(
            center=(WIDTH // 2, 690)
        )
    )

    pygame.display.flip()


# -------------------------------
# GAME VARIABLES
# -------------------------------

board = create_board()

turn = PLAYER
game_over = False

message = "PLAYER 1'S TURN"

running = True


# -------------------------------
# MAIN GAME LOOP
# -------------------------------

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

            # Exit
            if event.key == pygame.K_ESCAPE:

                running = False

            # Restart after game ends
            elif event.key == pygame.K_r and game_over:

                board = create_board()
                turn = PLAYER
                game_over = False
                message = "PLAYER 1'S TURN"

        # Player move
        elif (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and not game_over
        ):

            if (
                BOARD_X <= event.pos[0] < BOARD_X + BOARD_WIDTH
                and BOARD_Y <= event.pos[1] < BOARD_Y + BOARD_HEIGHT
            ):

                col = (
                    event.pos[0] - BOARD_X
                ) // CELL

                if col in get_valid_locations(board):

                    row = get_next_open_row(board, col)

                    drop_piece(
                        board,
                        row,
                        col,
                        turn
                    )

                    # Check winner
                    if winning_move(board, turn):

                        message = (
                            "PLAYER 1 WINS! PRESS R"
                            if turn == PLAYER
                            else "PLAYER 2 WINS! PRESS R"
                        )

                        game_over = True

                    # Check draw
                    elif not get_valid_locations(board):

                        message = "DRAW! PRESS R TO RESTART"
                        game_over = True

                    # Switch players
                    else:

                        turn = AI if turn == PLAYER else PLAYER

                        message = (
                            "PLAYER 1'S TURN"
                            if turn == PLAYER
                            else "PLAYER 2'S TURN"
                        )

    draw_board(
        board,
        message,
        turn,
        hover_col if not game_over else None
    )


# -------------------------------
# CLOSE GAME
# -------------------------------

pygame.quit()

print("Player vs Player game closed.")
