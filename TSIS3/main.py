import pygame, sys
pygame.mixer.pre_init(22050, -16, 1)  # mono 16-bit, matches generated sounds
pygame.init()
screen = pygame.display.set_mode((400, 600))
pygame.display.set_caption("Racer")

import ui, racer, persistence

settings = persistence.load_settings()  # saved preferences are applied from the start
name = ""
state = "menu"

while True:
    if state == "menu":
        state = ui.menu(screen)
    elif state == "board":
        ui.leaderboard_screen(screen)
        state = "menu"
    elif state == "settings":
        ui.settings_screen(screen, settings)
        state = "menu"
    elif state == "play":
        name = ui.ask_name(screen, name)  # asked once before the game starts
        state = "retry"
    elif state == "retry":
        stats = racer.run(screen, settings)
        persistence.add_score(name, stats["score"], stats["distance"])
        state = ui.game_over(screen, stats)  # "retry" or "menu"
    else:  # quit
        pygame.quit(); sys.exit()
