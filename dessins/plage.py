"""La plage : sable ratissé, cordage, bord de mer."""
import math
import random
from math import cos, sin, pi

import pygame

from outils import *


def sand(dst):
    dst.blit(noise(WIDTH, HEIGHT, 260, (226, 200, 150), (243, 222, 178)), (0, 0))
    # Le sable du terrain est ratissé : un coup dans un sens, un coup dans l'autre
    for col in range(26):
        for row in range(16):
            for k in range(6):
                off, wob = (k + .5) * U / 6 + random.uniform(-2, 2), random.uniform(0, 6)
                pts = [(t * U / 8, off + 2.2 * sin(t * .9 + wob)) for t in range(9)]
                if (col + row) % 2:
                    pts = [(y, x) for x, y in pts]
                pts = move(pts, BOARD.left + col * U, BOARD.top + row * U)
                pygame.draw.lines(dst, vary((214, 186, 136), 4), False, move(pts, 2, 3), 6)
                pygame.draw.lines(dst, vary((249, 232, 194), 4), False, pts, 5)
    dst.blit(pygame.transform.gaussian_blur(dst, 3), (0, 0))
    for x, y in scatter(900, 0, 0, WIDTH, HEIGHT):  # Rides du vent en dehors du terrain
        if not BOARD.inflate(40, 40).collidepoint(x, y):
            wob = random.uniform(0, 6)
            pts = [(x + t * 16, y + 5 * sin(t * .5 + wob)) for t in range(random.randint(5, 12))]
            pygame.draw.lines(dst, vary((220, 194, 146), 4), False, pts, 4)
            pygame.draw.lines(dst, vary((246, 228, 188), 4), False, move(pts, 0, -5), 4)
    dst.blit(grains(WIDTH, HEIGHT, [(.02, 176), (.1, 222), (.5, 247), (.38, 255)]), (0, 0), special_flags=pygame.BLEND_RGB_MULT)
    for x, y in scatter(2600, 0, 0, WIDTH, HEIGHT):
        pygame.draw.circle(dst, vary(random.choice([(178, 146, 104), (250, 244, 226), (150, 124, 100)]), 10), (x, y), random.uniform(1.5, 3.4))


def shoreline():
    """Le rivage longe le haut de l'image, puis descend à droite. Liste de (x, y, vers le large x, y), en cases."""
    knots = [(-8, 1.4), (-5, 1.35), (-2, 1.5), (1, 1.28), (4, 1.5), (8, 1.3), (12, 1.58), (16, 1.36), (20, 1.55), (24, 1.32), (27.6, 1.5), (30.2, 2.3), (31.5, 4.2),
             (31.95, 7), (31.6, 10), (32.05, 13), (31.7, 16), (32.2, 19), (31.9, 22), (32.1, 25)]
    line = smooth(knots, 24)[:(len(knots) - 1) * 24]  # La courbe se referme : on jette le dernier morceau
    out = []
    for i in range(1, len(line) - 1):
        dx, dy = line[i + 1][0] - line[i - 1][0], line[i + 1][1] - line[i - 1][1]
        d = math.hypot(dx, dy)
        wave = .05 * sin(i * .21) + .03 * sin(i * .53 + 2)
        out.append((line[i][0] + dy / d * wave, line[i][1] - dx / d * wave, dy / d, -dx / d))
    return out


def sea(dst):
    line = shoreline()

    def region(shift, wobble=0.0):
        pts = [((SIDE + x + nx * (shift + wobble * sin(i * .16 + shift * 9))) * U, (y + ny * (shift + wobble * sin(i * .16 + shift * 9))) * U)
               for i, (x, y, nx, ny) in enumerate(line)]
        return pts + [(WIDTH + 200, HEIGHT + 400), (WIDTH + 200, -300), (-400, -300)]

    wet = layer(WIDTH, HEIGHT)
    pygame.draw.polygon(wet, (150, 112, 66, 120), region(-.36, .02))
    pygame.draw.polygon(wet, (136, 102, 62, 150), region(-.18, .02))
    dst.blit(pygame.transform.gaussian_blur(wet, 9), (0, 0))
    tones = [(206, 226, 204), (158, 216, 204), (112, 200, 196), (74, 180, 186), (46, 158, 174), (32, 138, 160), (26, 122, 148)]
    water = layer(WIDTH, HEIGHT)
    for i in range(60):
        t = i / 59 * (len(tones) - 1)
        k = min(int(t), len(tones) - 2)
        pygame.draw.polygon(water, mix(tones[k], tones[k + 1], t - k), region(i * .042, .012))
    web = layer(WIDTH, HEIGHT)
    for x, y in scatter(2600, 0, 0, WIDTH, HEIGHT):  # Reflets du soleil dans l'eau
        pygame.draw.polygon(web, (236, 255, 246, 58), move(blob(random.uniform(50, 150), random.uniform(26, 66), 2, .2, 7), x, y), random.choice((2, 3, 4)))
    water.blit(clip_to(web, water), (0, 0))
    dst.blit(water, (0, 0))
    foam = layer(WIDTH, HEIGHT)
    for far, spread, n, amount in ((0, .035, 8600, 235), (.34, .05, 4200, 190), (.8, .04, 2500, 150), (1.5, .05, 1500, 110)):
        for _ in range(n):
            i = random.randrange(len(line))
            if far and sin(i * .071 + far * 20) + sin(i * .026 + far * 7) < -.2:
                continue  # Les vagues du large sont coupées
            x, y, nx, ny = line[i]
            d = far + random.gauss(0, spread) + (.03 * sin(i * .2) if far else 0)
            jx, jy = random.uniform(-.06, .06), random.uniform(-.06, .06)
            pygame.draw.circle(foam, (255, 255, 252, amount), ((SIDE + x + nx * d + jx) * U, (y + ny * d + jy) * U), random.uniform(1.5, 8 if far else 10))
    dst.blit(pygame.transform.gaussian_blur(foam, 1), (0, 0))


def rope(length):
    """Cordage horizontal."""
    h = 56
    s = layer(length, h + 12)
    step = 30
    pygame.draw.rect(s, (120, 86, 48), (0, 8, length, h - 4), border_radius=20)
    shape = s.copy()
    for i in range(-2, int(length / step) + 2):
        x = i * step
        strand = smooth([(x, 8), (x + 16, 5), (x + 40, 24), (x + 56, 50), (x + 52, 62), (x + 38, 64), (x + 18, 44), (x + 4, 24)], 4)
        pygame.draw.polygon(s, vary((206, 168, 110), 7), strand)
        pygame.draw.lines(s, (232, 202, 148), False, [(x + 10, 12), (x + 28, 26), (x + 42, 46)], 4)
        pygame.draw.lines(s, (170, 130, 78), False, [(x + 4, 22), (x + 19, 40), (x + 36, 60)], 3)
        pygame.draw.lines(s, (112, 78, 42), False, strand[10:22], 3)
    return relief(clip_to(s, shape), 11, 110, 40)


def post(r=46):
    """Piquet de bois vu du dessus."""
    s = layer(r * 2.4, r * 2.4)
    c = r * 1.2
    pygame.draw.polygon(s, (126, 92, 60), move(blob(r * 2, r * 2, 2, .03), c, c))
    pygame.draw.polygon(s, (206, 172, 124), move(blob(r * 1.72, r * 1.72, 2, .03), c, c))
    for k in range(6):
        d = r * 1.5 - k * r * .25
        pygame.draw.polygon(s, vary((172, 134, 88), 6), move(blob(d, d, 2, .05), c - 2, c + 2), 2)
    for k in range(4):
        a = random.uniform(0, 2 * pi)
        pygame.draw.line(s, (140, 104, 66), (c, c), (c + cos(a) * r * .7, c + sin(a) * r * .7), 2)
    return relief(s, 7, 80, 40)


def fence(dst):
    gap = .32 * U
    ropes = layer(WIDTH, HEIGHT)
    h = rope(BOARD.w + .7 * U)
    v = pygame.transform.rotate(rope(BOARD.h + .7 * U), 90)
    for y in (BOARD.top - gap, BOARD.bottom + gap):
        ropes.blit(h, h.get_rect(center=(BOARD.centerx, y)))
    for x in (BOARD.left - gap, BOARD.right + gap):
        ropes.blit(v, v.get_rect(center=(x, BOARD.centery)))
    stamp(dst, ropes, WIDTH / 2, HEIGHT / 2, height=22, shade=130)
    for i in range(5):
        for y in (BOARD.top - gap, BOARD.bottom + gap):
            stamp(dst, post(), BOARD.left - gap + i * (BOARD.w + 2 * gap) / 4, y, height=40, shade=140)
    for i in (1, 2):
        for x in (BOARD.left - gap, BOARD.right + gap):
            stamp(dst, post(), x, BOARD.top - gap + i * (BOARD.h + 2 * gap) / 3, height=40, shade=140)


def parasol(r, a_, b_, slices=10):
    s = layer(r * 2.1, r * 2.1)
    c = r * 1.05
    for i in range(slices):
        a0, a1 = 2 * pi * i / slices, 2 * pi * (i + 1) / slices
        color = a_ if i % 2 else b_
        rim = [(a0 + (a1 - a0) * t / 12, r * (1 - .075 * sin(pi * t / 12))) for t in range(13)]
        shape = [(c, c)] + [(c + cos(a) * d, c + sin(a) * d) for a, d in rim]
        pygame.draw.polygon(s, color, shape)
        sun = cos((a0 + a1) / 2 + pi * .75)  # Les pans tournés vers le soleil sont plus clairs
        tint = layer(*s.get_size())
        pygame.draw.polygon(tint, (255, 255, 240, round(58 * sun)) if sun > 0 else (60, 40, 70, round(-52 * sun)), shape)
        s.blit(tint, (0, 0))
        pygame.draw.line(s, mix(color, (90, 60, 40), .35), (c, c), (c + cos(a0) * r, c + sin(a0) * r), 4)
    for i in range(slices):
        a = 2 * pi * i / slices
        pygame.draw.circle(s, (250, 246, 232), (c + cos(a) * r * .985, c + sin(a) * r * .985), 8)
    relief(s, 14, 70, 20)
    pygame.draw.circle(s, (196, 120, 30), (c, c), 22)
    pygame.draw.circle(s, (250, 246, 232), (c - 4, c - 4), 13)
    return s


def towel(w, h, colors):
    s = layer(w + 40, h + 60)
    for x in range(22, int(w) + 18, 9):  # Franges
        for y0, y1 in ((34, 8), (h + 26, h + 52)):
            pygame.draw.line(s, (246, 240, 224), (x, y0), (x + random.uniform(-4, 4), y1), 4)
    cloth = layer(w + 40, h + 60)
    area = pygame.Rect(20, 30, w, h)
    pygame.draw.rect(cloth, colors[0], area, border_radius=8)
    y = 30
    while y < h + 10:
        for color, size in ((colors[1], 44), (colors[0], 16), (colors[2], 12), (colors[0], 40)):
            pygame.draw.rect(cloth, color, pygame.Rect(20, y, w, size).clip(area))
            y += size
    for x, y in scatter(int(w * h / 40), 22, 32, w + 14, h + 26):  # Tissu éponge
        pygame.draw.line(cloth, vary(cloth.get_at((int(x), int(y)))[:3], 12), (x, y), (x + 4, y), 2)
    folds = layer(w + 40, h + 60)
    for k in range(3):
        y, slope = h * (.22 + .28 * k) + random.uniform(-20, 20), random.uniform(-70, 70)
        pygame.draw.line(folds, (60, 50, 70, 70), (10, y), (w + 30, y + slope), 16)
        pygame.draw.line(folds, (255, 255, 255, 70), (10, y - 18), (w + 30, y - 18 + slope), 12)
    cloth.blit(clip_to(pygame.transform.gaussian_blur(folds, 9), cloth), (0, 0))
    s.blit(relief(cloth, 8, 60, 30), (0, 0))
    return s


def starfish(r, color):
    s = layer(r * 2.4, r * 2.4)
    c = r * 1.2
    pts = []
    for i in range(10):
        a, d = -pi / 2 + i * pi / 5, r * (random.uniform(.94, 1.04) if i % 2 == 0 else .42)
        pts.append((c + cos(a) * d, c + sin(a) * d))
    pygame.draw.polygon(s, color, smooth(pts, 6))
    relief(s, 8, 90, 50)
    for i in range(5):
        a = -pi / 2 + i * 2 * pi / 5
        for k in range(1, 8):
            d, w = r * k * .115, r * .12 * (1 - k / 8.5)
            pygame.draw.circle(s, mix(color, (255, 240, 214), .6), (c + cos(a) * d, c + sin(a) * d), 4.6 - k * .42)
            for side in (-1, 1):
                pygame.draw.circle(s, mix(color, (255, 240, 214), .4), (c + cos(a) * d - sin(a) * w * side, c + sin(a) * d + cos(a) * w * side), 2.4)
    return s


def scallop(r, color):
    """Coquille Saint-Jacques."""
    s = layer(r * 2.3, r * 2.3)
    cx, base = r * 1.15, r * 2.0
    n = 9
    dark = mix(color, (120, 70, 60), .18)
    pygame.draw.polygon(s, mix(color, (90, 60, 50), .2), [(cx - r * .42, base - r * .28), (cx + r * .42, base - r * .28), (cx + r * .3, base), (cx - r * .3, base)])
    for order in (0, 1):
        for i in range(order, n, 2):
            a = math.radians(-162 + i * 144 / (n - 1))
            tx, ty, w = cx + cos(a) * r * .9, base - r * .2 + sin(a) * r * 1.42, r * .19
            sx, sy = -sin(a) * w, cos(a) * w
            pygame.draw.polygon(s, dark if order else color, [(cx, base), (tx + sx, ty + sy), (tx - sx, ty - sy)])
            pygame.draw.circle(s, dark if order else color, (tx, ty), w)
    lines = layer(*s.get_size())
    for k in (.5, .72, .9):
        pts = [(cx + cos(math.radians(-162 + t * 9)) * r * .95 * k, base - r * .2 * k + sin(math.radians(-162 + t * 9)) * r * 1.48 * k) for t in range(17)]
        pygame.draw.lines(lines, (*mix(color, (255, 255, 250), .5), 190), False, pts, 3)
    s.blit(clip_to(lines, s), (0, 0))
    return relief(s, 7, 80, 50)


def bucket():
    s = layer(300, 300)
    pygame.draw.circle(s, (34, 110, 168), (150, 150), 104)
    pygame.draw.circle(s, (22, 76, 124), (150, 150), 88)
    relief(s, 8, 80, 70)
    sand_ = layer(300, 300)
    pygame.draw.circle(sand_, (222, 194, 144), (152, 153), 80)
    for x, y in scatter(900, 92, 93, 212, 213):
        pygame.draw.circle(sand_, vary((208, 178, 128), 18), (x, y), 2.5)
    s.blit(sand_, (0, 0))
    pygame.draw.arc(s, (246, 244, 236), (38, 34, 224, 190), math.radians(-12), math.radians(192), 10)
    return s


def spade():
    s = layer(380, 130)
    pygame.draw.rect(s, (228, 176, 48), (30, 54, 210, 22), border_radius=10)
    pygame.draw.rect(s, (228, 176, 48), (12, 30, 26, 70), border_radius=12)
    pygame.draw.polygon(s, (240, 190, 60), smooth([(228, 30), (322, 34), (366, 65), (322, 96), (228, 100), (236, 65)], 5))
    relief(s, 8, 90, 60)
    pygame.draw.line(s, (204, 148, 30), (246, 65), (330, 65), 6)
    return s


def flip_flop(color):
    s = layer(120, 270)
    pygame.draw.polygon(s, color, smooth([(60, 10), (98, 40), (100, 110), (88, 170), (92, 230), (60, 258), (30, 232), (34, 170), (22, 110), (24, 42)], 6))
    relief(s, 8, 90, 40)
    for (ax, ay), (bx, by) in (((60, 70), (26, 148)), ((60, 70), (94, 148))):
        pygame.draw.lines(s, (250, 246, 232), False, [(ax, ay), ((ax + bx) / 2 + (bx - ax) * .14, (ay + by) / 2 - 6), (bx, by)], 12)
    pygame.draw.circle(s, (250, 246, 232), (60, 68), 8)
    return s


def palm(r):
    """Palmier vu du dessus."""
    s = layer(r * 2.3, r * 2.3)
    c = r * 1.15
    for i in range(11):
        angle = i * 32.7 * 3 + random.uniform(-6, 6)
        size = r * random.uniform(.84, 1)
        a = math.radians(angle)
        stamp(s, frond(size, r * .30, vary((92, 136, 56), 10), 30, 52, .085), c + cos(a) * size / 2, c - sin(a) * size / 2, angle, 1, 12, 100)
    for k in range(4):
        x, y = c + cos(k * 1.6) * 26, c + sin(k * 1.6) * 26
        nut = layer(80, 80)
        pygame.draw.circle(nut, vary((124, 84, 48), 8), (40, 40), 25)
        stamp(s, relief(nut, 10, 90, 50), x, y, height=8, shade=130)
    return s


def palm_shade(dst, crown, col, row):
    """Ombre du palmier, projetée loin sur le sable car l'arbre est haut."""
    flat = pygame.transform.smoothscale(crown, (crown.get_width() // 2, crown.get_height() // 2))
    white = pygame.Surface((WIDTH // 2, HEIGHT // 2), 0, 32)
    shape = pygame.mask.from_surface(flat, 127).to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))
    white.blit(shape, shape.get_rect(center=((SIDE + col) * U // 2, round(row * U / 2))))
    darken(dst, pygame.transform.smoothscale(pygame.transform.gaussian_blur(white, 4), (WIDTH, HEIGHT)), (188, 180, 192))


def boat():
    """Barque en bois, la proue vers la droite."""
    s = layer(840, 360)

    def hull(k):
        half = [(800 - 40 * k, 0), (700 - 30 * k, 74 - 22 * k), (540, 122 - 22 * k), (300, 132 - 22 * k), (110 + 10 * k, 112 - 20 * k), (44 + 22 * k, 92 - 18 * k)]
        return smooth([(x, 180 - y) for x, y in half] + [(x, 180 + y) for x, y in half[:0:-1]], 6)

    pygame.draw.polygon(s, (244, 240, 228), hull(0))
    pygame.draw.polygon(s, (38, 104, 156), hull(.35))
    relief(s, 9, 80, 40)
    inside = layer(840, 360)
    pygame.draw.polygon(inside, (150, 108, 66), hull(1.1))
    shape = inside.copy()
    for y in range(70, 300, 26):  # Lattes du fond
        pygame.draw.line(inside, (112, 78, 46), (40, y), (800, y), 4)
        pygame.draw.line(inside, (176, 132, 84), (40, y + 5), (800, y + 5), 2)
    for k in range(18):
        pygame.draw.polygon(inside, (30, 18, 10, 12), hull(1.1 + k * .04), 8)
    s.blit(clip_to(inside, shape), (0, 0))
    benches = layer(840, 360)
    for x, w in ((120, 70), (330, 74), (560, 70)):
        half = 108 if x < 500 else 92
        pygame.draw.rect(benches, vary((204, 162, 108), 6), (x, 180 - half, w, 2 * half), border_radius=6)
        for k in (.3, .65):
            pygame.draw.line(benches, (172, 128, 78), (x + w * k, 184 - half), (x + w * k, 176 + half), 3)
    stamp(s, relief(benches, 6, 80, 40), 420, 180, height=14, shade=150)
    oars = layer(840, 360)
    for y, tilt in ((132, 14), (226, -12)):
        pygame.draw.line(oars, (222, 186, 132), (170, y), (600, y + tilt), 13)
        pygame.draw.ellipse(oars, (244, 240, 228), (560, y + tilt - 20, 130, 40))
    stamp(s, relief(oars, 4, 80, 40), 420, 180, height=12, shade=140)
    return s


def sandcastle():
    s = layer(460, 460)
    tone = (222, 186, 130)

    def tower(size, r):
        t = layer(size, size)
        c = size / 2
        pygame.draw.circle(t, tone, (c, c), r)
        relief(t, 12, 80, 40)
        for k in range(8):
            a = 2 * pi * k / 8
            brick = layer(size, size)
            pygame.draw.circle(brick, mix(tone, (255, 240, 206), .35), (c + cos(a) * r * .8, c + sin(a) * r * .8), r * .2)
            t.blit(relief(brick, 4, 80, 30), (0, 0))
        pygame.draw.circle(t, (190, 152, 100), (c, c), r * .52)
        return t

    pygame.draw.polygon(s, (176, 138, 88, 150), move(blob(420, 410, 5, .03), 230, 230))
    s = pygame.transform.gaussian_blur(s, 8)
    walls = layer(460, 460)
    pygame.draw.rect(walls, tone, (80, 80, 300, 300), border_radius=20)
    relief(walls, 12, 80, 40)
    pygame.draw.rect(walls, (200, 162, 108), (128, 128, 204, 204), border_radius=12)
    stamp(s, walls, 230, 230, height=20, shade=110)
    for x, y in ((98, 98), (362, 98), (98, 362), (362, 362)):
        stamp(s, tower(180, 62), x, y, height=26, shade=120)
    stamp(s, tower(220, 72), 230, 230, height=34, shade=130)
    flag = layer(140, 90)
    pygame.draw.polygon(flag, (212, 60, 50), [(10, 12), (120, 40), (10, 66)])
    stamp(s, relief(flag, 5, 70, 40), 290, 222, 14, 1, 26, 110)
    return s


def paint():
    random.seed(5)
    dst = pygame.Surface((WIDTH, HEIGHT), 0, 32)
    sand(dst)
    sea(dst)
    fence(dst)
    for x, y, size in [(.5, 5.6, 140), (1.3, 6.9, 100), (1.2, 12.9, 120), (.2, 14.0, 160), (1.5, 14.9, 90), (14.2, 21.7, 140), (15.6, 21.4, 100), (1.6, 9.2, 60), (12.9, 20.8, 56),
                       (-4.4, 8.2, 170), (-3.2, 7.6, 110), (-4.6, 9.8, 130), (-1.0, 12.6, 80), (-4.5, 13.8, 120), (-4.7, 21.4, 150), (30.7, 6.6, 50), (30.6, 18.9, 60)]:
        put(dst, tuft(size, (104, 114, 62), (196, 198, 124), 110, .012), x, y, height=16, shade=110)  # Oyats
    put(dst, towel(300, 520, [(244, 238, 222), (42, 112, 164), (232, 166, 48)]), -2.6, 17.2, -24, .95, 12)
    put(dst, sandcastle(), -1.6, 10.2, 14, .8, 10, 90)
    put(dst, bucket(), 18.0, 21.0, 20, .92, 40)
    put(dst, spade(), 20.5, 21.15, 24, .95, 14)
    put(dst, flip_flop((36, 128, 124)), 24.4, 20.95, 64, .9, 14)
    put(dst, flip_flop((36, 128, 124)), 25.5, 21.4, 96, .9, 14)
    for x, y, r, a, c in [(1.2, 10.9, 70, 20, (222, 128, 74)), (9.3, 21.1, 86, -14, (206, 110, 84)), (29.0, 20.9, 70, 40, (226, 150, 84)), (3.0, 1.98, 44, 10, (214, 120, 84)), (30.8, 12.4, 56, 70, (222, 128, 74))]:
        put(dst, starfish(r, c), x, y, a, 1, 12)
    for x, y, r, a, c in [(1.3, 3.8, 40, 30, (240, 212, 196)), (6.6, 20.6, 46, 170, (240, 214, 190)), (7.4, 21.4, 36, 30, (214, 168, 160)), (11.2, 21.4, 42, -30, (238, 220, 204)),
                          (22.6, 20.6, 36, 120, (232, 186, 168)), (27.2, 21.3, 42, -10, (240, 218, 200)), (30.7, 15.2, 40, 60, (236, 206, 190)), (8.9, 1.98, 30, 70, (238, 214, 196)),
                          (21.3, 1.99, 34, -40, (228, 184, 168)), (30.5, 9.2, 34, 150, (228, 184, 168)), (-3.6, 12.4, 40, 40, (240, 214, 190)), (-.6, 7.7, 34, 200, (226, 176, 160)), (3.6, 21.3, 38, 10, (236, 206, 190))]:
        put(dst, scallop(r, c), x, y, a, 1, 9)
    put(dst, parasol(2.5 * U, (238, 178, 44), (250, 245, 230)), -.9, 19.2, 8, 1, 80, 120)
    put(dst, boat(), 35.0, 9.4, 76, .95, 34, 120)
    crown = palm(3.3 * U)
    palm_shade(dst, crown, 2.6, 4.9)
    put(dst, crown, -3.6, 2.2, height=30, shade=110)
    return pygame.transform.smoothscale(dst, (WIDTH // 2, HEIGHT // 2))
