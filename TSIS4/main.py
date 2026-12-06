import pygame, sys
pygame.mixer.pre_init(22050, -16, 1)  # mono 16-bit, matches generated sounds
pygame.init()

import config, db, game

W, H = config.COLS * config.CELL, config.ROWS * config.CELL
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Snake")
clock = pygame.time.Clock()
BIG = pygame.font.SysFont("Verdana", 36, bold=True)
MID = pygame.font.SysFont("Verdana", 20)
MONO = pygame.font.SysFont("consolas,couriernew,monospace", 18)
PRESETS = [("green", [0, 255, 0]), ("blue", [0, 150, 255]), ("yellow", [255, 220, 0]),
           ("pink", [255, 105, 180]), ("white", [255, 255, 255])]


def text(font, s, center, color=(255, 255, 255)):
    img = font.render(s, True, color)
    screen.blit(img, img.get_rect(center=center))


def make_buttons(labels, y0, gap):
    rects = [pygame.Rect(0, 0, 260, 44) for _ in labels]
    for i, r in enumerate(rects):
        r.center = (W // 2, y0 + i * gap)
    return rects


def draw_buttons(rects, labels):
    mouse = pygame.mouse.get_pos()
    for r, s in zip(rects, labels):  # button is lighter under the mouse
        pygame.draw.rect(screen, (90, 90, 140) if r.collidepoint(mouse) else (60, 60, 100), r, border_radius=8)
        text(MID, s, r.center)


def clicked(rects, e):
    # index of the button hit by a left click, else None
    if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
        for i, r in enumerate(rects):
            if r.collidepoint(e.pos):
                return i


def choose(title, labels, lines=(), y0=220, gap=60):
    """Generic screen: title, text lines, vertical buttons. Returns index of the clicked button."""
    rects = make_buttons(labels, y0, gap)
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if clicked(rects, e) is not None:
                return clicked(rects, e)
        screen.fill((30, 30, 40))
        text(BIG, title, (W // 2, 60))
        for i, s in enumerate(lines):
            text(MONO, s, (W // 2, 120 + i * 28))
        draw_buttons(rects, labels)
        pygame.display.update()
        clock.tick(30)


def menu(name):
    """Main menu with the username typed on the keyboard. Returns (next state, username)."""
    labels, states = ["Play", "Leaderboard", "Settings", "Quit"], ["play", "board", "settings", "quit"]
    rects = make_buttons(labels, 290, 60)
    msg = ""
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                msg = ""  # hide the warning as soon as the player types
                if e.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                elif e.unicode and e.unicode.isprintable() and len(name) < 20:
                    name += e.unicode
            i = clicked(rects, e)
            if i == 0 and not name.strip():
                msg = "Enter a username first"
            elif i is not None:
                return states[i], name.strip()
        screen.fill((30, 30, 40))
        text(BIG, "SNAKE", (W // 2, 60))
        text(MONO, "Username:", (W // 2, 120))
        box = pygame.Rect(0, 0, 320, 44)
        box.center = (W // 2, 165)
        pygame.draw.rect(screen, (255, 255, 255), box, 2, border_radius=6)
        text(MID, name + "_", box.center)
        text(MONO, msg, (W // 2, 215), (255, 90, 90))
        draw_buttons(rects, labels)
        pygame.display.update()
        clock.tick(30)


def settings_screen(s):
    """Grid, sound and snake color. 'Save & Back' writes settings.json."""
    colors = [c for _, c in PRESETS]
    while True:
        cname = next((n for n, c in PRESETS if c == s["snake_color"]), "custom")
        i = choose("Settings", [f"Grid: {'ON' if s['grid'] else 'OFF'}", f"Sound: {'ON' if s['sound'] else 'OFF'}",
                                f"Snake color: {cname}", "Save & Back"], y0=200)
        if i == 0:
            s["grid"] = not s["grid"]
        elif i == 1:
            s["sound"] = not s["sound"]
        elif i == 2:
            k = colors.index(s["snake_color"]) if s["snake_color"] in colors else -1
            s["snake_color"] = list(colors[(k + 1) % len(colors)])  # next preset
        else:
            config.save_settings(s)
            return


def leaderboard_screen():
    rows = db.top10()
    if rows is None:
        lines = ["Database unavailable", "check PostgreSQL and config.py"]
    else:
        lines = [f"{'#':>2} {'Name':<14}{'Score':>6} {'Lv':>3}  {'Date':<10}"]
        lines += [f"{i + 1:>2} {r[0][:14]:<14}{r[1]:>6} {r[2]:>3}  {r[3]:%Y-%m-%d}" for i, r in enumerate(rows)]
        if not rows:
            lines.append("No scores yet")
    choose("Top 10", ["Back"], lines, y0=540)


def game_over(stats, best, saved):
    lines = [f"Score: {stats['score']}", f"Level: {stats['level']}", f"Personal best: {best}"]
    if not saved:
        lines.append("(database offline - result not saved)")
    return ["retry", "menu"][choose("Game Over", ["Retry", "Main Menu"], lines, y0=340)]


settings = config.load_settings()  # saved preferences are applied from the start
name, best, state = "", 0, "menu"

while True:
    if state == "menu":
        state, name = menu(name)
    elif state == "board":
        leaderboard_screen()
        state = "menu"
    elif state == "settings":
        settings_screen(settings)
        state = "menu"
    elif state == "play":
        best = db.personal_best(name)  # personal best is fetched at game start
        state = "retry"
    elif state == "retry":
        stats = game.run(screen, settings, best)
        saved = db.save_result(name, stats["score"], stats["level"])  # auto-save after game over
        best = max(best, stats["score"])
        state = game_over(stats, best, saved)  # "retry" or "menu"
    else:  # quit
        pygame.quit(); sys.exit()
