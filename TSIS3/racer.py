import pygame, random, math, array, sys

pygame.font.init()
W, H = 400, 600
LANES, LANE_W = 4, 100
FONT = pygame.font.SysFont("Verdana", 16, bold=True)
N = 10  # traffic gets faster every N coin points (rule from Practice 11)

CAR_COLORS = {"blue": (0, 100, 255), "red": (220, 40, 40), "green": (0, 180, 60), "yellow": (240, 200, 0)}
TRAFFIC = [(180, 0, 120), (0, 160, 160), (240, 240, 240), (150, 75, 0)]
COINS = {1: ((205, 127, 50), 9), 2: ((192, 192, 192), 12), 5: ((255, 215, 0), 15)}  # weight -> color, radius
# kind -> (width, height, color)
KINDS = {"barrier": (70, 22, (255, 120, 0)), "mbarrier": (80, 22, (255, 230, 0)),
         "oil": (64, 44, (15, 15, 15)), "pothole": (34, 34, (25, 20, 15)),
         "bump": (100, 14, (190, 190, 120)), "strip": (100, 70, (0, 220, 255)),
         "nitro": (30, 30, (255, 140, 0)), "shield": (30, 30, (0, 200, 255)), "repair": (30, 30, (0, 210, 0))}
CRASH = {"car", "barrier", "pothole", "mbarrier"}  # hitting these ends the run (unless shielded)
OBST = CRASH | {"oil"}                             # obstacles that block a lane
SLOW = {"oil": 2000, "bump": 1000}                 # kind -> slow-down time (ms)
BOOST = {"strip": 1500}                            # kind -> boost time (ms)
POWER = ("nitro", "shield", "repair")
DIFF = {"easy": (5, 0.7, 2000), "normal": (6, 1.0, 3000), "hard": (7, 1.4, 4000)}  # speed, traffic multiplier, finish (m)


def car_image(color):
    img = pygame.Surface((40, 70), pygame.SRCALPHA)
    pygame.draw.rect(img, color, (0, 0, 40, 70), border_radius=8)
    pygame.draw.rect(img, (200, 230, 255), (6, 14, 28, 16))  # windshield
    return img


class Thing(pygame.sprite.Sprite):
    """Anything on the road: traffic car, obstacle, road event, coin or power-up."""

    def __init__(self, kind, x, weight=1):
        super().__init__()
        self.kind, self.weight, self.born = kind, weight, pygame.time.get_ticks()
        if kind == "car":
            self.image = car_image(random.choice(TRAFFIC))
        elif kind == "coin":
            color, r = COINS[weight]
            self.image = pygame.Surface((2 * r, 2 * r), pygame.SRCALPHA)
            pygame.draw.circle(self.image, color, (r, r), r)
        else:
            w, h, color = KINDS[kind]
            self.image = pygame.Surface((w, h), pygame.SRCALPHA)
            if kind in POWER:  # colored circle with a letter: N / S / R
                pygame.draw.circle(self.image, color, (15, 15), 15)
                txt = FONT.render(kind[0].upper(), True, (0, 0, 0))
                self.image.blit(txt, txt.get_rect(center=(15, 15)))
            elif kind in ("oil", "pothole"):
                pygame.draw.ellipse(self.image, color, (0, 0, w, h))
            else:
                self.image.fill(color)
        self.x0 = min(max(x, 100), W - 100) if kind == "mbarrier" else x
        self.rect = self.image.get_rect(midbottom=(self.x0, 0))
        self.y = float(self.rect.bottom)  # float y, because speeds are not whole numbers

    def update(self, v, extra, now):
        self.y += v + (extra * 0.5 if self.kind == "car" else 0)  # traffic is faster after coins
        self.rect.bottom = int(self.y)
        if self.kind == "mbarrier":  # moving barrier swings left-right
            self.rect.centerx = int(self.x0 + 60 * math.sin(now / 400))
        # leave the screen / power-up timeout (8 s)
        if self.rect.top > H or (self.kind in POWER and now - self.born > 8000):
            self.kill()


def spawn(things, player, kind, weight=1):
    """Add an object above the screen, only if the spot is safe."""
    lane = random.randrange(LANES)
    t = Thing(kind, lane * LANE_W + LANE_W // 2, weight)
    if kind in OBST:
        blocked = {s.rect.centerx // LANE_W for s in things if s.kind in OBST and s.rect.top < 250}
        if lane in blocked or len(blocked) >= 2:
            return  # keep at least 2 lanes free -> a safe path always exists
    if any(t.rect.inflate(0, 120).colliderect(s.rect) for s in things):
        return  # do not stack objects
    if t.rect.inflate(60, 300).colliderect(player.rect):
        return  # never spawn on top of the player
    things.add(t)


def beep(freq, ms):
    # tiny generated sound, so no audio files are needed
    try:
        n = 22050 * ms // 1000
        return pygame.mixer.Sound(buffer=array.array("h", [int(8000 * math.sin(2 * math.pi * freq * i / 22050)) for i in range(n)]))
    except pygame.error:
        return None


def play(snd, on):
    if on and snd:
        snd.play()


def run(screen, settings):
    """One race. Returns dict: score, distance, coins, finished."""
    clock = pygame.time.Clock()
    base, mult, finish = DIFF[settings["difficulty"]]
    on = settings["sound"]
    s_coin, s_power, s_crash = beep(880, 100), beep(1300, 150), beep(140, 350)

    player = pygame.sprite.Sprite()
    player.image = car_image(CAR_COLORS[settings["car_color"]])
    player.rect = player.image.get_rect(midbottom=(W // 2, H - 10))
    things = pygame.sprite.Group()
    coins = bonus = line_y = 0
    dist = 0.0
    power, power_until, slow_until, boost_until = None, 0, 0, 0
    next_event = pygame.time.get_ticks() + 5000

    while True:
        now = pygame.time.get_ticks()
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
        k = pygame.key.get_pressed()
        if k[pygame.K_LEFT] and player.rect.left > 0:
            player.rect.x -= 6
        if k[pygame.K_RIGHT] and player.rect.right < W:
            player.rect.x += 6

        # world speed: oil/bump slow it, nitro and boost strip speed it up
        if power == "nitro" and now >= power_until:
            power = None
        v = base * (0.5 if now < slow_until else 1) * (1.6 if power == "nitro" else 1) * (1.4 if now < boost_until else 1)
        dist += v * 0.1

        # difficulty scaling: more traffic and obstacles the farther the player goes
        dens = min(2.5, mult * (1 + dist / 1000))
        if random.random() < 0.010 * dens:
            spawn(things, player, "car")
        if random.random() < 0.008 * dens:
            spawn(things, player, random.choice(["barrier", "oil", "pothole"]))
        if random.random() < 0.017:
            spawn(things, player, "coin", random.choice([1, 1, 1, 2, 2, 5]))
        # only one power-up at a time: none on the road and none active
        if power is None and not any(t.kind in POWER for t in things) and random.random() < 0.002:
            spawn(things, player, random.choice(POWER))
        if now >= next_event:  # occasional road event
            spawn(things, player, random.choice(["mbarrier", "bump", "strip"]))
            next_event = now + random.randint(5000, 9000)

        things.update(v, coins // N, now)

        crashed = False
        for t in pygame.sprite.spritecollide(player, things, False, pygame.sprite.collide_rect_ratio(0.85)):
            if t.kind == "coin":
                coins += t.weight
                t.kill(); play(s_coin, on)
            elif t.kind in POWER:
                bonus += 50
                t.kill(); play(s_power, on)
                if t.kind == "repair":  # instantly clears the nearest obstacle ahead
                    ahead = [s for s in things if s.kind in OBST and s.rect.bottom < player.rect.top]
                    if ahead:
                        max(ahead, key=lambda s: s.rect.bottom).kill()
                elif t.kind == "nitro":
                    power, power_until = "nitro", now + 4000
                else:
                    power = "shield"
            elif t.kind in CRASH:
                if power == "shield":  # shield takes one hit
                    power = None
                    t.kill(); play(s_crash, on)
                else:
                    crashed = True
            elif t.kind in SLOW:
                slow_until = now + SLOW[t.kind]
            elif t.kind in BOOST:
                boost_until = now + BOOST[t.kind]

        # draw road, objects, player
        screen.fill((60, 60, 60))
        line_y = (line_y + v) % 80
        for x in (LANE_W, 2 * LANE_W, 3 * LANE_W):
            for y in range(-80, H, 80):
                pygame.draw.rect(screen, (200, 200, 200), (x - 2, y + line_y, 4, 40))
        things.draw(screen)
        screen.blit(player.image, player.rect)
        if power == "shield":
            pygame.draw.rect(screen, (0, 200, 255), player.rect.inflate(12, 12), 3, border_radius=10)

        # HUD: score = coins * 10 + distance + power-up bonuses
        score = coins * 10 + int(dist) + bonus
        if power == "nitro":
            p = f"Nitro {(power_until - now) / 1000:.1f}s"
        else:
            p = "Shield (until hit)" if power == "shield" else "No power-up"
        for i, s in enumerate((f"Score: {score}", f"Dist: {int(dist)} m", f"Left: {max(0, finish - int(dist))} m", p)):
            screen.blit(FONT.render(s, True, (255, 255, 255)), (8, 8 + i * 20))
        t = FONT.render(f"Coins: {coins}", True, (255, 255, 255))
        screen.blit(t, (W - t.get_width() - 8, 8))
        pygame.display.update()
        clock.tick(60)

        if crashed or dist >= finish:
            if crashed:
                play(s_crash, on); pygame.time.wait(400)
            else:
                bonus += 500  # finish bonus
            return {"score": coins * 10 + int(dist) + bonus, "distance": int(dist), "coins": coins, "finished": not crashed}
