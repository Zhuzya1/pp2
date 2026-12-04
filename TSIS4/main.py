import json
import os
import sys
import pygame

from config import *
from db import init_db, save_session, get_top10
from game import SnakeGame

SETTINGS_PATH = os.path.join(os.path.dirname(__file__), "settings.json")


def load_settings():
    defaults = {"snake_color": [0, 200, 0], "grid_overlay": True, "sound": True}
    if os.path.exists(SETTINGS_PATH):
        try:
            with open(SETTINGS_PATH, "r") as f:
                data = json.load(f)
            defaults.update(data)
        except (json.JSONDecodeError, OSError):
            pass
    return defaults


def save_settings(s):
    with open(SETTINGS_PATH, "w") as f:
        json.dump(s, f, indent=2)


def draw_text(screen, text, font, color, center):
    surf = font.render(text, True, color)
    screen.blit(surf, surf.get_rect(center=center))


def button(screen, rect, text, font, mouse, click):
    hover = rect.collidepoint(mouse)
    color = (90, 90, 90) if hover else (60, 60, 60)
    pygame.draw.rect(screen, color, rect, border_radius=8)
    pygame.draw.rect(screen, WHITE, rect, 2, border_radius=8)
    draw_text(screen, text, font, WHITE, rect.center)
    return hover and click


def main():
    pygame.init()
    pygame.display.set_caption("Snake — TSIS 4")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()

    title_font = pygame.font.SysFont("Arial", 40, bold=True)
    button_font = pygame.font.SysFont("Arial", 24)
    small_font = pygame.font.SysFont("Arial", 18)

    settings = load_settings()
    init_db()

    state = "menu"
    username = ""
    game = None

    # Colors for settings picker
    color_options = [
        (0, 200, 0), (0, 120, 255), (240, 220, 0),
        (255, 100, 0), (180, 0, 255), (255, 255, 255),
    ]

    running = True
    while running:
        dt = clock.tick(FPS)
        mouse = pygame.mouse.get_pos()
        clicked = False
        keys = []

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                clicked = True
            elif e.type == pygame.KEYDOWN:
                keys.append(e.key)

        screen.fill((15, 15, 20))

        # ---------------- MAIN MENU ----------------
        if state == "menu":
            draw_text(screen, "SNAKE", title_font, WHITE, (WIDTH // 2, 70))

            # Username input
            draw_text(screen, "Username:", button_font, WHITE,
                      (WIDTH // 2, 150))
            input_rect = pygame.Rect(WIDTH // 2 - 180, 175, 360, 45)
            pygame.draw.rect(screen, (40, 40, 40), input_rect, border_radius=6)
            pygame.draw.rect(screen, WHITE, input_rect, 2, border_radius=6)
            draw_text(screen, username if username else "_",
                      button_font, WHITE, input_rect.center)

            for k in keys:
                if k == pygame.K_BACKSPACE:
                    username = username[:-1]
                elif k == pygame.K_RETURN:
                    pass
                elif 32 <= k <= 126 and len(username) < 20:
                    username += chr(k)

            play_rect = pygame.Rect(WIDTH // 2 - 130, 250, 260, 50)
            lb_rect = pygame.Rect(WIDTH // 2 - 130, 315, 260, 50)
            set_rect = pygame.Rect(WIDTH // 2 - 130, 380, 260, 50)
            quit_rect = pygame.Rect(WIDTH // 2 - 130, 445, 260, 50)

            if button(screen, play_rect, "Play", button_font, mouse, clicked):
                if username.strip():
                    game = SnakeGame(screen, username.strip(), settings)
                    state = "game"
                else:
                    draw_text(screen, "Enter a username first!",
                              small_font, RED, (WIDTH // 2, 510))
            if button(screen, lb_rect, "Leaderboard", button_font, mouse, clicked):
                state = "leaderboard"
            if button(screen, set_rect, "Settings", button_font, mouse, clicked):
                state = "settings"
            if button(screen, quit_rect, "Quit", button_font, mouse, clicked):
                running = False

        # ---------------- GAME ----------------
        elif state == "game":
            for k in keys:
                if k == pygame.K_ESCAPE:
                    state = "menu"
                else:
                    game.handle_key(k)

            game.update()
            game.draw()

            if game.game_over and not game.game_over_handled:
                save_session(game.username, game.score, game.level)
                game.personal_best = max(game.personal_best, game.score)
                game.game_over_handled = True
                state = "gameover"

        # ---------------- GAME OVER ----------------
        elif state == "gameover":
            draw_text(screen, "GAME OVER", title_font, RED,
                      (WIDTH // 2, 100))
            draw_text(screen, f"Score: {game.score}", button_font, WHITE,
                      (WIDTH // 2, 190))
            draw_text(screen, f"Level reached: {game.level}",
                      button_font, WHITE, (WIDTH // 2, 230))
            draw_text(screen, f"Personal best: {game.personal_best}",
                      button_font, YELLOW, (WIDTH // 2, 270))

            retry_rect = pygame.Rect(WIDTH // 2 - 130, 340, 260, 50)
            menu_rect = pygame.Rect(WIDTH // 2 - 130, 405, 260, 50)
            if button(screen, retry_rect, "Retry", button_font, mouse, clicked):
                game = SnakeGame(screen, username, settings)
                state = "game"
            if button(screen, menu_rect, "Main Menu", button_font, mouse, clicked):
                state = "menu"

        # ---------------- LEADERBOARD ----------------
        elif state == "leaderboard":
            draw_text(screen, "TOP 10", title_font, WHITE,
                      (WIDTH // 2, 60))
            try:
                rows = get_top10()
            except Exception as ex:
                rows = []
                draw_text(screen, f"DB error: {ex}", small_font, RED,
                          (WIDTH // 2, 110))

            headers = ["#", "Player", "Score", "Level", "Date"]
            xs = [80, 160, 380, 520, 640]
            for h, x in zip(headers, xs):
                draw_text(screen, h, small_font, YELLOW, (x, 130))

            for i, (rank, name, score, level, when) in enumerate(rows):
                y = 165 + i * 30
                date_str = when.strftime("%Y-%m-%d") if when else "-"
                values = [str(rank), name, str(score), str(level), date_str]
                for v, x in zip(values, xs):
                    draw_text(screen, v, small_font, WHITE, (x, y))

            back_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT - 70, 200, 45)
            if button(screen, back_rect, "Back", button_font, mouse, clicked):
                state = "menu"

        # ---------------- SETTINGS ----------------
        elif state == "settings":
            draw_text(screen, "SETTINGS", title_font, WHITE,
                      (WIDTH // 2, 60))

            # Grid toggle
            grid_rect = pygame.Rect(WIDTH // 2 - 150, 140, 300, 45)
            grid_label = f"Grid overlay: {'ON' if settings['grid_overlay'] else 'OFF'}"
            if button(screen, grid_rect, grid_label, button_font, mouse, clicked):
                settings["grid_overlay"] = not settings["grid_overlay"]

            # Sound toggle
            snd_rect = pygame.Rect(WIDTH // 2 - 150, 200, 300, 45)
            snd_label = f"Sound: {'ON' if settings['sound'] else 'OFF'}"
            if button(screen, snd_rect, snd_label, button_font, mouse, clicked):
                settings["sound"] = not settings["sound"]

            # Snake color
            draw_text(screen, "Snake color:", button_font, WHITE,
                      (WIDTH // 2, 280))
            for i, c in enumerate(color_options):
                r = pygame.Rect(WIDTH // 2 - 240 + i * 80, 305, 60, 60)
                pygame.draw.rect(screen, c, r, border_radius=6)
                cur = tuple(settings["snake_color"]) == c
                pygame.draw.rect(screen, YELLOW if cur else WHITE, r,
                                 3 if cur else 1, border_radius=6)
                if clicked and r.collidepoint(mouse):
                    settings["snake_color"] = list(c)

            save_rect = pygame.Rect(WIDTH // 2 - 130, HEIGHT - 120, 260, 50)
            if button(screen, save_rect, "Save & Back", button_font,
                      mouse, clicked):
                save_settings(settings)
                state = "menu"

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()