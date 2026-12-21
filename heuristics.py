
from board import ROWS, COLS, PLAYER, AI


def evaluate_window(window, piece):
    opponent = PLAYER if piece == AI else AI
    score = 0

    if window.count(piece) == 4:
        score += 100
    elif window.count(piece) == 3 and window.count(0) == 1:
        score += 5
    elif window.count(piece) == 2 and window.count(0) == 2:
        score += 2

    if window.count(opponent) == 3 and window.count(0) == 1:
        score -= 4

    return score


def get_all_windows(board):
    windows = []

    # Horizontal
    for row in range(ROWS):
        for col in range(COLS - 3):
            windows.append(board[row][col:col + 4])

    # Vertical
    for col in range(COLS):
        for row in range(ROWS - 3):
            windows.append([board[row + i][col] for i in range(4)])

    # Positive diagonal
    for row in range(3, ROWS):
        for col in range(COLS - 3):
            windows.append([board[row - i][col + i] for i in range(4)])

    # Negative diagonal
    for row in range(ROWS - 3):
        for col in range(COLS - 3):
            windows.append([board[row + i][col + i] for i in range(4)])

    return windows


# H1: Basic Pattern Evaluation
def heuristic_1(board, piece):
    return sum(
        evaluate_window(window, piece)
        for window in get_all_windows(board)
    )


# H2: Center Preference
def heuristic_2(board, piece):
    center = [board[row][COLS // 2] for row in range(ROWS)]
    score = center.count(piece) * 10

    score += sum(
        evaluate_window(window, piece)
        for window in get_all_windows(board)
    )

    return score


# H3: Threat-Based Evaluation
def heuristic_3(board, piece):
    opponent = PLAYER if piece == AI else AI
    score = 0

    for window in get_all_windows(board):
        if window.count(piece) == 3 and window.count(0) == 1:
            score += 100

        if window.count(opponent) == 3 and window.count(0) == 1:
            score -= 120

        if window.count(piece) == 2 and window.count(0) == 2:
            score += 5

    return score


# H4: Strategic Combined Evaluation
def heuristic_4(board, piece):
    h1 = heuristic_1(board, piece)
    h2 = heuristic_2(board, piece)
    h3 = heuristic_3(board, piece)

    return h1 + h2 + h3
