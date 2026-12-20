"""Le sous-bois : tapis de feuilles mortes, troncs de bouleau, fougères."""
import math
import random
from math import cos, sin, pi

import pygame

from outils import *

AUTUMN = [(142, 84, 40), (166, 102, 46), (120, 70, 38), (186, 128, 56), (150, 70, 34), (176, 112, 60), (134, 96, 58), (198, 148, 66)]


def oak_leaf(size, color):
    s = layer(size * 1.1, size * .8)
    mid = size * .4
    top, bottom = [(4, mid)], [(4, mid)]
    for i in range(1, 8):
        t = i / 8
        w = size * (.12 if i % 2 else .3) * (.6 + sin(pi * t) * .6)
        top.append((4 + t * size * .98, mid - w))
        bottom.append((4 + t * size * .98, mid + w))
    shape = smooth(top + [(size * 1.04, mid)] + bottom[:0:-1], 5)
    pygame.draw.polygon(s, color, shape)
    half = layer(*s.get_size())
    pygame.draw.polygon(half, mix(color, (30, 16, 8), .24), shape)
    half.fill((0, 0, 0, 0), (0, 0, size * 1.2, mid))
    s.blit(half, (0, 0))
    vein = mix(color, (250, 220, 160), .3)
    pygame.draw.line(s, vein, (0, mid), (size * .96, mid), 3)
    for i in range(2, 8, 2):
        x = 4 + (i - 1) / 8 * size
        for side in (-1, 1):
            pygame.draw.line(s, vein, (x, mid), (x + size * .12, mid + side * size * .22), 2)
    return s


def maple_leaf(size, color):
    s = layer(size * 1.2, size * 1.2)
    c = size * .6
    right = [(c + cos(math.radians(a)) * d * size * .84, c + sin(math.radians(a)) * d * size * .84)
             for a, d in ((90, .46), (62, .2), (38, .5), (22, .3), (4, .56), (-14, .3), (-30, .62), (-52, .34), (-72, .5), (-90, .7))]
    left = [(2 * c - x, y) for x, y in right]
    pygame.draw.polygon(s, color, right + left[::-1])
    pygame.draw.polygon(s, mix(color, (30, 14, 8), .22), right + [(c, c)])
    foot = (c, c + size * .16)
    for a, d in ((4, .5), (-30, .55), (-90, .62), (176, .5), (210, .55)):
        pygame.draw.line(s, mix(color, (250, 220, 160), .3), foot, (c + cos(math.radians(a)) * d * size * .8, c + sin(math.radians(a)) * d * size * .8), 2)
    pygame.draw.line(s, mix(color, (60, 30, 10), .3), foot, (c + 5, size * 1.12), 4)
    return s


def dead_leaf(dark):
    color = mix(vary(random.choice(AUTUMN), 12), (44, 30, 22), dark)
    kind = random.random()
    if kind < .4:
        return oak_leaf(random.uniform(76, 112), color)
    if kind < .58:
        return maple_leaf(random.uniform(74, 104), color)
    return leaf(random.uniform(56, 92), random.uniform(17, 26), color, .5, .75, .02, 6, .25, 6)


def litter(dst):
    dst.fill((46, 33, 24))
    for depth, n in ((.62, 6800), (.48, 5500), (.34, 4000)):
        stock = [pygame.transform.rotozoom(dead_leaf(depth + random.uniform(-.06, .06)), random.uniform(0, 360), 1) for _ in range(170)]
        shades = [shadow_of(s, 4, 110, (14, 8, 4)) for s in stock]
        for x, y in scatter(n, -20, -20, WIDTH + 20, HEIGHT + 20):
            i = random.randrange(len(stock))
            r = stock[i].get_rect(center=(x, y))
            dst.blit(shades[i][0], r.move(5 - shades[i][1], 7 - shades[i][1]))
            dst.blit(stock[i], r)


def clearing(dst):
    """Clairière : la terre du terrain, avec quelques feuilles seulement."""
    ground = layer(BOARD.w, BOARD.h)
    ground.blit(noise(BOARD.w, BOARD.h, 190, (100, 75, 52), (122, 93, 65)), (0, 0))
    total = 70000
    for i in range(total):  # Terre, brindilles et aiguilles de pin ; une case sur deux est plus claire
        x, y = random.uniform(-10, BOARD.w + 10), random.uniform(-10, BOARD.h + 10)
        pale = (int(x // U) + int(y // U)) % 2
        c = mix((84, 61, 42), (140, 108, 74), i / total * .6 + random.uniform(0, .4))
        if pale:
            c = mix(c, (206, 170, 120), .42)
        a = random.gauss(.5 if pale else 2.2, .6)
        d = random.uniform(7, 24)
        pygame.draw.line(ground, vary(c, 6), (x, y), (x + cos(a) * d, y + sin(a) * d), random.choice((3, 4, 5)))
    ground.blit(grains(BOARD.w, BOARD.h, [(.05, 205), (.24, 234), (.71, 255)]), (0, 0), special_flags=pygame.BLEND_RGB_MULT)
    dst.blit(ground, BOARD)
    for x, y in scatter(900, 0, 0, 1, 1):  # Plus de feuilles vers les bords, presque pas au milieu
        if random.random() < (max(abs(x - .5), abs(y - .5)) * 2) ** 9 * .5:
            stamp(dst, dead_leaf(random.uniform(.24, .4)), BOARD.left + x * BOARD.w, BOARD.top + y * BOARD.h, random.uniform(0, 360), .8, 6, 110)


def birch(length, thick=104):
    """Tronc de bouleau couché, horizontal."""
    h = thick + 8
    s = layer(length, h)
    left = [(26 * (1 - sin(pi * t / 10)), 4 + thick * t / 10) for t in range(11)]
    pygame.draw.polygon(s, (222, 215, 200), left + [(length - x * .8 - 2, y) for x, y in left[::-1]])
    bark = layer(length, h)
    for _ in range(int(length / 2.2)):  # Écorce : teintes crème et grises
        tone = random.choice([(236, 230, 216), (206, 196, 178), (214, 200, 176), (228, 222, 210)])
        pygame.draw.ellipse(bark, (*vary(tone, 8), 120), (random.uniform(0, length), random.uniform(0, h), random.uniform(20, 120), random.uniform(5, 16)))
    for _ in range(int(length / 15)):  # Petites fentes sombres, en travers du tronc
        pygame.draw.ellipse(bark, (64, 54, 48, random.randint(120, 235)), (random.uniform(10, length), random.uniform(4, thick), random.uniform(3, 7), random.uniform(8, 44)))
    for _ in range(max(1, int(length / 360))):  # Crevasses noires, typiques du bouleau
        x, y, d = random.uniform(60, length - 60), random.uniform(.25, .75) * thick, random.uniform(18, 40)
        for _ in range(26):
            t = random.uniform(-1, 1)
            w = 15 * (1 - abs(t)) + 3
            pygame.draw.ellipse(bark, (*vary((58, 48, 42), 10), 215), (x + random.gauss(0, 3) - w / 2, y + t * d - 5, w, 10))
    for _ in range(max(1, int(length / 520))):  # Écorce qui pèle
        x, y, w = random.uniform(60, length - 120), random.uniform(.1, .6) * thick, random.uniform(50, 110)
        pygame.draw.polygon(bark, (186, 134, 92, 235), move(blob(w, 26, 2.6, .12), x, y + 10))
        pygame.draw.polygon(bark, (246, 242, 232, 255), move(blob(w * .9, 12, 2.4, .12), x, y - 4))
    s.blit(clip_to(bark, s), (0, 0))
    return s


def roundness(s):
    """Ombrage de cylindre, pour un tronc horizontal ou vertical."""
    w, h = s.get_size()
    horizontal = w > h
    n = h if horizontal else w
    strip = pygame.Surface((1, n) if horizontal else (n, 1), 0, 32)
    for i in range(n):
        t = i / n
        v = max(0, min(255, round(255 * (1.02 - 1.25 * max(0, t - .34) ** 1.5 - 1.5 * max(0, .14 - t)))))
        strip.set_at((0, i) if horizontal else (i, 0), (v, round(v * .985), round(v * .95)))
    s.blit(pygame.transform.scale(strip, (w, h)), (0, 0), special_flags=pygame.BLEND_RGB_MULT)
    return s


def moss(dst, x, y, w, h, n=240):
    for i in range(n):
        a, d = random.uniform(0, 2 * pi), abs(random.gauss(0, .55))
        c = mix((52, 70, 32), (126, 142, 66), i / n * .8 + random.uniform(0, .2))
        pygame.draw.circle(dst, vary(c, 9), (x + cos(a) * d * w, y + sin(a) * d * h - i / n * 5), random.uniform(3, 8))


def logs(dst):
    t = 104
    for y, over in ((BOARD.top - t / 2 - 3, 110), (BOARD.bottom + t / 2 + 3, 90)):
        stamp(dst, roundness(birch(BOARD.w + over * 2)), BOARD.centerx + random.uniform(-16, 16), y, height=38, shade=190)
    for x in (BOARD.left - t / 2 - 3, BOARD.right + t / 2 + 3):
        stamp(dst, roundness(pygame.transform.rotate(birch(BOARD.h + 2), 90)), x, BOARD.centery, height=38, shade=190)
    for x, y, w, h in ((5.2, 2.36, 74, 24), (19.5, 2.42, 110, 22), (2.46, 13.4, 24, 90), (29.6, 8.2, 22, 70), (24.2, 19.6, 96, 24), (10.4, 19.5, 60, 22), (29.5, 17.6, 24, 60)):
        moss(dst, (SIDE + x) * U, y * U, w, h)


def fern(r, color):
    s = layer(r * 2.2, r * 2.2)
    c = r * 1.1
    turn = random.uniform(0, 40)
    for i in range(11):
        angle = turn + i * 32.7 + random.uniform(-7, 7)
        size = r * random.uniform(.86, 1)
        a = math.radians(angle)
        stamp(s, frond(size, r * .27, vary(color, 8), 25, 64, .13), c + cos(a) * size / 2, c - sin(a) * size / 2, angle, 1, 7, 90)
    return s


def mushroom(r, cap):
    """Champignon vu de trois quarts : on voit un peu le pied."""
    s = layer(r * 2.6, r * 3)
    c = r * 1.3
    stem = layer(*s.get_size())
    pygame.draw.polygon(stem, (226, 212, 184), smooth([(c - r * .3, r), (c + r * .3, r), (c + r * .42, r * 2.25), (c + r * .2, r * 2.5), (c - r * .22, r * 2.5), (c - r * .42, r * 2.2)], 5))
    s.blit(relief(stem, max(3, round(r * .16)), 90, 20), (0, 0))
    under = move(blob(r * 1.86, r * 1.2, 2, .02), c, r * 1.2)
    pygame.draw.polygon(s, mix(cap, (236, 214, 172), .62), under)
    for k in range(-6, 7):  # Lamelles
        pygame.draw.line(s, mix(cap, (200, 170, 126), .4), (c + k * r * .07, r * 1.3), (c + k * r * .145, r * 1.74), 2)
    top = layer(*s.get_size())
    pygame.draw.polygon(top, cap, smooth([(c - r, r * 1.22), (c - r * .82, r * .56), (c - r * .3, r * .2), (c + r * .3, r * .2), (c + r * .82, r * .56), (c + r, r * 1.22), (c + r * .5, r * 1.42), (c - r * .5, r * 1.42)], 6))
    spots = layer(*s.get_size())
    for x, y in scatter(60, c - r, r * .2, c + r, r * 1.4):
        pygame.draw.circle(spots, (*vary(cap, 22), 70), (x, y), random.uniform(.05, .2) * r)
    top.blit(clip_to(spots, top), (0, 0))
    s.blit(relief(top, max(3, round(r * .26)), 80, 34), (0, 0))
    return s


def rock(w, h):
    s = layer(w + 30, h + 30)
    pygame.draw.polygon(s, vary((126, 122, 114), 8), move(blob(w, h, 2.5, .07, 10), w / 2 + 15, h / 2 + 15))
    spots = layer(*s.get_size())
    for x, y in scatter(int(w * h / 160), 8, 8, w + 22, h + 22):
        pygame.draw.circle(spots, (*vary((122, 118, 110), 30), 120), (x, y), random.uniform(2, 8))
    s.blit(clip_to(spots, s), (0, 0))
    relief(s, 26, 100, 46)
    m = layer(*s.get_size())
    moss(m, w * .42, h * .4, w * .3, h * .22, 300)
    s.blit(clip_to(m, s), (0, 0))
    return s


def sun_flecks(dst):
    """Taches de soleil filtrées par les arbres."""
    s = pygame.Surface((WIDTH // 4, HEIGHT // 4), 0, 32)
    for x, y in scatter(34, 0, 0, WIDTH / 4, HEIGHT / 4):
        for _ in range(random.randint(4, 12)):
            d = random.uniform(7, 30)
            pygame.draw.ellipse(s, (255, 255, 255), (x + random.gauss(0, 34), y + random.gauss(0, 20), d * 1.35, d))
    warm = pygame.transform.smoothscale(pygame.transform.gaussian_blur(s, 5), (WIDTH, HEIGHT))
    warm.fill((20, 18, 12), special_flags=pygame.BLEND_RGB_MULT)
    dst.fill((236, 234, 238), special_flags=pygame.BLEND_RGB_MULT)
    dst.blit(warm, (0, 0), special_flags=pygame.BLEND_RGB_ADD)


def stump(r):
    """Souche d'arbre : on voit les cernes du bois."""
    s = layer(r * 2.5, r * 2.5)
    c = r * 1.25
    bark = [(c + cos(a) * r * k, c + sin(a) * r * k) for a, k in ((2 * pi * i / 46, random.uniform(.95, 1.1)) for i in range(46))]
    pygame.draw.polygon(s, (88, 62, 42), smooth(bark, 3))
    relief(s, 12, 80, 40)
    pygame.draw.polygon(s, (206, 166, 112), move(blob(r * 1.78, r * 1.74, 2, .015, 18), c, c))
    for k in range(17):
        d = r * 1.68 * (1 - k / 17.5)
        pygame.draw.polygon(s, vary((166, 122, 76), 10), move(blob(d, d * .97, 2, .012, 16), c - k * .9, c + k * .7), 3 if k % 4 else 5)
    for a, size in ((.4, .8), (2.6, .6), (4.4, .7)):
        pygame.draw.line(s, (112, 78, 46), (c - 12, c + 10), (c + cos(a) * r * size, c + sin(a) * r * size), 4)
    moss(s, c - r * .7, c + r * .62, r * .34, r * .2, 260)
    moss(s, c + r * .84, c - r * .2, r * .12, r * .34, 160)
    return s


def paint():
    random.seed(21)
    dst = pygame.Surface((WIDTH, HEIGHT), 0, 32)
    litter(dst)
    clearing(dst)
    logs(dst)
    for x, y, w, h in ((31.1, 11.4, 230, 190), (30.7, 13.1, 130, 110), (.8, 9.0, 190, 220), (14.6, 21.4, 220, 150), (16.0, 21.5, 120, 110), (-3.9, 13.2, 300, 240), (-2.4, 14.6, 150, 130), (36.2, 16.9, 260, 240), (34.4, 18.0, 130, 110)):
        put(dst, rock(w, h), x, y, height=26, shade=170)
    for k in range(5):  # Tas de bois
        trunk = roundness(pygame.transform.rotate(birch(4.6 * U + random.uniform(-40, 40), 100), 90))
        put(dst, trunk, 33.4 + k * .84, 7.2 + random.uniform(-.2, .2), random.uniform(-2, 2), 1, 30, 180)
    for k in range(2):
        trunk = roundness(pygame.transform.rotate(birch(4.2 * U, 100), 90))
        put(dst, trunk, 34.3 + k * .9, 7.0, random.uniform(-7, 7), 1, 34, 180)
    put(dst, stump(1.5 * U), -2.4, 6.2, height=44, shade=180)
    boletus, ivory, honey = (134, 78, 42), (224, 208, 180), (196, 130, 58)
    for x, y, r, c in ((1.1, 11.2, 56, boletus), (.5, 12.1, 40, boletus), (1.6, 12.3, 30, boletus), (18.4, 21.2, 44, ivory), (19.2, 21.6, 32, ivory), (17.9, 21.8, 26, ivory),
                       (31.2, 15.6, 54, boletus), (30.6, 16.5, 36, boletus), (22.6, 1.1, 30, honey), (23.2, .7, 36, honey), (23.7, 1.25, 26, honey), (22.9, .35, 24, honey), (24.2, .7, 24, honey),
                       (7.6, 1.0, 38, ivory), (8.3, 1.4, 26, ivory), (25.6, 21.0, 50, boletus), (26.4, 21.5, 34, boletus),
                       (-3.9, 8.5, 34, honey), (-3.3, 8.9, 26, honey), (-4.4, 9.0, 24, honey), (-.9, 11.2, 48, ivory), (-1.6, 11.9, 32, ivory), (33.2, 13.6, 60, boletus), (34.2, 14.3, 40, boletus), (35.9, 12.2, 40, ivory), (36.6, 12.8, 28, ivory)):
        put(dst, mushroom(r, vary(c, 8)), x, y, height=20, shade=170)
    green, pale = (72, 122, 48), (112, 146, 58)
    for x, y, r, c in ((.2, 1.0, 290, green), (3.9, .1, 230, pale), (31.8, .6, 310, green), (28.3, -.2, 220, pale), (.1, 21.2, 310, green), (3.7, 22.2, 220, pale), (31.9, 21.0, 320, green),
                       (28.6, 22.1, 210, green), (.2, 5.2, 200, pale), (31.8, 4.6, 190, pale), (.1, 16.4, 220, green), (10.6, 22.2, 190, green), (21.6, 22.3, 190, pale),
                       (-4.6, 2.0, 330, green), (-2.9, .2, 220, pale), (-4.9, 10.6, 230, green), (-4.6, 18.2, 330, pale), (-2.6, 19.9, 240, green), (36.9, 2.0, 330, green), (34.6, .6, 230, pale), (37.0, 11.0, 210, green), (36.8, 20.6, 340, green), (34.3, 21.6, 230, pale)):
        put(dst, fern(r, c), x, y, height=26, shade=170)
    for _ in range(46):  # Mousse et jeunes pousses au pied des troncs
        along, side = random.random(), random.randrange(4)
        x, y = [(BOARD.left + along * BOARD.w, BOARD.top + 12), (BOARD.left + along * BOARD.w, BOARD.bottom - 12),
                (BOARD.left + 12, BOARD.top + along * BOARD.h), (BOARD.right - 12, BOARD.top + along * BOARD.h)][side]
        if random.random() < .5:
            moss(dst, x, y, random.uniform(16, 44), random.uniform(10, 20), 70)
        else:
            stamp(dst, tuft(random.uniform(20, 40), (66, 96, 40), (138, 164, 74), 22, .03), x, y, height=5, shade=110)
    sun_flecks(dst)
    return pygame.transform.smoothscale(dst, (WIDTH // 2, HEIGHT // 2))
