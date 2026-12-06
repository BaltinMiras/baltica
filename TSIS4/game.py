import pygame, random, math, array, sys
from config import CELL, COLS, ROWS

pygame.font.init()
FOOD_LIFETIME, POISON_LIFETIME, POWER_LIFETIME = 5000, 8000, 8000  # ms on the field
EFFECT_TIME = 5000                                                 # ms for speed / slow power-ups
FOOD_COLORS = {1: (0, 200, 255), 2: (255, 165, 0), 3: (255, 0, 0)}  # weight -> color
POISON_COLOR = (110, 0, 0)
POWERS = {"speed": ((255, 220, 0), "+"), "slow": ((0, 150, 255), "-"), "shield": ((220, 220, 220), "O")}
POWER_NAMES = {"speed": "Speed boost", "slow": "Slow motion", "shield": "Shield (until hit)"}


def is_wall(p):
    return p[0] in (0, COLS - 1) or p[1] in (0, ROWS - 1)


def spawn(kind, blocked, weight=1):
    # item on a random inner cell that is not in the 'blocked' set (walls are never inner cells)
    while True:
        p = (random.randint(1, COLS - 2), random.randint(1, ROWS - 2))
        if p not in blocked:
            return {"kind": kind, "pos": p, "weight": weight, "born": pygame.time.get_ticks()}


def connected(snake, obstacles):
    # flood fill from the head: every free cell must stay reachable (no trap, no closed pocket)
    free = {(x, y) for x in range(1, COLS - 1) for y in range(1, ROWS - 1)} - obstacles
    seen, stack = {snake[0]}, [snake[0]]
    while stack:
        x, y = stack.pop()
        for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if p in free and p not in seen:
                seen.add(p); stack.append(p)
    return len(seen) == len(free)


def new_obstacles(snake, n, avoid):
    # n random wall blocks: not on snake / items, not close to the head, never trapping the snake
    obs, hx, hy = set(), snake[0][0], snake[0][1]
    for _ in range(500):
        if len(obs) == n:
            break
        p = (random.randint(1, COLS - 2), random.randint(1, ROWS - 2))
        if p in snake or p in avoid or abs(p[0] - hx) + abs(p[1] - hy) < 7:
            continue
        if connected(snake, obs | {p}):
            obs.add(p)
    return obs


def beep(freq, ms):
    # tiny generated sound, no audio files needed
    try:
        n = 22050 * ms // 1000
        return pygame.mixer.Sound(buffer=array.array("h", [int(8000 * math.sin(2 * math.pi * freq * i / 22050)) for i in range(n)]))
    except pygame.error:
        return None


def run(screen, settings, best):
    """One game. Returns {"score", "level"} when the game is over."""
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Verdana", 16)
    small = pygame.font.SysFont("Verdana", 14, bold=True)
    color = tuple(settings["snake_color"])
    body_color = tuple(c * 2 // 3 for c in color)  # body is a darker shade of the head
    on = settings["sound"]
    s_eat, s_bad = beep(880, 80), beep(180, 250)

    def play(snd):
        if on and snd:
            snd.play()

    def cell(p, c):
        pygame.draw.rect(screen, c, (p[0] * CELL, p[1] * CELL, CELL - 1, CELL - 1))

    def item(it, c, label, lc=(0, 0, 0)):
        cell(it["pos"], c)
        img = small.render(label, True, lc)
        screen.blit(img, img.get_rect(center=(it["pos"][0] * CELL + CELL // 2, it["pos"][1] * CELL + CELL // 2)))

    def taken():  # every cell where a new item must not appear
        return set(snake) | obstacles | {i["pos"] for i in (food, poison, power) if i}

    def blocked(p):
        return is_wall(p) or p in obstacles or p in snake

    snake = [(15, 15), (14, 15), (13, 15)]
    d = (1, 0)
    obstacles, score, level, grow = set(), 0, 1, 0
    food = spawn("food", set(snake), random.choice([1, 1, 2, 3]))
    poison = power = None
    effect, effect_until = None, 0
    now = pygame.time.get_ticks()
    next_poison, next_power = now + 4000, now + 6000  # when the next poison / power-up may appear

    while True:
        now = pygame.time.get_ticks()
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if e.type == pygame.KEYDOWN:
                nd = {pygame.K_UP: (0, -1), pygame.K_DOWN: (0, 1),
                      pygame.K_LEFT: (-1, 0), pygame.K_RIGHT: (1, 0)}.get(e.key)
                if nd and nd != (-d[0], -d[1]):
                    d = nd

        if effect in ("speed", "slow") and now >= effect_until:
            effect = None  # timed power-up ended

        head = (snake[0][0] + d[0], snake[0][1] + d[1])
        if blocked(head):  # wall, obstacle block or own body
            if effect == "shield":  # shield absorbs one hit: the snake turns away instead of dying
                effect = None
                play(s_bad)
                for nd in ((d[1], d[0]), (-d[1], -d[0])):  # the two perpendicular directions
                    h = (snake[0][0] + nd[0], snake[0][1] + nd[1])
                    if not blocked(h):
                        d, head = nd, h
                        break
                else:
                    return {"score": score, "level": level}  # nowhere to turn
            else:
                play(s_bad)
                return {"score": score, "level": level}

        snake.insert(0, head)
        if head == food["pos"]:
            score += food["weight"]   # heavier food = more points
            grow += food["weight"]    # ...and more growth
            play(s_eat)
            old, level = level, score // 5 + 1
            if level > old and level >= 3:  # new level (from level 3): new random obstacle blocks
                obstacles = new_obstacles(snake, min(4 + 2 * (level - 3), 24), taken())
            food = spawn("food", taken(), random.choice([1, 1, 2, 3]))
        elif now - food["born"] > FOOD_LIFETIME:
            food = spawn("food", taken(), random.choice([1, 1, 2, 3]))  # timer expired

        if grow > 0:
            grow -= 1                 # keep tail -> snake grows
        else:
            snake.pop()

        # poison: appears randomly, shortens the snake by 2, game over if length <= 1
        if poison and head == poison["pos"]:
            del snake[-2:]
            poison, next_poison = None, now + random.randint(4000, 9000)
            play(s_bad)
            if len(snake) <= 1:
                return {"score": score, "level": level}
        elif poison and now - poison["born"] > POISON_LIFETIME:
            poison, next_poison = None, now + random.randint(4000, 9000)
        elif poison is None and now >= next_poison:
            poison = spawn("poison", taken())

        # power-ups: only one on the field, disappears after 8 s
        if power and head == power["pos"]:
            effect, effect_until = power["kind"], now + EFFECT_TIME  # shield has no timer
            power, next_power = None, now + random.randint(5000, 10000)
            play(s_eat)
        elif power and now - power["born"] > POWER_LIFETIME:
            power, next_power = None, now + random.randint(5000, 10000)
        elif power is None and now >= next_power:
            power = spawn(random.choice(list(POWERS)), taken())

        # draw
        screen.fill((20, 20, 20))
        if settings["grid"]:
            for x in range(0, COLS * CELL, CELL):
                pygame.draw.line(screen, (40, 40, 40), (x, 0), (x, ROWS * CELL))
            for y in range(0, ROWS * CELL, CELL):
                pygame.draw.line(screen, (40, 40, 40), (0, y), (COLS * CELL, y))
        for x in range(COLS):
            cell((x, 0), (90, 90, 90)); cell((x, ROWS - 1), (90, 90, 90))
        for y in range(ROWS):
            cell((0, y), (90, 90, 90)); cell((COLS - 1, y), (90, 90, 90))
        for o in obstacles:
            cell(o, (170, 120, 70))
        item(food, FOOD_COLORS[food["weight"]], "")
        if poison:
            item(poison, POISON_COLOR, "x", (255, 255, 255))
        if power:
            item(power, POWERS[power["kind"]][0], POWERS[power["kind"]][1])
        for i, p in enumerate(snake):
            cell(p, color if i == 0 else body_color)

        best = max(best, score)  # personal best updates live
        white = (255, 255, 255)
        screen.blit(font.render(f"Score: {score}", True, white), (30, 0))
        screen.blit(font.render(f"Best: {best}", True, white), (230, 0))
        screen.blit(font.render(f"Level: {level}", True, white), (COLS * CELL - 120, 0))
        if effect:
            left = f" {(effect_until - now) / 1000:.1f}s" if effect != "shield" else ""
            screen.blit(font.render(POWER_NAMES[effect] + left, True, white), (30, (ROWS - 1) * CELL))

        pygame.display.update()
        fps = min(7 + 2 * (level - 1), 20)  # speed grows with the level
        fps *= {"speed": 1.5, "slow": 0.5}.get(effect, 1)
        clock.tick(max(3, int(fps)))
