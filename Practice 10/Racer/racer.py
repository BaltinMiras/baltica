import pygame, random, sys

pygame.init()
W, H = 400, 600
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Racer")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Verdana", 20)
SPEED = 5  # speed of enemies, coins and road lines


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((40, 70))
        self.image.fill((0, 100, 255))
        self.rect = self.image.get_rect(midbottom=(W // 2, H - 10))

    def update(self):
        # move with arrow keys, stay inside the road
        k = pygame.key.get_pressed()
        if k[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= 6
        if k[pygame.K_RIGHT] and self.rect.right < W:
            self.rect.x += 6


class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((40, 70))
        self.image.fill((200, 0, 0))
        self.rect = self.image.get_rect()
        self.reset()

    def reset(self):
        # respawn above the screen at a random x
        self.rect.midbottom = (random.randint(20, W - 20), 0)

    def update(self):
        self.rect.y += SPEED
        if self.rect.top > H:
            self.reset()


class Coin(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((24, 24), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (255, 215, 0), (12, 12), 12)
        self.rect = self.image.get_rect(midbottom=(random.randint(20, W - 20), 0))

    def update(self):
        self.rect.y += SPEED
        if self.rect.top > H:
            self.kill()  # missed coin leaves the screen


player, enemy = Player(), Enemy()
enemies = pygame.sprite.Group(enemy)
coins = pygame.sprite.Group()
all_sprites = pygame.sprite.Group(player, enemy)
score, line_y = 0, 0

while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit(); sys.exit()

    # randomly spawn a coin (~1 per second at 60 FPS)
    if random.random() < 0.017:
        c = Coin()
        coins.add(c); all_sprites.add(c)

    all_sprites.update()

    # collect coins touched by the player
    score += len(pygame.sprite.spritecollide(player, coins, True))

    # crash into enemy -> game over
    if pygame.sprite.spritecollideany(player, enemies):
        screen.fill((200, 0, 0))
        txt = font.render(f"Game Over  |  Coins: {score}", True, (255, 255, 255))
        screen.blit(txt, txt.get_rect(center=(W // 2, H // 2)))
        pygame.display.update()
        pygame.time.wait(2000)
        pygame.quit(); sys.exit()

    # draw road with scrolling center line
    screen.fill((60, 60, 60))
    line_y = (line_y + SPEED) % 80
    for y in range(-80, H, 80):
        pygame.draw.rect(screen, (255, 255, 255), (W // 2 - 3, y + line_y, 6, 40))
    all_sprites.draw(screen)

    # coin counter in the top right corner
    txt = font.render(f"Coins: {score}", True, (255, 255, 255))
    screen.blit(txt, (W - txt.get_width() - 10, 10))

    pygame.display.update()
    clock.tick(60)
