
import math

from board import (
    ROWS, COLS, AI, PLAYER,
    create_board,
    get_valid_locations,
    get_next_open_row,
    drop_piece,
    winning_move
)

from minimax import minimax


# =========================================================
# EXPERIMENT SETTINGS
# =========================================================

DEPTH = 3
DEFAULT_GAMES = 100


# =========================================================
# PLAY ONE GAME
# =========================================================

def play_game(h1, h2, first_player):

    board = create_board()
    current_player = first_player

    # A Connect Four game can have at most ROWS * COLS moves.
    for move_number in range(ROWS * COLS):

        valid_locations = get_valid_locations(board)

        if not valid_locations:
            return 0

        # AI represents heuristic H1.
        # PLAYER represents heuristic H2.
        if current_player == AI:
            heuristic_id = h1
        else:
            heuristic_id = h2

        # Minimax decision
        col, score = minimax(
            board,
            DEPTH,
            -math.inf,
            math.inf,
            True,
            heuristic_id,
            current_player
        )

        # Validate Minimax output
        if col not in valid_locations:
            raise RuntimeError(
                f"Invalid Minimax move: {col}. "
                f"Valid columns: {valid_locations}"
            )

        row = get_next_open_row(board, col)

        if row is None:
            raise RuntimeError(
                f"No available row in column {col}."
            )

        # Place disc
        drop_piece(
            board,
            row,
            col,
            current_player
        )

        # Check winner
        if winning_move(board, current_player):
            return current_player

        # Check draw
        if not get_valid_locations(board):
            return 0

        # Switch player
        current_player = (
            PLAYER if current_player == AI else AI
        )

    return 0


# =========================================================
# RUN MULTIPLE GAMES
# =========================================================

def run_match(h1, h2, games=DEFAULT_GAMES):

    if games <= 0:
        raise ValueError("Number of games must be greater than zero.")

    wins_1 = 0
    wins_2 = 0
    draws = 0

    for game in range(games):

        # Alternate starting player for fairness
        first_player = AI if game % 2 == 0 else PLAYER

        result = play_game(
            h1,
            h2,
            first_player
        )

        # Count wins by heuristic, not player position
        if result == AI:
            wins_1 += 1

        elif result == PLAYER:
            wins_2 += 1

        else:
            draws += 1

    return wins_1, wins_2, draws


# =========================================================
# DISPLAY RESULTS
# =========================================================

def display_results(h1, h2, wins_1, wins_2, draws, games):

    h1_rate = (wins_1 / games) * 100
    h2_rate = (wins_2 / games) * 100
    draw_rate = (draws / games) * 100

    print("\n" + "=" * 45)
    print(f"RESULT: H{h1} VS H{h2}")
    print("=" * 45)

    print(f"Total Games: {games}")

    print(f"\nH{h1} Wins: {wins_1}")
    print(f"H{h2} Wins: {wins_2}")
    print(f"Draws: {draws}")

    print("\nWin Rates:")

    print(f"H{h1} Win Rate: {h1_rate:.2f}%")
    print(f"H{h2} Win Rate: {h2_rate:.2f}%")
    print(f"Draw Rate: {draw_rate:.2f}%")

    print("=" * 45)


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    matchups = [
        (1, 2),
        (1, 3),
        (1, 4),
        (2, 3),
        (2, 4),
        (3, 4)
    ]

    print("\nCONNECT FOUR AI - HEURISTIC COMPARISON")
    print(f"Minimax Depth: {DEPTH}")
    print(f"Games Per Matchup: {DEFAULT_GAMES}")
    print(f"Total Planned Games: {len(matchups) * DEFAULT_GAMES}")

    for h1, h2 in matchups:

        print(f"\nRunning H{h1} vs H{h2}...")

        wins_1, wins_2, draws = run_match(
            h1,
            h2,
            DEFAULT_GAMES
        )

        display_results(
            h1,
            h2,
            wins_1,
            wins_2,
            draws,
            DEFAULT_GAMES
        )

    print("\nAll AI matches completed!")
