import asyncio
import math
import pygame

from board import (
    ROWS, COLS, PLAYER, AI,
    create_board, get_valid_locations,
    get_next_open_row, drop_piece,
)
from minimax import minimax

# =========================================================
# CONNECT FOUR - BROWSER EDITION
# Combines menu.py, human_vs_ai.py and main.py into one
# Pygame program. The menu appears automatically; no
# click-to-start screen and no subprocess launching.
# =========================================================

pygame.init()

WIDTH, HEIGHT = 1050, 900
CELL = 88
RADIUS = 34
BOARD_WIDTH = COLS * CELL
BOARD_HEIGHT = ROWS * CELL
BOARD_X = (WIDTH - BOARD_WIDTH) // 2
BOARD_Y = 325
FPS = 60
AI_DEPTH = 3
AI_DELAY = 450

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Connect Four | Browser Edition")
clock = pygame.time.Clock()

# ------------------------- COLORS -------------------------
BG = (10, 12, 29)
PURPLE = (125, 90, 255)
PURPLE_DARK = (55, 40, 115)
CYAN = (75, 225, 255)
CYAN_DARK = (25, 120, 160)
RED = (255, 75, 105)
RED_DARK = (145, 25, 65)
YELLOW = (255, 205, 75)
YELLOW_DARK = (160, 105, 25)
WHITE = (245, 247, 255)
MUTED = (145, 155, 185)
BOARD_COLOR = (30, 34, 75)
BOARD_BORDER = (110, 100, 210)
EMPTY_COLOR = (13, 16, 36)
GREEN = (35, 155, 115)
BLUE = (75, 125, 230)

# -------------------------- FONTS --------------------------
title_font = pygame.font.SysFont("arial", 47, bold=True)
menu_title_font = pygame.font.SysFont("arial", 62, bold=True)
subtitle_font = pygame.font.SysFont("arial", 16)
menu_subtitle_font = pygame.font.SysFont("arial", 23)
heading_font = pygame.font.SysFont("arial", 21, bold=True)
status_font = pygame.font.SysFont("arial", 18, bold=True)
normal_font = pygame.font.SysFont("arial", 15)
small_font = pygame.font.SysFont("arial", 13)
button_font = pygame.font.SysFont("arial", 22, bold=True)
card_title_font = pygame.font.SysFont("arial", 18, bold=True)

# -------------------------- STATE --------------------------
page = "menu"                 # menu, strategy, pvp, ai
mode = "pvp"                  # pvp or ai
heuristic_id = 2
board = create_board()
turn = PLAYER
message = "CHOOSE YOUR GAME MODE"
game_over = False
winner = None
ai_thinking = False
animating = False
running = True

# =========================================================
# COMMON DRAWING HELPERS
# =========================================================

def draw_text(text, font, color, x, y, center=True):
    surface = font.render(str(text), True, color)
    rect = surface.get_rect()
    if center:
        rect.center = (int(x), int(y))
    else:
        rect.topleft = (int(x), int(y))
    screen.blit(surface, rect)
    return rect


def draw_glass_panel(rect, border_color, radius=18, fill=(30, 32, 70, 210)):
    panel = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
    pygame.draw.rect(panel, fill, (0, 0, rect[2], rect[3]), border_radius=radius)
    pygame.draw.rect(
        panel, (*border_color, 190), (0, 0, rect[2], rect[3]),
        width=2, border_radius=radius
    )
    screen.blit(panel, (rect[0], rect[1]))


def draw_background():
    screen.fill(BG)
    pygame.draw.circle(screen, (24, 22, 65), (80, 100), 180)
    pygame.draw.circle(screen, (20, 40, 70), (970, 730), 210)
    pygame.draw.circle(screen, (35, 22, 75), (520, 900), 250)
    for x in range(30, WIDTH, 55):
        for y in range(25, HEIGHT, 55):
            pygame.draw.circle(screen, (30, 35, 65), (x, y), 1)


def draw_header(subtitle="ARCADE EDITION"):
    draw_text("CONNECT FOUR", title_font, WHITE, WIDTH // 2, 65)
    draw_text(subtitle, subtitle_font, CYAN, WIDTH // 2, 112)
    draw_text(
        "TWO PLAYERS  •  ONE BOARD  •  FOUR IN A ROW",
        small_font, MUTED, WIDTH // 2, 143
    )


def draw_button(rect, text, color, hovered=False, font=button_font):
    button_color = tuple(min(channel + 22, 255) for channel in color) if hovered else color
    pygame.draw.rect(screen, (5, 9, 20), rect.move(0, 7), border_radius=18)
    pygame.draw.rect(screen, button_color, rect, border_radius=18)
    pygame.draw.rect(screen, (255, 255, 255, 45), rect, width=1, border_radius=18)
    draw_text(text, font, WHITE, rect.centerx, rect.centery)


def draw_disc(x, y, piece, radius=RADIUS):
    main_color, dark_color = (RED, RED_DARK) if piece == PLAYER else (YELLOW, YELLOW_DARK)
    x, y = int(x), int(y)
    pygame.draw.circle(screen, (5, 5, 15), (x + 3, y + 5), radius)
    pygame.draw.circle(screen, dark_color, (x, y), radius)
    pygame.draw.circle(screen, main_color, (x, y - 2), radius - 3)
    pygame.draw.circle(
        screen, (255, 255, 255),
        (int(x - radius * 0.29), int(y - radius * 0.35)),
        max(4, int(radius * 0.20))
    )

# =========================================================
# MAIN MENU - BASED ON DESKTOP menu.py
# =========================================================

def draw_menu(mouse_pos):
    draw_background()

    draw_text("CONNECT FOUR", menu_title_font, WHITE, WIDTH // 2, 105)
    draw_text("Think. Connect. Win.", menu_subtitle_font, MUTED, WIDTH // 2, 165)

    # Decorative mini-board inspired by the desktop menu.
    mini_rect = pygame.Rect(420, 210, 210, 110)
    pygame.draw.rect(screen, (28, 48, 85), mini_rect, border_radius=15)
    pygame.draw.rect(screen, PURPLE_DARK, mini_rect, 2, border_radius=15)
    for row in range(2):
        for col in range(4):
            color = BLUE if (row + col) % 2 == 0 else RED
            pygame.draw.circle(screen, color, (450 + col * 50, 238 + row * 50), 16)

    draw_text("CHOOSE YOUR GAME MODE", heading_font, WHITE, WIDTH // 2, 375)

    one_player = pygame.Rect(325, 415, 400, 65)
    choose_strategy = pygame.Rect(325, 500, 400, 65)
    two_player = pygame.Rect(325, 585, 400, 65)

    draw_button(one_player, "1 PLAYER  |  PLAY NOW", GREEN,
                one_player.collidepoint(mouse_pos))
    draw_button(choose_strategy, "CHOOSE AI STRATEGY", BLUE,
                choose_strategy.collidepoint(mouse_pos))
    draw_button(two_player, "2 PLAYERS", RED,
                two_player.collidepoint(mouse_pos))

    draw_text("BROWSER EDITION  •  PYGAME + PYGBAG", small_font, MUTED,
              WIDTH // 2, 805)
    return one_player, choose_strategy, two_player

# =========================================================
# AI STRATEGY PAGE - BASED ON human_vs_ai.py
# =========================================================

def draw_strategy_page(mouse_pos):
    draw_background()
    draw_text("CHOOSE YOUR AI STRATEGY", title_font, WHITE, WIDTH // 2, 105)
    draw_text("Select how your AI opponent will think", subtitle_font, CYAN,
              WIDTH // 2, 155)

    options = [
        (1, "H1 - BASIC PATTERN", "Evaluates groups of connected pieces.", BLUE),
        (2, "H2 - CENTER PREFERENCE", "Gives more importance to the center.", CYAN_DARK),
        (3, "H3 - THREAT-BASED", "Focuses on winning and blocking threats.", (190, 75, 115)),
        (4, "H4 - STRATEGIC COMBINED", "Combines multiple evaluation strategies.", PURPLE),
    ]
    positions = [
        pygame.Rect(125, 300, 370, 145),
        pygame.Rect(555, 300, 370, 145),
        pygame.Rect(125, 485, 370, 145),
        pygame.Rect(555, 485, 370, 145),
    ]

    for (number, heading, description, accent), rect in zip(options, positions):
        hovered = rect.collidepoint(mouse_pos)
        border = tuple(min(v + 18, 255) for v in accent) if hovered else accent
        draw_glass_panel(rect, border, 20, (27, 31, 65, 235))
        pygame.draw.circle(screen, border, (rect.x + 55, rect.y + 53), 27)
        draw_text(str(number), heading_font, WHITE, rect.x + 55, rect.y + 53)
        draw_text(heading, card_title_font, WHITE, rect.x + 95, rect.y + 42, center=False)
        draw_text(description, small_font, MUTED, rect.x + 95, rect.y + 75, center=False)
        draw_text("CLICK TO SELECT", small_font, CYAN, rect.centerx, rect.bottom - 20)

    back_rect = pygame.Rect(425, 690, 200, 55)
    draw_button(back_rect, "BACK", (55, 60, 95), back_rect.collidepoint(mouse_pos))
    draw_text("H1  •  H2  •  H3  •  H4", small_font, MUTED, WIDTH // 2, 785)
    return positions, back_rect

# =========================================================
# GAME BOARD AND PLAYER INFORMATION
# =========================================================

def draw_board_shadow():
    shadow = pygame.Surface((BOARD_WIDTH + 35, BOARD_HEIGHT + 35), pygame.SRCALPHA)
    pygame.draw.rect(shadow, (0, 0, 0, 100),
                     (10, 10, BOARD_WIDTH + 15, BOARD_HEIGHT + 15), border_radius=28)
    screen.blit(shadow, (BOARD_X - 10, BOARD_Y - 5))


def create_board_layer():
    layer = pygame.Surface((BOARD_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA)
    pygame.draw.rect(layer, BOARD_COLOR, (0, 0, BOARD_WIDTH, BOARD_HEIGHT), border_radius=22)
    for row in range(ROWS):
        for col in range(COLS):
            x = col * CELL + CELL // 2
            y = row * CELL + CELL // 2
            pygame.draw.circle(layer, (0, 0, 0, 0), (x, y), RADIUS + 3)
    pygame.draw.rect(layer, BOARD_BORDER, (0, 0, BOARD_WIDTH, BOARD_HEIGHT),
                     width=4, border_radius=22)
    return layer


BOARD_LAYER = create_board_layer()


def draw_empty_holes():
    for row in range(ROWS):
        for col in range(COLS):
            x = BOARD_X + col * CELL + CELL // 2
            y = BOARD_Y + row * CELL + CELL // 2
            pygame.draw.circle(screen, EMPTY_COLOR, (x, y), RADIUS)
            pygame.draw.circle(screen, (35, 40, 75), (x, y), RADIUS, width=2)


def draw_placed_pieces():
    for row in range(ROWS):
        for col in range(COLS):
            piece = board[row][col]
            if piece:
                x = BOARD_X + col * CELL + CELL // 2
                y = BOARD_Y + row * CELL + CELL // 2
                draw_disc(x, y, piece)


def draw_player_cards():
    human_active = turn == PLAYER and not game_over
    second_active = turn == AI and not game_over
    left_border = RED if human_active else PURPLE_DARK
    right_border = YELLOW if second_active else PURPLE_DARK

    draw_glass_panel((115, 175, 350, 82), left_border)
    pygame.draw.circle(screen, RED, (155, 216), 17)
    left_title = "PLAYER 1" if mode == "pvp" else "HUMAN PLAYER"
    draw_text(left_title, heading_font, WHITE, 195, 205, center=False)
    draw_text("YOUR TURN" if human_active else "RED PLAYER",
              small_font, RED if human_active else MUTED, 195, 231, center=False)

    draw_glass_panel((585, 175, 350, 82), right_border)
    pygame.draw.circle(screen, YELLOW, (625, 216), 17)
    right_title = "PLAYER 2" if mode == "pvp" else "AI OPPONENT"
    if mode == "pvp":
        right_subtitle = "YOUR TURN" if second_active else "YELLOW PLAYER"
    else:
        right_subtitle = "THINKING..." if ai_thinking else "STRATEGY H{}".format(heuristic_id)
    draw_text(right_title, heading_font, WHITE, 665, 205, center=False)
    draw_text(right_subtitle, small_font, YELLOW if second_active else MUTED,
              665, 231, center=False)


def draw_status():
    draw_glass_panel((250, 270, 550, 42), CYAN_DARK, radius=14)
    draw_text(message, status_font, WHITE, WIDTH // 2, 291)


def draw_result_overlay():
    overlay = pygame.Surface((BOARD_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA)
    overlay.fill((5, 7, 20, 190))
    screen.blit(overlay, (BOARD_X, BOARD_Y))

    card_width, card_height = 480, 180
    card_x = (WIDTH - card_width) // 2
    card_y = BOARD_Y + (BOARD_HEIGHT - card_height) // 2
    card = pygame.Surface((card_width, card_height), pygame.SRCALPHA)
    pygame.draw.rect(card, (35, 30, 75, 245), (0, 0, card_width, card_height), border_radius=25)
    pygame.draw.rect(card, (*CYAN, 220), (0, 0, card_width, card_height),
                     width=2, border_radius=25)
    screen.blit(card, (card_x, card_y))

    if winner is None:
        heading, result_color = "IT'S A TIE!", CYAN
    elif winner == PLAYER:
        heading, result_color = ("PLAYER 1 WINS!" if mode == "pvp" else "YOU WIN!"), RED
    else:
        heading, result_color = ("PLAYER 2 WINS!" if mode == "pvp" else "AI WINS!"), YELLOW

    draw_text(heading, title_font, result_color, WIDTH // 2, card_y + 55)
    draw_text("PRESS R TO PLAY AGAIN", heading_font, WHITE, WIDTH // 2, card_y + 115)
    draw_text("USE MENU BUTTON TO RETURN", small_font, MUTED, WIDTH // 2, card_y + 148)


def draw_game(mouse_pos):
    draw_background()
    if mode == "pvp":
        subtitle = "ARCADE EDITION  |  PLAYER VS PLAYER"
    else:
        subtitle = "HUMAN VS AI  |  H{}  |  MINIMAX DEPTH {}".format(heuristic_id, AI_DEPTH)
    draw_header(subtitle)
    draw_player_cards()
    draw_status()

    draw_board_shadow()
    draw_empty_holes()
    draw_placed_pieces()

    if (not game_over and not ai_thinking and not animating
            and BOARD_X <= mouse_pos[0] < BOARD_X + BOARD_WIDTH
            and BOARD_Y <= mouse_pos[1] < BOARD_Y + BOARD_HEIGHT
            and (mode == "pvp" or turn == PLAYER)):
        col = (mouse_pos[0] - BOARD_X) // CELL
        if col in get_valid_locations(board):
            draw_disc(BOARD_X + col * CELL + CELL // 2, BOARD_Y - 28,
                      turn if mode == "pvp" else PLAYER, radius=25)

    screen.blit(BOARD_LAYER, (BOARD_X, BOARD_Y))

    draw_text("CLICK A COLUMN TO DROP YOUR DISC", small_font, MUTED, WIDTH // 2, 875)
    draw_text("R  RESTART", small_font, CYAN, 130, 875)
    draw_text("ESC  MENU", small_font, RED, WIDTH - 130, 875)

    menu_rect = pygame.Rect(28, 35, 105, 38)
    restart_rect = pygame.Rect(WIDTH - 133, 35, 105, 38)
    for rect, label, color in ((menu_rect, "← MENU", CYAN),
                               (restart_rect, "↻ RESTART", PURPLE)):
        hovered = rect.collidepoint(mouse_pos)
        pygame.draw.rect(screen, (45, 42, 88) if hovered else (30, 32, 70),
                         rect, border_radius=12)
        pygame.draw.rect(screen, color, rect, 1, border_radius=12)
        draw_text(label, small_font, WHITE, rect.centerx, rect.centery)

    if game_over:
        draw_result_overlay()
    return menu_rect, restart_rect

# =========================================================
# GAME LOGIC
# =========================================================

def reset_game():
    global board, turn, message, game_over, winner
    global ai_thinking, animating
    board = create_board()
    turn = PLAYER
    message = "PLAYER 1'S TURN" if mode == "pvp" else "YOUR TURN - CHOOSE A COLUMN"
    game_over = False
    winner = None
    ai_thinking = False
    animating = False


def has_won(test_board, piece):
    for r in range(ROWS):
        for c in range(COLS - 3):
            if all(test_board[r][c + i] == piece for i in range(4)):
                return True
    for r in range(ROWS - 3):
        for c in range(COLS):
            if all(test_board[r + i][c] == piece for i in range(4)):
                return True
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            if all(test_board[r + i][c + i] == piece for i in range(4)):
                return True
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            if all(test_board[r - i][c + i] == piece for i in range(4)):
                return True
    return False


async def animate_drop(col, piece):
    global animating, running, page
    row = get_next_open_row(board, col)
    if row is None:
        return False

    x = BOARD_X + col * CELL + CELL // 2
    target_y = BOARD_Y + row * CELL + CELL // 2
    start_y = BOARD_Y - CELL
    duration = 350
    start_time = pygame.time.get_ticks()
    animating = True

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                animating = False
                return False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                page = "menu"  # Return to the main menu after the animation ends.
                animating = False
                return False

        progress = min((pygame.time.get_ticks() - start_time) / duration, 1)
        eased = 1 - (1 - progress) ** 3
        y = start_y + (target_y - start_y) * eased

        draw_game(pygame.mouse.get_pos())
        draw_disc(x, int(y), piece)
        pygame.display.flip()
        await asyncio.sleep(0)

        if progress >= 1:
            break

    drop_piece(board, row, col, piece)
    animating = False
    return True


async def make_move(col):
    global turn, message, game_over, winner, page
    if game_over or ai_thinking or animating or col not in get_valid_locations(board):
        return

    piece = turn
    if not await animate_drop(col, piece):
        return

    if has_won(board, piece):
        winner = piece
        game_over = True
        if mode == "pvp":
            message = "PLAYER 1 WINS! PRESS R" if piece == PLAYER else "PLAYER 2 WINS! PRESS R"
        else:
            message = "YOU WIN! PRESS R" if piece == PLAYER else "AI WINS! PRESS R"
        return

    if not get_valid_locations(board):
        winner = None
        game_over = True
        message = "DRAW! PRESS R TO RESTART"
        return

    turn = AI if piece == PLAYER else PLAYER
    if mode == "pvp":
        message = "PLAYER 1'S TURN" if turn == PLAYER else "PLAYER 2'S TURN"
    else:
        message = "AI IS THINKING..." if turn == AI else "YOUR TURN - CHOOSE A COLUMN"


async def ai_turn():
    global ai_thinking, message, winner, game_over
    if mode != "ai" or turn != AI or game_over or ai_thinking:
        return

    ai_thinking = True
    message = "AI IS THINKING..."
    draw_game(pygame.mouse.get_pos())
    pygame.display.flip()
    start = pygame.time.get_ticks()
    while pygame.time.get_ticks() - start < AI_DELAY:
        await asyncio.sleep(0)

    valid = get_valid_locations(board)
    if not valid:
        winner = None
        game_over = True
        message = "DRAW! PRESS R TO RESTART"
        ai_thinking = False
        return

    try:
        result = minimax(board, AI_DEPTH, -math.inf, math.inf, True, heuristic_id, AI)
    except TypeError:
        result = minimax(board, AI_DEPTH, -math.inf, math.inf, True, heuristic_id)

    col = result[0] if result else None
    if col not in valid:
        col = valid[len(valid) // 2]

    ai_thinking = False
    await make_move(col)

# =========================================================
# MAIN ASYNC LOOP - MENU IS THE FIRST PAGE AFTER LOAD
# =========================================================

async def main():
    global page, mode, heuristic_id, running
    global board, turn, message, game_over, winner

    running = True
    draw_menu(pygame.mouse.get_pos())
    pygame.display.flip()
    await asyncio.sleep(0)

    while running:
        clock.tick(FPS)
        mouse_pos = pygame.mouse.get_pos()

        if page == "menu":
            menu_buttons = draw_menu(mouse_pos)
        elif page == "strategy":
            strategy_buttons = draw_strategy_page(mouse_pos)
        else:
            game_buttons = draw_game(mouse_pos)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if page == "menu":
                        # In browser, keep the game page open rather than quitting.
                        pass
                    elif page == "strategy":
                        page = "menu"
                    else:
                        page = "menu"
                        reset_game()
                elif event.key == pygame.K_r and page in ("pvp", "ai"):
                    reset_game()
                elif page == "strategy" and pygame.K_1 <= event.key <= pygame.K_4:
                    heuristic_id = event.key - pygame.K_0
                    mode = "ai"
                    page = "ai"
                    reset_game()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos

                if page == "menu":
                    one_player, choose_strategy, two_player = menu_buttons
                    if one_player.collidepoint((mx, my)):
                        mode = "ai"
                        heuristic_id = 2  # Desktop menu's PLAY NOW default.
                        page = "ai"
                        reset_game()
                    elif choose_strategy.collidepoint((mx, my)):
                        page = "strategy"
                    elif two_player.collidepoint((mx, my)):
                        mode = "pvp"
                        page = "pvp"
                        reset_game()

                elif page == "strategy":
                    positions, back_rect = strategy_buttons
                    if back_rect.collidepoint((mx, my)):
                        page = "menu"
                    else:
                        for index, rect in enumerate(positions, start=1):
                            if rect.collidepoint((mx, my)):
                                heuristic_id = index
                                mode = "ai"
                                page = "ai"
                                reset_game()
                                break

                else:
                    menu_rect, restart_rect = game_buttons
                    if menu_rect.collidepoint((mx, my)):
                        page = "menu"
                        reset_game()
                    elif restart_rect.collidepoint((mx, my)):
                        reset_game()
                    elif (BOARD_X <= mx < BOARD_X + BOARD_WIDTH
                          and BOARD_Y <= my < BOARD_Y + BOARD_HEIGHT
                          and not game_over and not ai_thinking and not animating
                          and (mode == "pvp" or turn == PLAYER)):
                        col = (mx - BOARD_X) // CELL
                        await make_move(col)

        if not running:
            break

        if page == "ai" and mode == "ai" and turn == AI and not game_over and not ai_thinking:
            await ai_turn()

        await asyncio.sleep(0)

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
