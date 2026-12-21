
import math
import pygame

from board import (
    ROWS, COLS, PLAYER, AI,
    create_board, get_valid_locations,
    get_next_open_row, drop_piece, winning_move
)
from minimax import minimax

def choose_heuristic():
    print("\nChoose an AI heuristic:")
    print("1. Basic Pattern Evaluation")
    print("2. Center Preference")
    print("3. Threat-Based")
    print("4. Strategic Combined")

    while True:
        choice = input("Enter 1, 2, 3, or 4: ")
        if choice in ["1", "2", "3", "4"]:
            return int(choice)
        print("Invalid choice. Try again.")


heuristic_id = choose_heuristic()

pygame.init()

SQUARESIZE = 90
WIDTH = COLS * SQUARESIZE
HEIGHT = (ROWS + 1) * SQUARESIZE
RADIUS = SQUARESIZE // 2 - 5

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Connect Four - Human vs AI")

font = pygame.font.SysFont("monospace", 30)

BLUE = (30, 80, 180)
BLACK = (0, 0, 0)
RED = (220, 40, 40)
YELLOW = (240, 220, 0)
WHITE = (255, 255, 255)

DEPTH = 3


def draw_board(board, message):
    screen.fill(BLACK)

    label = font.render(message, True, WHITE)
    screen.blit(label, (10, 10))

    for col in range(COLS):
        for row in range(ROWS):
            pygame.draw.rect(
                screen, BLUE,
                (
                    col * SQUARESIZE,
                    (row + 1) * SQUARESIZE,
                    SQUARESIZE,
                    SQUARESIZE
                )
            )

            color = BLACK

            if board[row][col] == PLAYER:
                color = RED
            elif board[row][col] == AI:
                color = YELLOW

            pygame.draw.circle(
                screen, color,
                (
                    col * SQUARESIZE + SQUARESIZE // 2,
                    (row + 1) * SQUARESIZE + SQUARESIZE // 2
                ),
                RADIUS
            )

    pygame.display.flip()


board = create_board()
turn = PLAYER
game_over = False
message = "Your turn (RED)"

draw_board(board, message)

clock = pygame.time.Clock()

while True:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        if event.type == pygame.MOUSEBUTTONDOWN and turn == PLAYER and not game_over:

            col = event.pos[0] // SQUARESIZE

            if col in get_valid_locations(board):
                row = get_next_open_row(board, col)
                drop_piece(board, row, col, PLAYER)

                if winning_move(board, PLAYER):
                    message = "You win! Press R to restart."
                    game_over = True

                elif not get_valid_locations(board):
                    message = "Draw! Press R to restart."
                    game_over = True

                else:
                    turn = AI
                    message = "AI is thinking..."

                draw_board(board, message)

        if event.type == pygame.KEYDOWN and event.key == pygame.K_r and game_over:
            board = create_board()
            turn = PLAYER
            game_over = False
            message = "Your turn (RED)"
            draw_board(board, message)

    if turn == AI and not game_over:

        pygame.event.pump()

        col, score = minimax(
            board, DEPTH,
            -math.inf, math.inf,
            True, heuristic_id, AI
        )

        if col is not None:
            row = get_next_open_row(board, col)
            drop_piece(board, row, col, AI)

            if winning_move(board, AI):
                message = "AI wins! Press R to restart."
                game_over = True

            elif not get_valid_locations(board):
                message = "Draw! Press R to restart."
                game_over = True

            else:
                turn = PLAYER
                message = "Your turn (RED)"

        draw_board(board, message)

    clock.tick(30)
