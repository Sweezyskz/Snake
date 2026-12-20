"""Ardoises, étiquettes, fruits et petites bêtes."""
import math
import random
from math import cos, sin, pi

import pygame

from outils import *

WOOD, WOOD_DARK = (216, 176, 120), (176, 132, 80)


def grain_lines(s, rect, horizontal, n):
    """Veines du bois."""
    for _ in range(n):
        t, size = random.random(), random.uniform(.2, .8)
        start = random.uniform(-.1, 1 - size * .5)
        tone = (*vary(random.choice([WOOD_DARK, (232, 196, 144), (190, 148, 94)]), 8), random.randint(60, 150))
        if horizontal:
            y = rect.top + t * rect.h
            pts = [(rect.left + (start + size * k / 8) * rect.w, y + 2 * sin(k * .8 + t * 20)) for k in range(9)]
        else:
            x = rect.left + t * rect.w
            pts = [(x + 2 * sin(k * .8 + t * 20), rect.top + (start + size * k / 8) * rect.h) for k in range(9)]
        pygame.draw.lines(s, tone, False, pts, random.choice((1, 2, 3)))


def on_top(s, paint_):
    """Peint des détails transparents, uniquement là où s existe déjà."""
    details = layer(*s.get_size())
    paint_(details)
    s.blit(clip_to(details, s), (0, 0))
    return s


def slate(cols, rows, frame=.24):
    """Ardoise d'écolier : cadre en bois, traces de craie mal effacées."""
    w, h, f, pad = cols * U, rows * U, frame * U, 34
    s = layer(w + 2 * pad, h + 2 * pad)
    board = layer(w, h)
    for rect, horizontal in ((pygame.Rect(0, 0, f, h), False), (pygame.Rect(w - f, 0, f, h), False),
                             (pygame.Rect(0, 0, w, f), True), (pygame.Rect(0, h - f, w, f), True)):
        plank = layer(w, h)
        pygame.draw.rect(plank, vary(WOOD, 6), rect, border_radius=12)
        on_top(plank, lambda d: grain_lines(d, rect, horizontal, 46))
        board.blit(relief(plank, 7, 90, 46), (0, 0))
    inner = pygame.Rect(f, f, w - 2 * f, h - 2 * f)
    stone = noise(inner.w, inner.h, 130, (46, 54, 59), (60, 69, 74))
    chalk = layer(inner.w, inner.h)
    chalk.fill((225, 230, 228, 0))
    for _ in range(int(cols * rows / 6) + 3):  # Coups de chiffon, en arc de cercle
        x, y, r = random.uniform(0, inner.w), random.uniform(.4, 1.6) * inner.h + 300, random.uniform(260, 460)
        pts = [(x + cos(a) * r, y + sin(a) * r * .7) for a in (pi * (1.15 + .7 * k / 14) for k in range(15))]
        swipe = layer(inner.w, inner.h)
        swipe.fill((225, 230, 228, 0))
        pygame.draw.lines(swipe, (225, 230, 228, 26), False, pts, random.randint(60, 120))
        chalk.blit(swipe, (0, 0))
    stone.blit(pygame.transform.gaussian_blur(chalk, 26), (0, 0))
    stone.blit(grains(inner.w, inner.h, [(.1, 226), (.4, 244), (.5, 255)]), (0, 0), special_flags=pygame.BLEND_RGB_MULT)
    board.blit(stone, inner)
    for k in range(16):  # Ombre du cadre sur l'ardoise
        shade = layer(inner.w, inner.h)
        pygame.draw.lines(shade, (0, 0, 0, 11), False, [(k, inner.h), (k, k), (inner.w, k)], 2 * (16 - k))
        board.blit(shade, inner)
    stamp(s, board, s.get_width() / 2, s.get_height() / 2, height=16, shade=150)
    return s


def label(cols=8.8, rows=1.28):
    """Étiquette de jardinier : une latte de bois taillée en pointe."""
    w, h, pad = cols * U, rows * U, 26
    s = layer(w + 2 * pad, h + 2 * pad)
    board = layer(w, h)
    pygame.draw.polygon(board, WOOD, [(10, 0), (w - h * .62, 0), (w - 6, h * .46), (w - 6, h * .54), (w - h * .62, h), (10, h), (0, h - 10), (0, 10)])
    on_top(board, lambda d: grain_lines(d, pygame.Rect(0, 0, w, h), True, 120))
    relief(board, 8, 92, 48)
    stamp(s, board, s.get_width() / 2, s.get_height() / 2, height=13, shade=150)
    return s


# --- Fruits : dessinés dans un carré de 192 pixels (une case et demie) ---

def sepals(s, x, y, n, length, width, start=0.0, color=(74, 128, 48)):
    for i in range(n):
        a = start + 2 * pi * i / n
        img = pygame.transform.rotozoom(leaf(length, width, vary(color, 8), .45, .8, 0, 1, .25, 0), -math.degrees(a), 1)
        s.blit(img, img.get_rect(center=(x + cos(a) * length / 2, y + sin(a) * length / 2)))


def body(color, points, size=20, dark=105, light=62, details=None):
    s = layer(192, 192)
    pygame.draw.polygon(s, color, smooth(points, 8))
    if details:
        on_top(s, details)
    return relief(s, size, dark, light)


def shine(s, x, y, w, h, angle=0, strength=190):
    """Reflet du soleil."""
    spot = layer(w * 2, h * 2)
    spot.fill((255, 250, 238, 0))
    pygame.draw.ellipse(spot, (255, 250, 238, strength), (w / 2, h / 2, w, h))
    spot = pygame.transform.rotozoom(pygame.transform.gaussian_blur(spot, 3), angle, 1)
    s.blit(spot, spot.get_rect(center=(x, y)))


def strawberry():
    def seeds(d):
        for row in range(6):
            for col in range(-3, 4):
                x, y = 96 + col * 20 + (row % 2) * 10, 72 + row * 16
                pygame.draw.ellipse(d, (132, 12, 26), (x - 4, y - 4, 10, 13))
                pygame.draw.ellipse(d, (252, 220, 130), (x - 3, y - 4, 6, 9))
    s = body((214, 34, 46), [(96, 168), (60, 138), (38, 92), (50, 60), (96, 58), (142, 60), (154, 92), (132, 138)], details=seeds)
    shine(s, 66, 82, 22, 34, 20)
    sepals(s, 96, 56, 7, 42, 11, -.2)
    pygame.draw.line(s, (92, 142, 58), (96, 56), (106, 26), 8)
    return s


def apple():
    def streaks(d):
        for _ in range(90):
            x = random.uniform(30, 162)
            bend = (x - 96) * .24
            y = random.uniform(44, 96)
            pygame.draw.lines(d, (*vary((240, 168, 76), 16), 70), False, [(x - bend, y), (x, y + 24), (x + bend * .5, y + random.uniform(34, 70))], 3)
        pygame.draw.ellipse(d, (96, 24, 18, 210), (74, 52, 44, 22))
    s = body((198, 38, 36), [(96, 62), (68, 48), (36, 68), (30, 110), (58, 160), (96, 154), (134, 160), (162, 110), (156, 68), (124, 48)], 24, details=streaks)
    shine(s, 62, 84, 24, 38, 24)
    pygame.draw.lines(s, (92, 60, 34), False, [(96, 64), (99, 44), (108, 24)], 8)
    img = pygame.transform.rotozoom(leaf(58, 15, (98, 152, 54), .5, .8), 24, 1)
    s.blit(img, (102, 14))
    return s


def cherries():
    s = layer(192, 192)
    for a, b, c in (((62, 118), (74, 66), (112, 26)), ((130, 128), (128, 76), (112, 26))):
        pygame.draw.lines(s, (96, 124, 48), False, [a, b, c], 7)
    img = pygame.transform.rotozoom(leaf(74, 19, (92, 146, 52), .5, .8), -18, 1)
    s.blit(img, (104, 12))
    for x, y in ((60, 130), (130, 140)):
        fruit = body((178, 22, 44), [(x + cos(a) * 37, y + sin(a) * 36 + (5 if i == 6 else 0)) for i, a in enumerate(2 * pi * k / 8 for k in range(8))], 16)
        pygame.draw.ellipse(fruit, (104, 10, 26), (x - 10, y - 33, 20, 9))
        shine(fruit, x - 14, y - 12, 14, 20, 20)
        s.blit(fruit, (0, 0))
    return s


def watermelon():
    def arc(r, cy=52):
        return [(96 + cos(a) * r, cy + sin(a) * r) for a in (pi * k / 24 for k in range(25))]
    s = layer(192, 192)
    pygame.draw.polygon(s, (40, 104, 50), arc(86))
    for k in range(1, 12, 2):
        a = pi * k / 12
        pygame.draw.line(s, (24, 74, 38), (96 + cos(a) * 78, 52 + sin(a) * 78), (96 + cos(a) * 86, 52 + sin(a) * 86), 12)
    pygame.draw.polygon(s, (228, 238, 190), arc(76))
    pygame.draw.polygon(s, (230, 62, 62), arc(67))
    on_top(s, lambda d: [pygame.draw.circle(d, (248, 120, 108, 90), (x, y), random.uniform(2, 6)) for x, y in scatter(60, 40, 54, 152, 110)])
    relief(s, 12, 80, 50)
    for a, r in ((.5, 46), (1.0, 50), (1.57, 46), (2.14, 50), (2.64, 46), (1.2, 26), (1.94, 26)):
        x, y = 96 + cos(a) * r, 54 + sin(a) * r
        pygame.draw.polygon(s, (44, 24, 22), smooth([(x - cos(a) * 9, y - sin(a) * 9), (x - sin(a) * 5, y + cos(a) * 5), (x + cos(a) * 7, y + sin(a) * 7), (x + sin(a) * 5, y - cos(a) * 5)], 4))
    return pygame.transform.rotozoom(s, 14, 1).subsurface((18, 18, 192, 192)).copy()


def orange():
    s = layer(192, 192)
    pygame.draw.circle(s, (236, 130, 26), (96, 98), 68)
    relief(s, 8, 90, 60)
    pygame.draw.circle(s, (253, 232, 190), (96, 98), 59)
    for i in range(10):
        a = 2 * pi * i / 10 + .15
        w = pi / 10 - .07
        wedge = [(96 + cos(a) * 9, 98 + sin(a) * 9)] + [(96 + cos(a + w * t / 4) * 53, 98 + sin(a + w * t / 4) * 53) for t in range(-4, 5)]
        pygame.draw.polygon(s, vary((246, 152, 34), 6), wedge)
        for _ in range(9):
            b, r = a + random.uniform(-w, w) * .7, random.uniform(20, 44)
            pygame.draw.line(s, (253, 190, 88), (96 + cos(b) * r, 98 + sin(b) * r), (96 + cos(b) * (r + 7), 98 + sin(b) * (r + 7)), 3)
    shine(s, 72, 70, 20, 12, 40, 150)
    return s


def coconut():
    s = layer(192, 192)
    pygame.draw.circle(s, (98, 64, 40), (96, 98), 69)
    for _ in range(190):
        a, r = random.uniform(0, 2 * pi), random.uniform(58, 70)
        x, y = 96 + cos(a) * r, 98 + sin(a) * r
        b = a + random.uniform(1.1, 2)
        pygame.draw.line(s, vary((146, 104, 68), 22), (x, y), (x + cos(b) * 11, y + sin(b) * 11), 2)
    relief(s, 9, 90, 46)
    pygame.draw.circle(s, (250, 247, 238), (96, 98), 57)
    hollow = layer(192, 192)
    pygame.draw.circle(hollow, (226, 230, 222), (96, 98), 41)
    relief(hollow, 13, 26, -0)
    s.blit(hollow, (0, 0))
    shade = layer(192, 192)
    pygame.draw.circle(shade, (120, 130, 126, 120), (96, 98), 41)
    pygame.draw.circle(shade, (0, 0, 0, 0), (104, 107), 40)
    s.blit(pygame.transform.gaussian_blur(shade, 3), (0, 0))
    shine(s, 112, 118, 22, 12, 40, 200)
    return s


def raspberry():
    s = layer(192, 192)
    rows = [(62, 4), (80, 5), (99, 5), (118, 4), (136, 3), (152, 2)]
    for j, (y, n) in enumerate(rows):
        for i in range(n):
            x = 96 + (i - (n - 1) / 2) * 23
            drupe = layer(44, 44)
            pygame.draw.circle(drupe, vary((214, 48, 84), 9), (22, 22), 15)
            relief(drupe, 6, 110, 54)
            pygame.draw.circle(drupe, (255, 206, 214), (17, 16), 3)
            s.blit(drupe, (x - 22, y - 22))
    sepals(s, 96, 50, 6, 38, 9, .3, (104, 146, 66))
    pygame.draw.line(s, (112, 146, 72), (96, 50), (90, 24), 7)
    return s


def blueberries():
    s = layer(192, 192)
    for angle, x, y in ((34, 92, 34), (150, 26, 40)):
        img = pygame.transform.rotozoom(leaf(70, 19, (96, 148, 62), .5, .8), angle, 1)
        s.blit(img, (x, y - 14))
    for x, y in ((64, 92), (128, 96), (94, 136)):
        fruit = body((76, 96, 176), [(x + cos(a) * 37, y + sin(a) * 36) for a in (2 * pi * k / 8 for k in range(8))], 15, 100, 56)
        star = [(x + 5 + cos(-pi / 2 + k * pi / 5) * (14 if k % 2 == 0 else 7), y - 5 + sin(-pi / 2 + k * pi / 5) * (14 if k % 2 == 0 else 7)) for k in range(10)]
        pygame.draw.polygon(fruit, (44, 54, 112), star)
        pygame.draw.circle(fruit, (30, 38, 84), (x + 5, y - 5), 5)
        shine(fruit, x - 15, y - 13, 13, 18, 20, 150)
        s.blit(fruit, (0, 0))
    return s


def chanterelle():
    def gills(d):
        for k in range(-7, 8):
            pygame.draw.lines(d, (206, 122, 18, 170), False, [(96 + k * 3, 138), (96 + k * 5.5, 104), (96 + k * 9.5, 76)], 3)
    s = body((240, 172, 40), [(96, 170), (78, 158), (74, 128), (52, 98), (26, 76), (34, 58), (70, 62), (96, 56), (124, 62), (160, 56), (168, 76), (140, 98), (118, 128), (114, 158)], 13, 88, 40, gills)
    top = body((250, 196, 66), [(24, 72), (34, 48), (66, 50), (96, 40), (128, 48), (160, 46), (170, 70), (134, 80), (96, 76), (60, 82)], 10, 60, 40)
    s.blit(top, (0, 0))
    inside = layer(192, 192)
    inside.fill((206, 128, 22, 0))
    pygame.draw.ellipse(inside, (206, 128, 22, 190), (66, 52, 62, 20))
    s.blit(pygame.transform.gaussian_blur(inside, 4), (0, 0))
    return s


# --- Petites bêtes (bonus) : elles regardent vers la droite ---

def mouse():
    s = layer(256, 192)
    tail = [(66 - t * 7, 98 + 16 * sin(t * .75)) for t in range(9)]
    for a, b in zip(tail, tail[1:]):
        pygame.draw.line(s, (206, 150, 140), a, b, 7)
    for x, y in ((98, 62), (98, 134), (164, 70), (164, 126)):
        pygame.draw.ellipse(s, (222, 170, 158), (x - 11, y - 7, 24, 14))
    furry = layer(256, 192)
    pygame.draw.polygon(furry, (178, 148, 120), smooth([(56, 98), (72, 66), (116, 54), (156, 68), (196, 88), (214, 98), (196, 108), (156, 128), (116, 142), (72, 130)], 8))
    on_top(furry, lambda d: [pygame.draw.line(d, (*vary((204, 178, 148), 24), 120), (x, y), (x - 11, y + random.uniform(-3, 3)), 2) for x, y in scatter(330, 60, 54, 206, 142)])
    s.blit(relief(furry, 18, 90, 44), (0, 0))
    for y in (68, 128):
        ear = layer(256, 192)
        pygame.draw.circle(ear, (160, 128, 104), (152, y), 20)
        relief(ear, 5, 80, 40)
        pygame.draw.circle(ear, (222, 170, 158), (154, y), 12)
        s.blit(ear, (0, 0))
    for y in (84, 112):
        pygame.draw.circle(s, (24, 18, 16), (186, y), 6)
        pygame.draw.circle(s, (255, 255, 255), (184, y - 2), 2)
    pygame.draw.circle(s, (222, 130, 130), (213, 98), 6)
    for y in (-1, 1):
        for k in (14, 24):
            pygame.draw.line(s, (232, 222, 208), (204, 98 + 4 * y), (212 - k * .2, 98 + y * (k + 8)), 2)
    return s


def crab():
    s = layer(256, 192)
    shell, dark = (222, 92, 44), (168, 56, 26)
    for side in (-1, 1):
        for k in range(3):
            x0, y0 = 110 + k * 20, 96 + side * 36
            pygame.draw.lines(s, dark, False, [(x0, y0), (x0 - 14 + k * 10, y0 + side * 26), (x0 - 24 + k * 14, y0 + side * 44)], 10)
        pygame.draw.lines(s, dark, False, [(156, 96 + side * 30), (184, 96 + side * 48), (200, 96 + side * 40)], 14)
        claw = layer(256, 192)
        pygame.draw.polygon(claw, shell, smooth([(188, 96 + side * 50), (204, 96 + side * 64), (232, 96 + side * 50), (240, 96 + side * 28), (224, 96 + side * 38), (226, 96 + side * 16), (204, 96 + side * 24)], 6))
        s.blit(relief(claw, 8, 90, 50), (0, 0))
        pygame.draw.line(s, dark, (160, 96 + side * 14), (176, 96 + side * 18), 6)
        pygame.draw.circle(s, (250, 246, 236), (179, 96 + side * 19), 9)
        pygame.draw.circle(s, (24, 18, 16), (181, 96 + side * 19), 5)
    back = layer(256, 192)
    pygame.draw.polygon(back, shell, smooth([(92, 96), (102, 60), (136, 46), (162, 62), (170, 96), (162, 130), (136, 146), (102, 132)], 8))
    on_top(back, lambda d: [pygame.draw.circle(d, (250, 176, 120, 120), (x, y), random.uniform(2, 5)) for x, y in scatter(46, 98, 56, 160, 136)])
    s.blit(relief(back, 16, 100, 56), (0, 0))
    return s


def with_shadow(s, height=9, shade=125):
    out = layer(*s.get_size())
    stamp(out, s, s.get_width() / 2, s.get_height() / 2, height=height, shade=shade)
    return out


FRUITS = {'fraise': strawberry, 'pomme': apple, 'cerises': cherries, 'pasteque': watermelon, 'orange': orange, 'coco': coconut,
          'framboise': raspberry, 'myrtilles': blueberries, 'girolle': chanterelle}


def paint_all():
    """Tous les objets, réduits à leur taille finale (64 pixels par case)."""
    random.seed(4)
    out = {name: with_shadow(make()) for name, make in FRUITS.items()}
    little_mouse, little_crab = mouse(), crab()
    for way, angle in (('right', 0), ('up', 90), ('left', 180), ('down', 270)):  # L'ombre reste toujours du même côté
        out['souris-' + way] = with_shadow(pygame.transform.rotate(little_mouse, angle))
        out['crabe-' + way] = with_shadow(pygame.transform.rotate(little_crab, angle + 90))  # Le crabe marche de travers
    out.update(etiquette=label(), score=slate(9.4, 2.15), ardoise=slate(14, 10.4, .34))
    return {name: pygame.transform.smoothscale(s, (s.get_width() // 2, s.get_height() // 2)) for name, s in out.items()}
