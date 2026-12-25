
# =========================================================
# CONNECT FOUR - BOARD CONFIGURATION
# =========================================================

ROWS = 6
COLS = 7

EMPTY = 0
PLAYER = 1
AI = 2


# =========================================================
# CREATE BOARD
# =========================================================

def create_board():
    """Create an empty 6x7 Connect Four board."""

    return [
        [EMPTY for _ in range(COLS)]
        for _ in range(ROWS)
    ]


# =========================================================
# COPY BOARD
# =========================================================

def copy_board(board):
    """Return an independent copy of the board."""

    return [row[:] for row in board]


# =========================================================
# CHECK VALID LOCATION
# =========================================================

def is_valid_location(board, col):
    """Check whether a column can accept another disc."""

    if not 0 <= col < COLS:
        return False

    return board[0][col] == EMPTY


# =========================================================
# GET NEXT AVAILABLE ROW
# =========================================================

def get_next_open_row(board, col):
    """Find the lowest empty row in a column."""

    if not 0 <= col < COLS:
        return None

    for row in range(ROWS - 1, -1, -1):

        if board[row][col] == EMPTY:
            return row

    return None


# =========================================================
# DROP PIECE
# =========================================================

def drop_piece(board, row, col, piece):
    """Place a player's disc in a valid empty position."""

    if piece not in (PLAYER, AI):
        raise ValueError("Piece must be PLAYER or AI.")

    if not 0 <= row < ROWS:
        raise ValueError("Invalid row.")

    if not 0 <= col < COLS:
        raise ValueError("Invalid column.")

    if board[row][col] != EMPTY:
        raise ValueError("Position is already occupied.")

    # Check gravity: no empty cell directly below the piece
    if row < ROWS - 1 and board[row + 1][col] == EMPTY:
        raise ValueError("Piece must be placed in the lowest available row.")

    board[row][col] = piece


# =========================================================
# GET ALL VALID COLUMNS
# =========================================================

def get_valid_locations(board):
    """Return all columns where a disc can be dropped."""

    return [
        col
        for col in range(COLS)
        if is_valid_location(board, col)
    ]


# =========================================================
# CHECK HORIZONTAL WIN
# =========================================================

def check_horizontal(board, piece):

    for row in range(ROWS):

        for col in range(COLS - 3):

            if all(
                board[row][col + i] == piece
                for i in range(4)
            ):
                return True

    return False


# =========================================================
# CHECK VERTICAL WIN
# =========================================================

def check_vertical(board, piece):

    for row in range(ROWS - 3):

        for col in range(COLS):

            if all(
                board[row + i][col] == piece
                for i in range(4)
            ):
                return True

    return False


# =========================================================
# CHECK POSITIVE DIAGONAL WIN
# =========================================================

def check_positive_diagonal(board, piece):

    for row in range(3, ROWS):

        for col in range(COLS - 3):

            if all(
                board[row - i][col + i] == piece
                for i in range(4)
            ):
                return True

    return False


# =========================================================
# CHECK NEGATIVE DIAGONAL WIN
# =========================================================

def check_negative_diagonal(board, piece):

    for row in range(ROWS - 3):

        for col in range(COLS - 3):

            if all(
                board[row + i][col + i] == piece
                for i in range(4)
            ):
                return True

    return False


# =========================================================
# CHECK WINNER
# =========================================================

def winning_move(board, piece):
    """Check all four possible winning directions."""

    return (
        check_horizontal(board, piece)
        or check_vertical(board, piece)
        or check_positive_diagonal(board, piece)
        or check_negative_diagonal(board, piece)
    )


# =========================================================
# CHECK DRAW
# =========================================================

def is_draw(board):
    """Check whether the board is full and nobody has won."""

    return (
        not winning_move(board, PLAYER)
        and not winning_move(board, AI)
        and len(get_valid_locations(board)) == 0
    )


# =========================================================
# CHECK TERMINAL GAME STATE
# =========================================================

def is_terminal_node(board):
    """Check whether the game has ended."""

    return (
        winning_move(board, PLAYER)
        or winning_move(board, AI)
        or is_draw(board)
    )
