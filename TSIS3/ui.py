import pygame, sys
from persistence import OPTIONS, load_board, save_settings

pygame.font.init()
W, H = 400, 600
BIG = pygame.font.SysFont("Verdana", 30, bold=True)
MID = pygame.font.SysFont("Verdana", 20)
MONO = pygame.font.SysFont("consolas,couriernew,monospace", 16)
clock = pygame.time.Clock()


def text(screen, font, s, center):
    img = font.render(s, True, (255, 255, 255))
    screen.blit(img, img.get_rect(center=center))


def choose(screen, title, labels, lines=(), y0=200, gap=60):
    """Generic screen: title, info lines and vertical buttons. Returns index of the clicked button."""
    rects = [pygame.Rect(0, 0, 240, 44) for _ in labels]
    for i, r in enumerate(rects):
        r.center = (W // 2, y0 + i * gap)
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for i, r in enumerate(rects):
                    if r.collidepoint(e.pos):
                        return i
        screen.fill((30, 30, 40))
        text(screen, BIG, title, (W // 2, 60))
        for i, s in enumerate(lines):
            text(screen, MONO, s, (W // 2, 120 + i * 26))
        mouse = pygame.mouse.get_pos()
        for r, s in zip(rects, labels):  # button turns lighter under the mouse
            pygame.draw.rect(screen, (90, 90, 140) if r.collidepoint(mouse) else (60, 60, 100), r, border_radius=8)
            text(screen, MID, s, r.center)
        pygame.display.update()
        clock.tick(30)


def menu(screen):
    return ["play", "board", "settings", "quit"][choose(screen, "RACER", ["Play", "Leaderboard", "Settings", "Quit"])]


def ask_name(screen, name=""):
    """Username entry before the game starts."""
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_RETURN and name.strip():
                    return name.strip()
                elif e.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                elif e.unicode and e.unicode.isprintable() and len(name) < 12:
                    name += e.unicode
        screen.fill((30, 30, 40))
        text(screen, BIG, "Your name", (W // 2, 120))
        box = pygame.Rect(0, 0, 260, 50)
        box.center = (W // 2, 250)
        pygame.draw.rect(screen, (255, 255, 255), box, 2, border_radius=6)
        text(screen, MID, name + "_", box.center)
        text(screen, MONO, "Type a name and press Enter", (W // 2, 320))
        pygame.display.update()
        clock.tick(30)


def settings_screen(screen, s):
    """Sound toggle, car color and difficulty. Every click changes the dict and saves settings.json."""
    while True:
        i = choose(screen, "Settings", [f"Sound: {'ON' if s['sound'] else 'OFF'}", f"Car: {s['car_color']}",
                                        f"Difficulty: {s['difficulty']}", "Back"])
        if i == 3:
            return
        if i == 0:
            s["sound"] = not s["sound"]
        else:
            key = "car_color" if i == 1 else "difficulty"
            opts = OPTIONS[key]
            s[key] = opts[(opts.index(s[key]) + 1) % len(opts)]  # next option in the list
        save_settings(s)


def game_over(screen, stats):
    title = "Finish!" if stats["finished"] else "Game Over"
    lines = [f"Score:    {stats['score']}", f"Distance: {stats['distance']} m", f"Coins:    {stats['coins']}"]
    return ["retry", "menu"][choose(screen, title, ["Retry", "Main Menu"], lines, y0=300)]


def leaderboard_screen(screen):
    rows = load_board()
    lines = [f"{'#':>2} {'Name':<12} {'Score':>6} {'Dist':>6}"]
    lines += [f"{i + 1:>2} {r['name']:<12} {r['score']:>6} {r['distance']:>5}m" for i, r in enumerate(rows)]
    if not rows:
        lines.append("No scores yet")
    choose(screen, "Top 10", ["Back"], lines, y0=540)
