
import math

from board import (
    PLAYER, AI, get_valid_locations,
    get_next_open_row, drop_piece,
    winning_move, is_terminal_node
)

from heuristics import (
    heuristic_1, heuristic_2,
    heuristic_3, heuristic_4
)

HEURISTICS = {
    1: heuristic_1,
    2: heuristic_2,
    3: heuristic_3,
    4: heuristic_4
}


def minimax(board, depth, alpha, beta,
            maximizing_player, heuristic_id=4,
            player_piece=AI):

    opponent = PLAYER if player_piece == AI else AI
    valid_locations = get_valid_locations(board)
    terminal = is_terminal_node(board)

    if depth == 0 or terminal:
        if terminal:
            if winning_move(board, player_piece):
                return None, 100000000
            elif winning_move(board, opponent):
                return None, -100000000
            else:
                return None, 0

        return None, HEURISTICS[heuristic_id](board, player_piece)

    if maximizing_player:
        value = -math.inf
        best_col = valid_locations[0]

        for col in valid_locations:
            row = get_next_open_row(board, col)
            temp_board = [r[:] for r in board]
            drop_piece(temp_board, row, col, player_piece)

            new_score = minimax(
                temp_board, depth - 1,
                alpha, beta, False,
                heuristic_id, player_piece
            )[1]

            if new_score > value:
                value = new_score
                best_col = col

            alpha = max(alpha, value)

            if alpha >= beta:
                break

        return best_col, value

    else:
        value = math.inf
        best_col = valid_locations[0]

        for col in valid_locations:
            row = get_next_open_row(board, col)
            temp_board = [r[:] for r in board]
            drop_piece(temp_board, row, col, opponent)

            new_score = minimax(
                temp_board, depth - 1,
                alpha, beta, True,
                heuristic_id, player_piece
            )[1]

            if new_score < value:
                value = new_score
                best_col = col

            beta = min(beta, value)

            if alpha >= beta:
                break

        return best_col, value
