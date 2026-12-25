
import pygame
import subprocess
import sys
from pathlib import Path

# =====================================
# INITIALIZATION
# =====================================

pygame.init()

WIDTH = 900
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Connect Four | Main Menu")

clock = pygame.time.Clock()

BASE_DIR = Path(__file__).resolve().parent

# =====================================
# COLORS
# =====================================

BG = (12, 18, 35)
WHITE = (245, 247, 255)
BLUE = (50, 110, 220)
RED = (240, 75, 85)
GREEN = (35, 155, 115)
MUTED = (155, 170, 195)
DARK = (24, 39, 68)

# =====================================
# FONTS
# =====================================

title_font = pygame.font.SysFont("arial", 62, bold=True)
subtitle_font = pygame.font.SysFont("arial", 23)
button_font = pygame.font.SysFont("arial", 25, bold=True)
small_font = pygame.font.SysFont("arial", 17)


# =====================================
# BUTTON
# =====================================

def draw_button(rect, text, color):

    mouse_pos = pygame.mouse.get_pos()
    hovered = rect.collidepoint(mouse_pos)

    button_color = color

    if hovered:
        button_color = tuple(
            min(value + 25, 255) for value in color
        )

    pygame.draw.rect(
        screen,
        (5, 9, 20),
        rect.move(0, 7),
        border_radius=18
    )

    pygame.draw.rect(
        screen,
        button_color,
        rect,
        border_radius=18
    )

    label = button_font.render(text, True, WHITE)

    screen.blit(
        label,
        label.get_rect(center=rect.center)
    )


# =====================================
# MENU SCREEN
# =====================================

def draw_menu():

    screen.fill(BG)

    # Background decoration
    pygame.draw.circle(screen, DARK, (80, 80), 110)
    pygame.draw.circle(screen, DARK, (820, 620), 130)

    # Title
    title = title_font.render(
        "CONNECT FOUR",
        True,
        WHITE
    )

    screen.blit(
        title,
        title.get_rect(center=(WIDTH // 2, 110))
    )

    subtitle = subtitle_font.render(
        "Think. Connect. Win.",
        True,
        MUTED
    )

    screen.blit(
        subtitle,
        subtitle.get_rect(center=(WIDTH // 2, 165))
    )

    # Decorative board
    board_rect = pygame.Rect(345, 210, 210, 110)

    pygame.draw.rect(
        screen,
        (28, 48, 85),
        board_rect,
        border_radius=15
    )

    for row in range(2):
        for col in range(4):

            color = BLUE if (row + col) % 2 == 0 else RED

            pygame.draw.circle(
                screen,
                color,
                (375 + col * 50, 238 + row * 50),
                16
            )

    # Instruction
    instruction = subtitle_font.render(
        "CHOOSE YOUR GAME MODE",
        True,
        WHITE
    )

    screen.blit(
        instruction,
        instruction.get_rect(center=(450, 375))
    )

    # Buttons
    one_player = pygame.Rect(250, 415, 400, 65)
    choose_strategy = pygame.Rect(250, 500, 400, 65)
    two_player = pygame.Rect(250, 585, 400, 65)

    draw_button(one_player, "1 PLAYER  |  PLAY NOW", GREEN)
    draw_button(choose_strategy, "CHOOSE AI STRATEGY", BLUE)
    draw_button(two_player, "2 PLAYERS", RED)

    return one_player, choose_strategy, two_player


# =====================================
# LAUNCH GAME
# =====================================

def launch_game(filename, heuristic_id=None):

    game_path = BASE_DIR / filename

    if not game_path.is_file():
        print("Game file not found:", game_path)
        return

    print("Launching:", filename)

    command = [sys.executable, str(game_path)]

    # Pass default H4 selection to Human vs AI
    if heuristic_id is not None:
        command.append(str(heuristic_id))

    try:
        subprocess.run(
            command,
            cwd=str(BASE_DIR),
            check=False
        )

        print("Game closed. Returning to menu.")

    except Exception as error:
        print("Launch error:", error)


# =====================================
# MAIN LOOP
# =====================================

def main():

    running = True

    while running:

        one_player, choose_strategy, two_player = draw_menu()

        pygame.display.flip()

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    if one_player.collidepoint(event.pos):
                        launch_game("human_vs_ai.py", heuristic_id=4)

                    elif choose_strategy.collidepoint(event.pos):
                        launch_game("human_vs_ai.py")

                    elif two_player.collidepoint(event.pos):
                        launch_game("main.py")

        clock.tick(60)

    pygame.quit()
    sys.exit()


# =====================================
# START
# =====================================

if __name__ == "__main__":
    main()
