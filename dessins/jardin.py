"""Le jardin : pelouse tondue, muret de pierres sèches, potager tout autour."""
import math
import random
from math import cos, sin, pi

import pygame

from outils import *

WHITE_PETAL, YOLK = (244, 243, 234), (226, 168, 34)


def soil(dst):
    dst.blit(noise(WIDTH, HEIGHT, 90, (74, 52, 36), (104, 76, 52)), (0, 0))
    dst.blit(grains(WIDTH, HEIGHT, [(.1, 190), (.2, 225), (.6, 255), (.1, 255)]), (0, 0), special_flags=pygame.BLEND_RGB_MULT)
    ridges = pygame.Surface((WIDTH, HEIGHT), 0, 32)
    for k in range(0, WIDTH + HEIGHT, 62):  # Sillons du jardinier
        pts = [(k - y + 9 * sin(y / 90 + k), y) for y in range(0, HEIGHT + 40, 40)]
        pygame.draw.lines(ridges, (255, 255, 255), False, pts, 20)
    darken(dst, pygame.transform.gaussian_blur(ridges, 9), (186, 178, 172))
    for x, y in scatter(5200, 0, 0, WIDTH, HEIGHT):  # Mottes
        r = random.uniform(4, 13)
        c = vary((92, 66, 45), 14)
        pygame.draw.circle(dst, mix(c, (20, 12, 8), .55), (x + 2, y + 3), r)
        pygame.draw.circle(dst, c, (x, y), r * .9)


def lawn(dst, area, checker=True):
    pygame.draw.rect(dst, (66, 108, 42), area)
    dst.set_clip(area)
    total = round(area.w * area.h / U / U * 360)
    for i in range(total):
        x = random.uniform(area.left - 10, area.right + 10)
        y = random.uniform(area.top - 10, area.bottom + 20)
        # Damier de tonte : l'herbe est couchée dans un sens ou dans l'autre
        light = checker and (int((x - area.left) // U) + int((y - area.top) // U)) % 2
        c = mix((54, 96, 36), (112, 156, 62), i / total * .7 + random.uniform(0, .3))
        if light:
            c = mix(c, (186, 208, 96), .24)
        angle = math.radians(random.gauss(-68 if light else -112, 20))
        size = random.uniform(16, 34)
        pygame.draw.line(dst, vary(c, 7), (x, y), (x + cos(angle) * size, y + sin(angle) * size), random.choice((2, 3, 3, 4)))
    dst.blit(noise(area.w, area.h, 420, (222, 226, 214), (255, 255, 255)), area, special_flags=pygame.BLEND_RGB_MULT)
    dst.set_clip(None)


def daisy(size=30, petals=13, petal=WHITE_PETAL, heart=YOLK):
    s = layer(size * 2.2, size * 2.2)
    c = size * 1.1
    for i in range(petals):
        a = 2 * pi * i / petals + random.uniform(-.1, .1)
        tip = (c + cos(a) * size, c + sin(a) * size)
        sx, sy = cos(a + pi / 2) * size * .17, sin(a + pi / 2) * size * .17
        mx, my = c + cos(a) * size * .62, c + sin(a) * size * .62
        pygame.draw.polygon(s, vary(petal, 8), smooth([(c, c), (mx + sx, my + sy), tip, (mx - sx, my - sy)], 4))
    pygame.draw.circle(s, heart, (c, c), size * .3)
    pygame.draw.circle(s, mix(heart, (255, 240, 160), .4), (c - size * .06, c - size * .06), size * .2)
    return s


def stone(w, h):
    s = layer(w + 24, h + 24)
    base = vary(random.choice([(176, 164, 142), (158, 150, 136), (190, 176, 150), (146, 138, 128), (170, 152, 128)]), 10)
    pygame.draw.polygon(s, base, move(blob(w, h, random.uniform(3, 4.6), .035, 18), w / 2 + 12, h / 2 + 12))
    spots = layer(*s.get_size())
    for x, y in scatter(int(w * h / 190), 8, 8, w + 16, h + 16):
        pygame.draw.circle(spots, (*vary(base, 26), 130), (x, y), random.uniform(1.5, 7))
    if random.random() < .3:  # Lichen
        x, y = random.uniform(.3, .7) * w, random.uniform(.3, .7) * h
        for _ in range(16):
            pygame.draw.circle(spots, (*vary((190, 182, 104), 12), 150), (x + random.gauss(12, 13), y + random.gauss(12, 9)), random.uniform(2, 7))
    s.blit(clip_to(spots, s), (0, 0))
    return relief(s, 11, 120, 52)


def wall(dst):
    """Deux rangs de pierres tout autour de la pelouse."""
    stones = layer(WIDTH, HEIGHT)
    thick = 58
    for ring in (1, 0):
        r = BOARD.inflate(2 * (ring + 1) * thick, 2 * (ring + 1) * thick)
        pygame.draw.rect(stones, (52, 42, 34), r.inflate(-12, -12), thick)
        for horizontal, fixed, start, end in ((True, r.top, r.left, r.right), (True, r.bottom - thick, r.left, r.right),
                                              (False, r.left, r.top + thick, r.bottom - thick),
                                              (False, r.right - thick, r.top + thick, r.bottom - thick)):
            pos = start
            while pos < end - 20:
                size = random.uniform(66, 134)
                if end - pos - size < 60:
                    size = end - pos
                w, h = (size - 5, thick - 3) if horizontal else (thick - 3, size - 5)
                x, y = (pos + size / 2, fixed + thick / 2) if horizontal else (fixed + thick / 2, pos + size / 2)
                img = stone(w, h)
                stones.blit(img, img.get_rect(center=(x, y)))
                pos += size
    stamp(dst, stones, WIDTH / 2, HEIGHT / 2, height=34, shade=165)
    for x, y in scatter(130, BOARD.left - 2 * thick, BOARD.top - 2 * thick, BOARD.right + 2 * thick, BOARD.bottom + 2 * thick):
        if not BOARD.inflate(20, 20).collidepoint(x, y):  # Mousse entre les pierres
            for _ in range(26):
                pygame.draw.circle(dst, vary((98, 124, 48), 16), (x + random.gauss(0, 13), y + random.gauss(0, 8)), random.uniform(2, 5))


def lettuce(red=False):
    out, mid_, core = ((112, 48, 58), (150, 70, 70), (168, 160, 84)) if red else ((84, 136, 48), (130, 176, 66), (206, 220, 124))
    return relief(rosette(
        (9, 104, lambda: leaf(104, 46, vary(out, 8), .62, .55, .10, 6, .3)),
        (8, 80, lambda: leaf(80, 38, vary(mid_, 8), .62, .55, .12, 5, .3)),
        (6, 54, lambda: leaf(54, 28, vary(mix(mid_, core, .6), 8), .6, .55, .12, 4, .3)),
        (4, 32, lambda: leaf(32, 18, vary(core, 8), .6, .55, .1, 3, .2))), 26, 80, 34)


def cabbage():
    return relief(rosette(
        (8, 118, lambda: leaf(118, 60, vary((74, 120, 104), 7), .58, .5, .05, 4, .45, 6)),
        (7, 88, lambda: leaf(88, 50, vary((108, 152, 128), 7), .58, .5, .05, 4, .5, 5)),
        (5, 58, lambda: leaf(58, 36, vary((150, 186, 150), 7), .58, .5, .04, 3, .5, 4)),
        (3, 36, lambda: leaf(36, 26, vary((190, 212, 172), 6), .55, .5, .03, 3, .4, 3))), 28, 84, 36)


def sunflower():
    s = rosette((6, 150, lambda: leaf(150, 58, vary((72, 118, 48), 9), .42, .6, .03, 3, .3)),
                (19, 128, lambda: leaf(128, 23, vary((214, 142, 22), 10), .5, .8, 0, 1, .12, 0)),
                (17, 112, lambda: leaf(112, 21, vary((242, 184, 40), 10), .5, .8, 0, 1, .2, 0)))
    c = s.get_width() / 2
    pygame.draw.circle(s, (66, 40, 22), (c, c), 58)
    for i in range(330):  # Les graines suivent la vraie spirale du tournesol
        r, a = 3.05 * math.sqrt(i), math.radians(i * 137.508)
        t = r / 56
        pygame.draw.circle(s, vary(mix((58, 36, 22), (150, 96, 36), t ** 3), 8), (c + cos(a) * r, c + sin(a) * r), 2.6 + t)
    return s


def lavender(r=118):
    s = layer(r * 2.5, r * 2.5)
    c = r * 1.25
    for i in range(130):
        a, size = random.uniform(0, 2 * pi), r * random.uniform(.25, .72)
        pygame.draw.line(s, vary((112, 134, 100), 14), (c, c), (c + cos(a) * size, c + sin(a) * size), 4)
    for i in range(74):
        a = 2 * pi * i / 74 * 5 + random.uniform(-.1, .1)
        far = r * random.uniform(.42, 1.08)
        for k in range(9):
            d = far - k * 5.5
            j = 4.2 * sin(pi * (k + 1) / 10)
            pygame.draw.circle(s, vary(mix((146, 122, 198), (88, 70, 150), k / 9), 13),
                               (c + cos(a) * d + random.uniform(-j, j), c + sin(a) * d + random.uniform(-j, j)), 4.6)
    return s


def box_ball(r):
    """Boule de buis taillée."""
    s = layer(r * 2 + 30, r * 2 + 30)
    c = r + 15
    for i in range(int(r * r / 11)):
        a, d = random.uniform(0, 2 * pi), r * math.sqrt(random.random())
        x, y = c + cos(a) * d, c + sin(a) * d
        sun = max(0, min(1, .5 - (x + y - 2 * c) / (2.6 * r) + random.uniform(-.18, .18)))
        turn = random.uniform(0, pi)
        pygame.draw.polygon(s, vary(mix((30, 62, 30), (120, 158, 66), sun), 6),
                            [(x + px * cos(turn) - py * sin(turn), y + px * sin(turn) + py * cos(turn)) for px, py in blob(17, 10, 2, 0, 6)])
    return s


def pumpkin(r=88, ribs=10):
    s = layer(r * 4.2, r * 4.2)
    c = r * 2.1
    for k in range(4):  # Feuilles et vrilles sous la citrouille
        a = k * 1.75 + random.uniform(-.3, .3)
        img = pygame.transform.rotozoom(leaf(r * 1.3, r * .56, vary((78, 120, 52), 9), .5, .42, .09, 3, .34), -math.degrees(a), 1)
        s.blit(img, img.get_rect(center=(c + cos(a) * r * 1.25, c + sin(a) * r * 1.25)))
    for k in range(3):
        a = k * 2.2 + 1
        pygame.draw.lines(s, (104, 138, 62), False, [(c + cos(a + t * .11) * (r * .9 + t * 7), c + sin(a + t * .11) * (r * .9 + t * 7)) for t in range(13)], 4)
    fruit = layer(*s.get_size())
    outline = [(2 * pi * i / 90, r * (.93 + .07 * abs(sin(ribs * pi * i / 90)))) for i in range(90)]
    pygame.draw.polygon(fruit, (222, 124, 34), [(c + cos(a) * d, c + sin(a) * d) for a, d in outline])
    for i in range(ribs):
        a = 2 * pi * i / ribs
        for shift, col, w in ((.0, (166, 76, 16), 9), (.07, (196, 98, 22), 7), (.30, (238, 152, 62), 12), (.36, (244, 168, 82), 5)):
            pts = [(c + cos(a + shift * d ** .5) * r * d * .93, c + sin(a + shift * d ** .5) * r * d * .93) for d in (.16, .3, .5, .7, .86, 1)]
            pygame.draw.lines(fruit, col, False, pts, w)
    relief(fruit, 26, 105, 34)
    sh, pad = shadow_of(fruit, 12, 120)
    s.blit(sh, (14 - pad, 20 - pad))
    s.blit(fruit, (0, 0))
    pygame.draw.polygon(s, (84, 92, 42), smooth([(c + cos(k * pi / 3) * 20, c + sin(k * pi / 3) * 20) for k in range(6)], 4))
    pygame.draw.line(s, (116, 124, 60), (c, c), (c + 30, c - 26), 15)
    pygame.draw.circle(s, (160, 160, 98), (c + 31, c - 27), 8)
    return s


def flower_clump(petal, heart, n=9, size=120):
    """Touffe de fleurs : du feuillage, puis les fleurs par-dessus."""
    s = layer(size * 2.4, size * 2.4)
    c = size * 1.2
    for _ in range(80):
        a, d = random.uniform(0, 2 * pi), size * random.uniform(.1, .8)
        img = pygame.transform.rotozoom(leaf(random.uniform(44, 66), 9, vary((74, 112, 54), 14), .5, .8, 0, 1, .2, 0), random.uniform(0, 360), 1)
        s.blit(img, img.get_rect(center=(c + cos(a) * d, c + sin(a) * d)))
    for i in range(n):
        a, d = i * 2.4, size * .82 * math.sqrt((i + .3) / n)
        stamp(s, daisy(random.uniform(21, 30), 12, petal, heart), c + cos(a) * d, c + sin(a) * d, height=6, shade=100)
    return s


def pot(plant, r=104):
    s = layer(r * 2.6, r * 2.6)
    c = r * 1.3
    pygame.draw.circle(s, (178, 92, 58), (c, c), r)
    pygame.draw.circle(s, (122, 58, 38), (c, c), r * .84)
    pygame.draw.circle(s, (62, 42, 30), (c, c), r * .8)
    relief(s, 8, 80, 50)
    s.blit(plant, plant.get_rect(center=(c, c)))
    return s


def watering_can():
    s = layer(470, 260)
    zinc, dark = (142, 156, 160), (78, 90, 96)
    pygame.draw.polygon(s, zinc, [(230, 112), (396, 96), (396, 146), (230, 160)])
    pygame.draw.ellipse(s, zinc, (376, 72, 50, 98))
    relief(s, 8, 90, 60)
    for k in range(14):
        pygame.draw.circle(s, dark, (398 + 9 * cos(k * 2.4) * (k % 3), 121 + 11 * sin(k * 2.4) * (k % 4)), 3)
    body = layer(470, 260)
    pygame.draw.ellipse(body, zinc, (40, 24, 226, 212))
    relief(body, 16, 100, 70)
    pygame.draw.ellipse(body, dark, (62, 44, 182, 172))
    pygame.draw.ellipse(body, (44, 66, 78), (68, 52, 170, 158))
    pygame.draw.ellipse(body, (118, 154, 168), (98, 78, 62, 26))
    half = layer(470, 260)
    pygame.draw.ellipse(half, mix(zinc, (255, 255, 255), .12), (62, 44, 182, 172))
    half.fill((0, 0, 0, 0), (40, 0, 108, 260))
    body.blit(relief(half, 10, 60, 40), (0, 0))
    handle = layer(470, 260)
    pygame.draw.rect(handle, dark, (12, 112, 250, 34), border_radius=17)
    pygame.draw.rect(handle, mix(zinc, (255, 255, 255), .25), (12, 112, 250, 24), border_radius=12)
    s.blit(body, (0, 0))
    sh, pad = shadow_of(handle, 7, 120)
    s.blit(sh, (8 - pad, 12 - pad))
    s.blit(handle, (0, 0))
    return s


def canopy(r):
    """Arbre vu du dessus."""
    s = layer(r * 2.3, r * 2.3)
    c = r * 1.15
    for ring, n, size in ((.62, 9, .42), (.34, 5, .42), (0, 1, .46)):
        start = random.uniform(0, 6)
        for i in range(n):
            a = start + 2 * pi * i / n
            stamp(s, box_ball(r * size), c + cos(a) * r * ring, c + sin(a) * r * ring, height=20, shade=110)
    return relief(s, 60, 60, 24)


def carrots():
    """Fanes de carottes."""
    s = layer(230, 230)
    for i in range(13):
        angle, size = i * 27.7 + random.uniform(-9, 9), random.uniform(78, 104)
        a = math.radians(angle)
        stamp(s, frond(size, 26, vary((86, 142, 52), 10), 10, 50, .16), 115 + cos(a) * size / 2, 115 - sin(a) * size / 2, angle, 1, 4, 70)
    pygame.draw.circle(s, (226, 122, 40), (115, 115), 17)
    pygame.draw.circle(s, (242, 156, 78), (111, 111), 9)
    return s


def crate(apple):
    """Cagette de pommes."""
    s = layer(400, 290)
    area = pygame.Rect(20, 20, 360, 250)
    pygame.draw.rect(s, (84, 60, 38), area)
    for row in range(4):
        for col in range(6):
            stamp(s, apple, 62 + col * 55 + (row % 2) * 12, 62 + row * 54, random.uniform(0, 360), .42, 6, 130)
    planks = layer(400, 290)
    for rect in ((8, 8, 384, 30), (8, 252, 384, 30), (8, 8, 26, 274), (366, 8, 26, 274)):
        pygame.draw.rect(planks, vary((206, 168, 114), 8), rect, border_radius=4)
        for _ in range(7):
            x, y, w, h = rect
            t = random.random()
            a, b = ((x, y + t * h), (x + w, y + t * h)) if w > h else ((x + t * w, y), (x + t * w, y + h))
            pygame.draw.line(planks, vary((178, 138, 88), 10), a, b, 2)
    stamp(s, relief(planks, 6, 90, 50), 200, 145, height=8, shade=130)
    return s


def tree_shade(dst):
    """L'ombre d'un arbre, hors champ en haut à droite."""
    s = pygame.Surface((WIDTH // 4, HEIGHT // 4), 0, 32)
    for _ in range(9):
        x, y, a = (SIDE + 32.6) * U / 4, -30, math.radians(random.uniform(108, 172))
        for step in range(20):
            x, y, a = x + cos(a) * 19, y + sin(a) * 19, a + random.uniform(-.16, .16)
            for _ in range(9):
                pygame.draw.circle(s, (255, 255, 255), (x + random.gauss(0, 24), y + random.gauss(0, 24)), random.uniform(3, 11) * (1.15 - step / 26))
    darken(dst, pygame.transform.smoothscale(pygame.transform.gaussian_blur(s, 3), (WIDTH, HEIGHT)), (150, 168, 176))


def weeds(dst):
    """Herbes folles au pied du muret et jeunes pousses dans la terre."""
    for _ in range(170):
        along, side = random.random(), random.randrange(4)
        x, y = [(along * 32, 1.93), (along * 32, 20.08), (1.93, along * 22), (30.08, along * 22)][side]
        if 1.8 < x < 30.2 and 1.8 < y < 20.2:
            put(dst, tuft(random.uniform(16, 36), (52, 88, 36), (132, 168, 72)), x + random.gauss(0, .06), y + random.gauss(0, .06), height=5, shade=100)
    for x, y in scatter(430, -SIDE, 0, 32 + SIDE, 22):
        if not pygame.Rect(2, 2, 28, 18).collidepoint(x, y):
            sprout = rosette((random.choice((2, 3, 4)), 20, lambda: leaf(20, 7, vary((104, 150, 58), 12), .6, .6, 0, 1, .3, 0)))
            put(dst, sprout, x, y, height=4, shade=90)


def paint():
    from objets import apple
    random.seed(12)
    dst = pygame.Surface((WIDTH, HEIGHT), 0, 32)
    soil(dst)
    lawn(dst, BOARD)
    path = pygame.Rect((SIDE + 32.5) * U, 0, 2.5 * U, HEIGHT)  # Allée de pas japonais
    lawn(dst, path, False)
    for k in range(13):
        put(dst, stone(random.uniform(180, 220), random.uniform(130, 156)), 33.75 + random.uniform(-.16, .16), .5 + k * 1.75, random.uniform(-14, 14), 1, 10, 130)
    for _ in range(120):
        side = random.choice((32.5, 35.0))
        put(dst, tuft(random.uniform(18, 38), (52, 88, 36), (132, 168, 72)), side + random.gauss(0, .08), random.uniform(0, 22), height=5, shade=100)
    for x, y in [(4.4, 17.6), (5.1, 18.1), (4.1, 16.7), (27.4, 4.3), (28.1, 5.2), (26.8, 4.0), (9.6, 4.2), (22.3, 18.3), (23.2, 17.9), (27.9, 12.4), (4.2, 8.3), (32.9, 4.6), (34.7, 9.9), (32.8, 16.2)]:
        put(dst, daisy(random.uniform(17, 23)), x, y, height=5, shade=90)
    wall(dst)
    weeds(dst)

    for i, x in enumerate((-.1, 1.75, 3.55, 5.35, 7.1)):
        put(dst, lettuce(i % 2 == 1), x, .95 + random.uniform(-.1, .1), random.uniform(0, 360), random.uniform(.94, 1.06), 20)
    for x, y in ((23.2, .7), (25.2, 1.0), (27.3, .6), (29.2, 1.02), (31.3, .55)):
        put(dst, sunflower(), x, y, random.uniform(0, 360), random.uniform(.82, 1), 34)
    # À gauche : choux, salades, carottes, puis la haie
    for y, x in ((2.9, .9), (4.75, 1.0), (6.6, .86), (8.45, 1.0), (10.3, .9)):
        put(dst, cabbage(), x, y, random.uniform(0, 360), random.uniform(.88, 1.0), 22)
    put(dst, flower_clump(WHITE_PETAL, YOLK), .8, 12.4, height=18)
    for x, y, r in ((.75, 18.9, 126), (.95, 16.7, 112), (.7, 14.6, 124)):
        put(dst, box_ball(r), x, y, height=30)
    for k in range(10):
        put(dst, lettuce(k % 3 == 1), -1.05 + random.uniform(-.06, .06), 2.6 + k * 1.82, random.uniform(0, 360), random.uniform(.9, 1.02), 20)
    for k in range(13):
        put(dst, carrots(), -2.75 + random.uniform(-.08, .08), .8 + k * 1.62, random.uniform(0, 360), random.uniform(.84, 1), 14)
    for k in range(17):
        put(dst, box_ball(random.uniform(116, 138)), -4.65 + random.uniform(-.12, .12), k * 1.36, height=30)
    # En bas : lavandes, arrosoir, fleurs et pots
    for x in (-3.1, -1.2, .7, 2.6, 4.5, 6.45, 8.3, 10.2, 12.1):
        put(dst, lavender(), x, 21.0 + random.uniform(-.14, .14), random.uniform(0, 360), random.uniform(.92, 1.1), 18)
    put(dst, watering_can(), 15.6, 20.98, 12, 1, 28)
    put(dst, flower_clump((96, 120, 206), (62, 58, 140), 11), 18.9, 21.2, height=18)
    put(dst, flower_clump(WHITE_PETAL, YOLK, 12, 132), 21.1, 21.15, height=18)
    put(dst, flower_clump((240, 196, 70), (170, 104, 30), 9, 112), 23.3, 21.25, height=18)
    put(dst, pot(lettuce(True)), 26.0, 21.0, height=30)
    put(dst, pot(flower_clump((226, 150, 186), (200, 160, 60), 8, 84), 112), 28.1, 20.95, height=34)
    put(dst, pot(box_ball(84), 116), 30.6, 20.75, height=34)
    # À droite : citrouilles et tournesols, puis le verger derrière l'allée
    for y, x, size in ((17.3, 31.0, .95), (14.6, 31.15, 1.08), (9.0, 31.0, 1.0), (4.0, 31.1, .92)):
        put(dst, pumpkin(), x, y, random.uniform(0, 360), size, 26)
    for y in (11.8, 6.4):
        put(dst, sunflower(), 31.0, y, random.uniform(0, 360), .95, 34)
    put(dst, crate(apple()), 36.15, 10.9, 82, .9, 26)
    for y, petal in ((6.6, (226, 150, 186)), (14.6, (240, 196, 70)), (16.2, (96, 120, 206))):
        put(dst, flower_clump(petal, (176, 120, 40), 10, 116), 36.2, y, height=18)
    put(dst, canopy(3.1 * U), 37.2, 2.4, height=70, shade=150)
    put(dst, canopy(3.0 * U), 37.3, 20.2, height=70, shade=150)
    tree_shade(dst)
    return pygame.transform.smoothscale(dst, (WIDTH // 2, HEIGHT // 2))
