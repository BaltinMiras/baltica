import pygame, sys

pygame.init()
W, H, BAR = 800, 600, 40
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Paint")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Verdana", 14)

WHITE = (255, 255, 255)
canvas = pygame.Surface((W, H))
canvas.fill(WHITE)
COLORS = [(255, 0, 0), (0, 160, 0), (0, 0, 255),
          (255, 200, 0), (0, 0, 0), WHITE]
swatches = [pygame.Rect(10 + i * 36, 5, 30, 30) for i in range(len(COLORS))]
KEYS = {pygame.K_p: "pencil", pygame.K_e: "eraser", pygame.K_d: "rect", pygame.K_c: "circle",
        pygame.K_s: "square", pygame.K_t: "right", pygame.K_q: "equilateral", pygame.K_h: "rhombus"}
COLOR_KEYS = {pygame.K_r: (255, 0, 0), pygame.K_g: (0, 160, 0),
              pygame.K_b: (0, 0, 255), pygame.K_y: (255, 200, 0),
              pygame.K_k: (0, 0, 0), pygame.K_w: WHITE}
SHAPES = ("rect", "circle", "square", "right", "equilateral", "rhombus")
tool, color, size = "pencil", COLORS[0], 4
start = last = None


def points(a, b):
    # polygon vertices for each shape, from press point a to cursor b
    (x1, y1), (x2, y2) = a, b
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    if tool == "rect":
        return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
    if tool == "square":  # equal sides = bigger of the two drag distances
        s = max(abs(x2 - x1), abs(y2 - y1))
        sx, sy = (1 if x2 >= x1 else -1), (1 if y2 >= y1 else -1)
        return [(x1, y1), (x1 + sx * s, y1), (x1 + sx * s, y1 + sy * s), (x1, y1 + sy * s)]
    if tool == "right":  # right angle at (x1, y2)
        return [(x1, y1), (x1, y2), (x2, y2)]
    if tool == "equilateral":  # base on the cursor's y, height = side * sqrt(3) / 2
        return [(x1, y2), (x2, y2), (mx, y2 - abs(x2 - x1) * 3 ** 0.5 / 2)]
    if tool == "rhombus":  # diamond inscribed in the dragged box
        return [(mx, y1), (x2, my), (mx, y2), (x1, my)]


def draw_shape(surf, a, b):
    if tool == "circle":
        pygame.draw.circle(surf, color, a, int(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5), size)
    else:
        pygame.draw.polygon(surf, color, points(a, b), size)


while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        if e.type == pygame.KEYDOWN:
            if e.key in COLOR_KEYS:
                color = COLOR_KEYS[e.key]
                if tool == "eraser":
                    tool = "pencil"
            else:
                tool = KEYS.get(e.key, tool)
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if e.pos[1] < BAR:  # toolbar click -> color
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
            elif tool == "eraser":
                pygame.draw.line(canvas, WHITE, last, e.pos, 20)
                pygame.draw.circle(canvas, WHITE, e.pos, 10)
            last = e.pos
        if e.type == pygame.MOUSEBUTTONUP and e.button == 1 and start:
            if tool in SHAPES:
                draw_shape(canvas, start, e.pos)
            start = None

    screen.blit(canvas, (0, 0))
    if start and tool in SHAPES:  # live preview
        draw_shape(screen, start, pygame.mouse.get_pos())

    pygame.draw.rect(screen, (220, 220, 220), (0, 0, W, BAR))
    for r, c in zip(swatches, COLORS):
        pygame.draw.rect(screen, c, r)
        if c == color:
            pygame.draw.rect(screen, (80, 80, 80), r.inflate(6, 6), 2)
    screen.blit(font.render(f"{tool} | P pen E erase D rect C circle S square | R red G green B blue Y yellow K black W white",
                            True, (0, 0, 0)), (250, 13))

    pygame.display.update()
    clock.tick(120)
