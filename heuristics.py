
from board import ROWS, COLS, PLAYER, AI


# =========================================================
# COMMON FUNCTIONS
# =========================================================

def get_opponent(piece):
    return PLAYER if piece == AI else AI


def get_all_windows(board):
    windows = []

    # Horizontal windows
    for row in range(ROWS):
        for col in range(COLS - 3):
            windows.append([
                board[row][col + i]
                for i in range(4)
            ])

    # Vertical windows
    for col in range(COLS):
        for row in range(ROWS - 3):
            windows.append([
                board[row + i][col]
                for i in range(4)
            ])

    # Positive diagonal windows
    for row in range(3, ROWS):
        for col in range(COLS - 3):
            windows.append([
                board[row - i][col + i]
                for i in range(4)
            ])

    # Negative diagonal windows
    for row in range(ROWS - 3):
        for col in range(COLS - 3):
            windows.append([
                board[row + i][col + i]
                for i in range(4)
            ])

    return windows


# =========================================================
# H1: BASIC PATTERN EVALUATION
# =========================================================

def evaluate_window(window, piece):

    opponent = get_opponent(piece)
    score = 0

    own_count = window.count(piece)
    opponent_count = window.count(opponent)
    empty_count = window.count(0)

    if own_count == 4:
        score += 100

    elif own_count == 3 and empty_count == 1:
        score += 5

    elif own_count == 2 and empty_count == 2:
        score += 2

    if opponent_count == 3 and empty_count == 1:
        score -= 4

    return score


def heuristic_1(board, piece):

    return sum(
        evaluate_window(window, piece)
        for window in get_all_windows(board)
    )


# =========================================================
# H2: CENTER PREFERENCE
# =========================================================

def heuristic_2(board, piece):

    center_col = COLS // 2

    center_count = sum(
        board[row][center_col] == piece
        for row in range(ROWS)
    )

    # Give additional importance to the center column
    score = center_count * 10

    # Include basic pattern evaluation
    score += heuristic_1(board, piece)

    return score


# =========================================================
# H3: THREAT-BASED EVALUATION
# =========================================================

def heuristic_3(board, piece):

    opponent = get_opponent(piece)
    score = 0

    for window in get_all_windows(board):

        own_count = window.count(piece)
        opponent_count = window.count(opponent)
        empty_count = window.count(0)

        # Immediate winning opportunity
        if own_count == 4:
            score += 10000

        # Strong attacking opportunity
        elif own_count == 3 and empty_count == 1:
            score += 100

        # Potential attacking opportunity
        elif own_count == 2 and empty_count == 2:
            score += 10

        # Immediate opponent threat
        if opponent_count == 4:
            score -= 10000

        # Block opponent's winning opportunity
        elif opponent_count == 3 and empty_count == 1:
            score -= 120

    return score


# =========================================================
# H4: STRATEGIC COMBINED EVALUATION
# =========================================================

def heuristic_4(board, piece):

    h1 = heuristic_1(board, piece)
    h2 = heuristic_2(board, piece)
    h3 = heuristic_3(board, piece)

    # Weighted combination of all three strategies
    return (
        1.0 * h1
        + 1.5 * h2
        + 1.2 * h3
    )


# =========================================================
# HEURISTIC SELECTOR
# =========================================================

def evaluate_board(board, piece, heuristic_id=4):

    heuristics = {
        1: heuristic_1,
        2: heuristic_2,
        3: heuristic_3,
        4: heuristic_4
    }

    if heuristic_id not in heuristics:
        raise ValueError("Invalid heuristic ID. Choose 1, 2, 3, or 4.")

    return heuristics[heuristic_id](board, piece)
