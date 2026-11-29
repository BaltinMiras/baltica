import pygame, sys

pygame.init()
W, H, BAR = 800, 600, 40  # window size, toolbar height
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Paint")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Verdana", 14)

WHITE = (255, 255, 255)
canvas = pygame.Surface((W, H))  # keeps the finished drawing
canvas.fill(WHITE)
COLORS = [(0, 0, 0), (255, 0, 0), (0, 160, 0), (0, 0, 255), (255, 200, 0), (160, 0, 200)]
swatches = [pygame.Rect(10 + i * 36, 5, 30, 30) for i in range(len(COLORS))]
SHAPES = ("rect", "circle")
tool, color, size = "pencil", COLORS[0], 4
start = last = None


def draw_shape(surf, a, b):
    # draw rectangle or circle between press point a and current point b
    if tool == "rect":
        pygame.draw.rect(surf, color, (min(a[0], b[0]), min(a[1], b[1]), abs(a[0] - b[0]), abs(a[1] - b[1])), size)
    else:
        r = int(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5)  # radius = distance to cursor
        pygame.draw.circle(surf, color, a, r, size)


while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        if e.type == pygame.KEYDOWN:  # tool selection
            tool = {pygame.K_p: "pencil", pygame.K_r: "rect",
                    pygame.K_c: "circle", pygame.K_e: "eraser"}.get(e.key, tool)
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if e.pos[1] < BAR:  # click on toolbar -> color selection
                for r, c in zip(swatches, COLORS):
                    if r.collidepoint(e.pos):
                        color = c
                        if tool == "eraser":
                            tool = "pencil"
            else:
                start = last = e.pos
        if e.type == pygame.MOUSEMOTION and start:
            if tool == "pencil":
                pygame.draw.line(canvas, color, last, e.pos, size)
                pygame.draw.circle(canvas, color, e.pos, size // 2)
            elif tool == "eraser":  # eraser = white brush
                pygame.draw.line(canvas, WHITE, last, e.pos, 20)
                pygame.draw.circle(canvas, WHITE, e.pos, 10)
            last = e.pos
        if e.type == pygame.MOUSEBUTTONUP and e.button == 1 and start:
            if tool in SHAPES:  # commit shape to canvas on release
                draw_shape(canvas, start, e.pos)
            start = None

    screen.blit(canvas, (0, 0))
    if start and tool in SHAPES:  # live preview while dragging
        draw_shape(screen, start, pygame.mouse.get_pos())

    pygame.draw.rect(screen, (220, 220, 220), (0, 0, W, BAR))
    for r, c in zip(swatches, COLORS):
        pygame.draw.rect(screen, c, r)
        if c == color:
            pygame.draw.rect(screen, (80, 80, 80), r.inflate(6, 6), 2)
    screen.blit(font.render(f"{tool}  |  P pencil  R rect  C circle  E eraser", True, (0, 0, 0)), (250, 12))

    pygame.display.update()
    clock.tick(120)
