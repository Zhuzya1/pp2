"""
TSIS 3: Racer Game — Advanced Driving, Leaderboard & Power-Ups
Entry point - handles the main game loop and screen transitions.
"""
import pygame
import sys

from persistence import Persistence
from racer import RacerGame
from ui import UI, ScreenState


def main():
    pygame.init()
    pygame.display.set_caption("TSIS 3 Racer")
    
    # --- ИНИЦИАЛИЗАЦИЯ МУЗЫКИ ---
    pygame.mixer.init()
    # ВАЖНО: название файла должно точно совпадать с тем, что в папке!
    pygame.mixer.music.load("The Neighbourhood - Reflections (mp3teca.com).mp3")
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)   # -1 = играть по кругу

    screen = pygame.display.set_mode((480, 720))
    clock = pygame.time.Clock()

    persistence = Persistence()
    settings = persistence.load_settings()
    ui = UI(screen, settings)
    game = RacerGame(screen, settings, persistence)

    state = ScreenState.MENU
    username = ""

    while True:
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                persistence.save_settings(settings)
                pygame.quit()
                sys.exit()

        if state == ScreenState.MENU:
            action = ui.draw_menu(events)
            if action == "play":
                username = ui.ask_username()
                if username:
                    game.reset(username)
                    state = ScreenState.PLAYING
            elif action == "leaderboard":
                state = ScreenState.LEADERBOARD
            elif action == "settings":
                state = ScreenState.SETTINGS
            elif action == "quit":
                persistence.save_settings(settings)
                pygame.quit()
                sys.exit()

        elif state == ScreenState.SETTINGS:
            action = ui.draw_settings(events, settings)
            if action == "back":
                persistence.save_settings(settings)
                state = ScreenState.MENU

        elif state == ScreenState.LEADERBOARD:
            action = ui.draw_leaderboard(events, persistence.load_leaderboard())
            if action == "back":
                state = ScreenState.MENU

        elif state == ScreenState.PLAYING:
            result = game.update(events)
            if result == "game_over":
                state = ScreenState.GAME_OVER

        elif state == ScreenState.GAME_OVER:
            action = ui.draw_game_over(events, game)
            if action == "retry":
                game.reset(username)
                state = ScreenState.PLAYING
            elif action == "menu":
                state = ScreenState.MENU

        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()