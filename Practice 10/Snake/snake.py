import pygame, random, sys

pygame.init()
CELL, COLS, ROWS = 20, 30, 30  # grid cell size and grid dimensions
screen = pygame.display.set_mode((COLS * CELL, ROWS * CELL))
pygame.display.set_caption("Snake")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Verdana", 16)


def is_wall(p):
    # border cells of the grid are walls
    return p[0] in (0, COLS - 1) or p[1] in (0, ROWS - 1)


def new_food(snake):
    # pick random cell that is not a wall and not on the snake
    while True:
        p = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
        if not is_wall(p) and p not in snake:
            return p


def cell(p, color):
    pygame.draw.rect(screen, color, (p[0] * CELL, p[1] * CELL, CELL - 1, CELL - 1))


snake = [(15, 15), (14, 15), (13, 15)]  # head first
d = (1, 0)
food = new_food(snake)
score, level, speed = 0, 1, 7

while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        if e.type == pygame.KEYDOWN:
            nd = {pygame.K_UP: (0, -1), pygame.K_DOWN: (0, 1),
                  pygame.K_LEFT: (-1, 0), pygame.K_RIGHT: (1, 0)}.get(e.key)
            if nd and nd != (-d[0], -d[1]):  # forbid 180 degree turn
                d = nd

    head = (snake[0][0] + d[0], snake[0][1] + d[1])

    # hit a wall (leaving the playing area) or itself -> game over
    if is_wall(head) or head in snake:
        screen.fill((0, 0, 0))
        txt = font.render(f"Game Over  |  Score: {score}  Level: {level}", True, (255, 255, 255))
        screen.blit(txt, txt.get_rect(center=(COLS * CELL // 2, ROWS * CELL // 2)))
        pygame.display.update()
        pygame.time.wait(2000)
        pygame.quit(); sys.exit()

    snake.insert(0, head)
    if head == food:
        score += 1
        food = new_food(snake)
        if score % 3 == 0:  # next level every 3 foods
            level += 1
            speed += 2      # snake gets faster
    else:
        snake.pop()

    screen.fill((20, 20, 20))
    for x in range(COLS):  # draw walls
        cell((x, 0), (90, 90, 90)); cell((x, ROWS - 1), (90, 90, 90))
    for y in range(ROWS):
        cell((0, y), (90, 90, 90)); cell((COLS - 1, y), (90, 90, 90))
    cell(food, (255, 0, 0))
    for i, p in enumerate(snake):
        cell(p, (0, 255, 0) if i == 0 else (0, 170, 0))

    # score and level counters on the top wall
    screen.blit(font.render(f"Score: {score}", True, (255, 255, 255)), (30, 0))
    screen.blit(font.render(f"Level: {level}", True, (255, 255, 255)), (COLS * CELL - 120, 0))

    pygame.display.update()
    clock.tick(speed)
