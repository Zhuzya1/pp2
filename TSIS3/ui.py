"""All Pygame menus/screens: Main Menu, Settings, Game Over, Leaderboard."""
import pygame
from enum import Enum

from persistence import Persistence

SCREEN_W = 480
SCREEN_H = 720

CAR_COLORS = ["red", "blue", "green", "yellow", "purple", "white"]
DIFFICULTIES = ["easy", "normal", "hard"]


class ScreenState(Enum):
    MENU = 1
    SETTINGS = 2
    LEADERBOARD = 3
    PLAYING = 4
    GAME_OVER = 5


class Button:
    def __init__(self, rect, label, font):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.font = font

    def draw(self, screen, mouse_pos):
        hover = self.rect.collidepoint(mouse_pos)
        color = (90, 90, 160) if hover else (60, 60, 110)
        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        pygame.draw.rect(screen, (200, 200, 200), self.rect, 2, border_radius=8)
        txt = self.font.render(self.label, True, (240, 240, 240))
        screen.blit(txt, txt.get_rect(center=self.rect.center))

    def clicked(self, event):
        return (event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and self.rect.collidepoint(event.pos))


class UI:
    def __init__(self, screen, settings):
        self.screen = screen
        self.settings = settings
        self.title_font = pygame.font.SysFont("arial", 40, bold=True)
        self.btn_font = pygame.font.SysFont("arial", 22)
        self.small_font = pygame.font.SysFont("arial", 18)
        self.smaller_font = pygame.font.SysFont("arial", 15)
        self.menu_buttons = [
            Button((140, 240, 200, 50), "Play", self.btn_font),
            Button((140, 300, 200, 50), "Leaderboard", self.btn_font),
            Button((140, 360, 200, 50), "Settings", self.btn_font),
            Button((140, 420, 200, 50), "Quit", self.btn_font),
        ]

    # ---------- Main Menu ----------
    def draw_menu(self, events):
        self.screen.fill((35, 35, 45))
        title = self.title_font.render("TSIS 3 Racer", True, (240, 240, 240))
        self.screen.blit(title, title.get_rect(center=(SCREEN_W // 2, 140)))

        mouse = pygame.mouse.get_pos()
        for b in self.menu_buttons:
            b.draw(self.screen, mouse)
        for b, action in zip(self.menu_buttons,
                             ["play", "leaderboard", "settings", "quit"]):
            for e in events:
                if b.clicked(e):
                    return action
        return None

    # ---------- Username entry ----------
    def ask_username(self):
        text = ""
        active = True
        clock = pygame.time.Clock()
        while active:
            self.screen.fill((35, 35, 45))
            title = self.title_font.render("Enter your name", True, (240, 240, 240))
            self.screen.blit(title, title.get_rect(center=(SCREEN_W // 2, 180)))
            box = pygame.Rect(120, 260, 240, 50)
            pygame.draw.rect(self.screen, (60, 60, 90), box, border_radius=6)
            pygame.draw.rect(self.screen, (200, 200, 200), box, 2, border_radius=6)
            txt = self.btn_font.render(text or "|", True, (240, 240, 240))
            self.screen.blit(txt, (box.x + 12, box.y + 12))

            hint = self.small_font.render(
                "Press ENTER to start, ESC to cancel", True, (180, 180, 180))
            self.screen.blit(hint, hint.get_rect(center=(SCREEN_W // 2, 340)))

            pygame.display.flip()
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    return None
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_RETURN and text.strip():
                        return text.strip()[:12]
                    elif e.key == pygame.K_ESCAPE:
                        return None
                    elif e.key == pygame.K_BACKSPACE:
                        text = text[:-1]
                    elif len(text) < 12 and e.unicode.isprintable():
                        text += e.unicode
            clock.tick(60)
        return None

    # ---------- Settings ----------
    def draw_settings(self, events, settings):
        self.screen.fill((35, 35, 45))
        title = self.title_font.render("Settings", True, (240, 240, 240))
        self.screen.blit(title, title.get_rect(center=(SCREEN_W // 2, 80)))

        mouse = pygame.mouse.get_pos()
        # Sound toggle
        sound_btn = Button((160, 160, 160, 40),
                           f"Sound: {'ON' if settings['sound'] else 'OFF'}",
                           self.btn_font)
        sound_btn.draw(self.screen, mouse)

        # Car color
        color_label = self.small_font.render("Car color:", True, (240, 240, 240))
        self.screen.blit(color_label, (40, 240))
        color_buttons = []
        for i, c in enumerate(CAR_COLORS):
            r = pygame.Rect(40 + i * 65, 270, 55, 40)
            color_buttons.append((c, r))
            pygame.draw.rect(self.screen, {"red": (220, 60, 60),
                                           "blue": (60, 120, 220),
                                           "green": (60, 180, 90),
                                           "yellow": (230, 200, 60),
                                           "purple": (160, 80, 200),
                                           "white": (240, 240, 240)}[c], r,
                             border_radius=6)
            if settings["car_color"] == c:
                pygame.draw.rect(self.screen, (255, 255, 0), r, 3, border_radius=6)

        # Difficulty
        diff_label = self.small_font.render("Difficulty:", True, (240, 240, 240))
        self.screen.blit(diff_label, (40, 350))
        diff_buttons = []
        for i, d in enumerate(DIFFICULTIES):
            r = pygame.Rect(40 + i * 130, 380, 110, 40)
            diff_buttons.append((d, r))
            selected = settings["difficulty"] == d
            color = (90, 90, 160) if selected else (60, 60, 110)
            pygame.draw.rect(self.screen, color, r, border_radius=6)
            pygame.draw.rect(self.screen, (200, 200, 200), r, 2, border_radius=6)
            txt = self.small_font.render(d.capitalize(), True, (240, 240, 240))
            self.screen.blit(txt, txt.get_rect(center=r.center))

        back_btn = Button((160, 600, 160, 45), "Back", self.btn_font)
        back_btn.draw(self.screen, mouse)

        for e in events:
            if sound_btn.clicked(e):
                settings["sound"] = not settings["sound"]
                if settings["sound"]:
                    pygame.mixer.music.unpause()
                else:
                    pygame.mixer.music.pause()
            if back_btn.clicked(e):
                return "back"
            for c, r in color_buttons:
                if (e.type == pygame.MOUSEBUTTONDOWN and e.button == 1
                        and r.collidepoint(e.pos)):
                    settings["car_color"] = c
            for d, r in diff_buttons:
                if (e.type == pygame.MOUSEBUTTONDOWN and e.button == 1
                        and r.collidepoint(e.pos)):
                    settings["difficulty"] = d
        return None

    # ---------- Leaderboard ----------
    def draw_leaderboard(self, events, board):
        self.screen.fill((35, 35, 45))
        title = self.title_font.render("Top 10", True, (240, 240, 240))
        self.screen.blit(title, title.get_rect(center=(SCREEN_W // 2, 60)))

        y = 120
        if not board:
            msg = self.small_font.render("No scores yet.", True, (200, 200, 200))
            self.screen.blit(msg, msg.get_rect(center=(SCREEN_W // 2, y)))
        for i, entry in enumerate(board, 1):
            line = f"{i:>2}. {entry['name']:<12} {entry['score']:>5}  ({entry.get('distance', 0)}m)"
            txt = self.small_font.render(line, True, (240, 240, 240))
            self.screen.blit(txt, (40, y))
            y += 32

        back_btn = Button((160, 640, 160, 45), "Back", self.btn_font)
        back_btn.draw(self.screen, pygame.mouse.get_pos())
        for e in events:
            if back_btn.clicked(e):
                return "back"
        return None

    # ---------- Game Over ----------
    def draw_game_over(self, events, game):
        self.screen.fill((35, 35, 45))
        title = self.title_font.render(
            "Finished!" if game.finished else "Game Over",
            True, (250, 220, 100))
        self.screen.blit(title, title.get_rect(center=(SCREEN_W // 2, 140)))

        lines = [
            f"Score: {game.score}",
            f"Distance: {int(game.distance)} m",
            f"Coins: {game.coins}",
        ]
        for i, line in enumerate(lines):
            txt = self.btn_font.render(line, True, (240, 240, 240))
            self.screen.blit(txt, txt.get_rect(center=(SCREEN_W // 2, 260 + i * 40)))

        retry = Button((80, 480, 140, 50), "Retry", self.btn_font)
        menu = Button((260, 480, 140, 50), "Menu", self.btn_font)
        mouse = pygame.mouse.get_pos()
        retry.draw(self.screen, mouse)
        menu.draw(self.screen, mouse)

        for e in events:
            if retry.clicked(e):
                return "retry"
            if menu.clicked(e):
                return "menu"
        return None