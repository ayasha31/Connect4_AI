
import math

from board import (
    create_board, AI, PLAYER,
    get_valid_locations, get_next_open_row,
    drop_piece, winning_move
)

from minimax import minimax

DEPTH = 3


def play_game(h1, h2, first_player):
    board = create_board()
    current_player = first_player

    while True:
        if current_player == AI:
            heuristic_id = h1
        else:
            heuristic_id = h2

        col, score = minimax(
            board,
            DEPTH,
            -math.inf,
            math.inf,
            True,
            heuristic_id,
            current_player
        )

        if col is None:
            return 0

        row = get_next_open_row(board, col)
        drop_piece(board, row, col, current_player)

        if winning_move(board, current_player):
            return current_player

        if not get_valid_locations(board):
            return 0

        current_player = (
            PLAYER if current_player == AI else AI
        )


def run_match(h1, h2, games=100):
    wins_1 = 0
    wins_2 = 0
    draws = 0

    for game in range(games):
        first_player = AI if game % 2 == 0 else PLAYER

        result = play_game(h1, h2, first_player)

        if result == AI:
            wins_1 += 1
        elif result == PLAYER:
            wins_2 += 1
        else:
            draws += 1

    return wins_1, wins_2, draws


if __name__ == "__main__":
    matchups = [
        (1, 2), (1, 3), (1, 4),
        (2, 3), (2, 4), (3, 4)
    ]

    for h1, h2 in matchups:
        print(f"\nHeuristic {h1} vs Heuristic {h2}")

        w1, w2, draws = run_match(h1, h2, 100)

        print(f"H{h1} Wins: {w1}")
        print(f"H{h2} Wins: {w2}")
        print(f"Draws: {draws}")
        print(f"H{h1} Win Rate: {w1}%")
        print(f"H{h2} Win Rate: {w2}%")
