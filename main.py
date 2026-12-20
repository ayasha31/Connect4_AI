
import pygame
import sys

pygame.init()

# Board settings
ROWS = 6
COLS = 7
CELL_SIZE = 90

WIDTH = COLS * CELL_SIZE
HEIGHT = 700

BOARD_X = 55
BOARD_Y = 130

# Colors
BLUE = (30, 100, 200)
DARK_BLUE = (15, 45, 100)
RED = (230, 40, 40)
YELLOW = (255, 220, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Game window
screen = pygame.display.set_mode((WIDTH + 110, HEIGHT))
pygame.display.set_caption("Connect Four")

clock = pygame.time.Clock()

title_font = pygame.font.SysFont("Arial", 40, bold=True)
font = pygame.font.SysFont("Arial", 27, bold=True)
small_font = pygame.font.SysFont("Arial", 19)

# Board: 0 = Empty, 1 = Red, 2 = Yellow
board = [[0 for _ in range(COLS)] for _ in range(ROWS)]

current_player = 1
game_over = False
winner = 0


# Draw board
def draw_board():

    screen.fill(WHITE)

    title = title_font.render("CONNECT FOUR", True, DARK_BLUE)
    screen.blit(title, (WIDTH // 2 + 55 - title.get_width() // 2, 20))

    if game_over:
        if winner == 1:
            message = "RED PLAYER WINS!"
        elif winner == 2:
            message = "YELLOW PLAYER WINS!"
        else:
            message = "GAME DRAW!"
    else:
        if current_player == 1:
            message = "RED PLAYER'S TURN"
        else:
            message = "YELLOW PLAYER'S TURN"

    status = font.render(message, True, BLACK)
    screen.blit(status, (WIDTH // 2 + 55 - status.get_width() // 2, 80))

    pygame.draw.rect(
        screen,
        BLUE,
        (BOARD_X, BOARD_Y, WIDTH, ROWS * CELL_SIZE)
    )

    for row in range(ROWS):
        for col in range(COLS):

            x = BOARD_X + col * CELL_SIZE + CELL_SIZE // 2
            y = BOARD_Y + row * CELL_SIZE + CELL_SIZE // 2

            if board[row][col] == 1:
                color = RED
            elif board[row][col] == 2:
                color = YELLOW
            else:
                color = WHITE

            pygame.draw.circle(screen, color, (x, y), 35)

    instruction = small_font.render(
        "Click a column to play | R = Restart",
        True,
        BLACK
    )

    screen.blit(
        instruction,
        (WIDTH // 2 + 55 - instruction.get_width() // 2, 690)
    )

    pygame.display.update()


# Drop disc
def drop_disc(col, player):

    for row in range(ROWS - 1, -1, -1):

        if board[row][col] == 0:
            board[row][col] = player
            return True

    return False


# Check winner
def check_winner(player):

    directions = [
        (0, 1),
        (1, 0),
        (1, 1),
        (1, -1)
    ]

    for row in range(ROWS):
        for col in range(COLS):

            if board[row][col] != player:
                continue

            for dr, dc in directions:

                count = 0

                for i in range(4):

                    r = row + dr * i
                    c = col + dc * i

                    if (
                        0 <= r < ROWS
                        and 0 <= c < COLS
                        and board[r][c] == player
                    ):
                        count += 1
                    else:
                        break

                if count == 4:
                    return True

    return False


# Check draw
def check_draw():

    return all(board[0][col] != 0 for col in range(COLS))


# Restart game
def restart_game():

    global board, current_player, game_over, winner

    board = [[0 for _ in range(COLS)] for _ in range(ROWS)]

    current_player = 1
    game_over = False
    winner = 0


# Main loop
running = True

while running:

    draw_board()

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_r:
                restart_game()

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1 and not game_over:

                mouse_x, mouse_y = event.pos

                if (
                    BOARD_X <= mouse_x < BOARD_X + WIDTH
                    and BOARD_Y <= mouse_y < BOARD_Y + ROWS * CELL_SIZE
                ):

                    col = (mouse_x - BOARD_X) // CELL_SIZE

                    if drop_disc(col, current_player):

                        if check_winner(current_player):
                            winner = current_player
                            game_over = True

                        elif check_draw():
                            game_over = True

                        else:
                            current_player = 3 - current_player

    clock.tick(60)


pygame.quit()
sys.exit()
