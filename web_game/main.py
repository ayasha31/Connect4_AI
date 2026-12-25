
import asyncio
import pygame

pygame.init()

# Window settings
WIDTH = 760
HEIGHT = 730
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Connect Four")

# Colors
BACKGROUND = (13, 19, 38)
PANEL = (25, 35, 62)
WHITE = (245, 247, 255)
RED = (255, 83, 105)
BLUE = (65, 145, 255)

# Fonts
title_font = pygame.font.SysFont("arial", 55, bold=True)
button_font = pygame.font.SysFont("arial", 28)
small_font = pygame.font.SysFont("arial", 18)

clock = pygame.time.Clock()

# Game state
game_mode = "menu"


def draw_text(text, font, color, x, y):
    image = font.render(text, True, color)
    rect = image.get_rect(center=(x, y))
    screen.blit(image, rect)


def draw_button(text, rect, color):
    pygame.draw.rect(screen, color, rect, border_radius=14)
    pygame.draw.rect(screen, WHITE, rect, 2, border_radius=14)
    draw_text(text, button_font, WHITE, rect.centerx, rect.centery)


def draw_menu():
    screen.fill(BACKGROUND)

    draw_text("CONNECT FOUR", title_font, WHITE, WIDTH // 2, 170)
    draw_text("Choose your game mode", small_font, WHITE, WIDTH // 2, 240)

    pvp_button = pygame.Rect(180, 320, 400, 75)
    ai_button = pygame.Rect(180, 430, 400, 75)

    draw_button("PLAYER VS PLAYER", pvp_button, (35, 105, 190))
    draw_button("HUMAN VS AI", ai_button, (120, 65, 170))

    draw_text("RED vs BLUE", button_font, RED, WIDTH // 2, 565)
    draw_text("Connect Four - Browser Edition", small_font, WHITE,
              WIDTH // 2, 640)

    return pvp_button, ai_button


async def main():
    global game_mode

    running = True

    while running:
        screen.fill(BACKGROUND)

        pvp_button, ai_button = draw_menu()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if pvp_button.collidepoint(event.pos):
                    game_mode = "pvp"
                    print("Player vs Player selected")

                elif ai_button.collidepoint(event.pos):
                    game_mode = "ai"
                    print("Human vs AI selected")

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        pygame.display.flip()
        await asyncio.sleep(0)

    pygame.quit()


asyncio.run(main())
