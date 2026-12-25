import math
import random
import time

from board import (
    AI, PLAYER, create_board, get_valid_locations,
    get_next_open_row, drop_piece, winning_move,
)
from minimax import minimax

DEPTH = 3
DEFAULT_GAMES = 100
OPENING_MOVES = 4   # random moves played before the AIs take over
SEED = 2026         # fixed seed, so results can be reproduced


def make_openings(count, seed=SEED):
    """Return `count` different random openings (lists of columns)."""
    rng = random.Random(seed)
    openings = []
    while len(openings) < count:
        opening = [rng.randrange(7) for _ in range(OPENING_MOVES)]
        if opening not in openings:
            openings.append(opening)
    return openings


def play_game(h_first, h_second, opening, times=None):
    """Play one game. Return the winning heuristic ID, or 0 for a draw."""
    board = create_board()
    piece = PLAYER
    for col in opening:
        drop_piece(board, get_next_open_row(board, col), col, piece)
        piece = AI if piece == PLAYER else PLAYER

    # h_first makes the first move after the opening.
    owner = {piece: h_first, (AI if piece == PLAYER else PLAYER): h_second}

    while get_valid_locations(board):
        heuristic = owner[piece]
        start = time.perf_counter()
        col, _ = minimax(board, DEPTH, -math.inf, math.inf,
                         True, heuristic, piece)
        if times is not None:
            times[heuristic].append(time.perf_counter() - start)

        drop_piece(board, get_next_open_row(board, col), col, piece)
        if winning_move(board, piece):
            return heuristic
        piece = AI if piece == PLAYER else PLAYER

    return 0


def run_match(h1, h2, games=DEFAULT_GAMES, times=None):
    """Each opening is played twice, with the heuristics swapping sides."""
    if games <= 0 or games % 2:
        raise ValueError("Number of games must be a positive even number.")

    results = {h1: 0, h2: 0, 0: 0}
    for opening in make_openings(games // 2):
        results[play_game(h1, h2, opening, times)] += 1
        results[play_game(h2, h1, opening, times)] += 1

    return results[h1], results[h2], results[0]


if __name__ == "__main__":
    for a, b in [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]:
        wins_a, wins_b, draws = run_match(a, b)
        print(f"H{a} vs H{b}: H{a}={wins_a}  H{b}={wins_b}  draws={draws}")