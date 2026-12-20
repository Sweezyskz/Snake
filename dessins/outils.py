"""Outils de dessin partagés par les trois décors et les petits objets."""
import math
import random
from math import cos, sin, pi

import pygame

U = 128  # Pixels par case pendant le dessin ; tout est réduit de moitié à la fin
COLS, ROWS = 42, 22  # Taille de l'image complète, en cases
WIDTH, HEIGHT = COLS * U, ROWS * U
SIDE = 5  # Décor en plus à gauche et à droite, visible quand la fenêtre est large
BOARD = pygame.Rect((SIDE + 3) * U, 3 * U, 26 * U, 16 * U)  # La zone de jeu


def layer(w, h):
    return pygame.Surface((round(w), round(h)), pygame.SRCALPHA)


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def vary(color, amount):
    d = random.uniform(-amount, amount)
    return tuple(max(0, min(255, round(c + d + random.uniform(-amount, amount) / 3))) for c in color)


def smooth(points, n=8):
    """Courbe fermée et souple qui passe par tous les points."""
    out = []
    for i in range(len(points)):
        p0, p1, p2, p3 = (points[(i + k) % len(points)] for k in (-1, 0, 1, 2))
        for k in range(n):
            t = k / n
            out.append(tuple(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                for a, b, c, d in zip(p0, p1, p2, p3)))
    return out


def noise(w, h, grain, low, high):
    """Taches douces et aléatoires, entre deux couleurs."""
    small = pygame.Surface((max(2, round(w / grain)), max(2, round(h / grain))))
    for x in range(small.get_width()):
        for y in range(small.get_height()):
            small.set_at((x, y), mix(low, high, random.random()))
    return pygame.transform.gaussian_blur(pygame.transform.smoothscale(small, (round(w), round(h))), max(1, round(grain / 4)))


def grains(w, h, tones):
    """Bruit fin, pixel par pixel. tones : liste de (proportion, gris)."""
    palette = []
    for share, tone in tones:
        palette += [(tone, tone, tone)] * round(share * 256)
    palette = (palette + [palette[-1]] * 256)[:256]
    s = pygame.image.frombuffer(random.randbytes(w * h), (w, h), 'P')
    s.set_palette(palette)
    return s.convert(pygame.Surface((1, 1), 0, 32))


def relief(s, size, dark=90, light=60):
    """Donne du volume : le soleil vient d'en haut à gauche."""
    outside = pygame.mask.from_surface(s, 127).to_surface(
        pygame.Surface(s.get_size(), 0, 32), setcolor=(0, 0, 0), unsetcolor=(255, 255, 255))
    outside = pygame.transform.gaussian_blur(outside, size)
    for sign, strength, mode in ((-1, dark, pygame.BLEND_RGB_SUB), (1, light, pygame.BLEND_RGB_ADD)):
        edge = outside.copy()
        edge.fill((strength,) * 3, special_flags=pygame.BLEND_RGB_MULT)
        s.blit(edge, (sign * size * 0.7, sign * size * 0.7), special_flags=mode)
    return s


def shadow_of(s, blur, shade, color=(18, 22, 12)):
    pad = blur * 2
    shape = layer(s.get_width() + 2 * pad, s.get_height() + 2 * pad)
    shape.fill((*color, 0))
    pygame.mask.from_surface(s, 100).to_surface(shape, setcolor=(*color, shade), unsetcolor=None, dest=(pad, pad))
    return pygame.transform.gaussian_blur(shape, blur), pad


def stamp(dst, s, x, y, angle=0, scale=1, height=16, shade=120):
    """Pose un dessin sur le décor, avec son ombre portée."""
    if angle or scale != 1:
        s = pygame.transform.rotozoom(s, angle, scale)
    rect = s.get_rect(center=(round(x), round(y)))
    if height:
        shadow, pad = shadow_of(s, max(2, round(height * 0.55)), shade)
        dst.blit(shadow, rect.move(round(height * 0.7) - pad, height - pad))
    dst.blit(s, rect)


def put(dst, s, col, row, angle=0, scale=1, height=16, shade=120):
    """Comme stamp, mais en cases ; la colonne 0 est le bord gauche d'une fenêtre étroite."""
    stamp(dst, s, (SIDE + col) * U, row * U, angle, scale, height, shade)


def blob(w, h, power=2, rough=0.0, n=14):
    """Contour arrondi irrégulier. power=2 : ellipse ; plus grand : presque un rectangle."""
    pts = []
    for i in range(n):
        a = 2 * pi * i / n
        r = (abs(cos(a)) ** power + abs(sin(a)) ** power) ** (-1 / power) * random.uniform(1 - rough, 1 + rough)
        pts.append((cos(a) * r * w / 2, sin(a) * r * h / 2))
    return smooth(pts)


def move(points, x, y):
    return [(px + x, py + y) for px, py in points]


def clip_to(s, shape):
    """Ne garde de s que ce qui se trouve sur shape."""
    keep = pygame.mask.from_surface(shape, 127).to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(255, 255, 255, 0))
    s.blit(keep, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    return s


def leaf(length, width, color, peak=0.45, round_=0.8, wave=0.0, waves=5, vein=0.35, veins=5):
    """Feuille (ou pétale) pointant vers la droite, attache au bord gauche."""
    mid = width + 6
    s = layer(length + 12, mid * 2)
    k = math.log(0.5) / math.log(peak)
    phase = random.uniform(0, 6)
    top, bottom, rib = [], [], []
    for i in range(29):
        t = i / 28
        half = width * max(0.0, sin(pi * t ** k)) ** round_
        x = 5 + t * length
        top.append((x, mid - half * (1 + wave * sin(t * 2 * pi * waves + phase))))
        bottom.append((x, mid + half * (1 + wave * sin(t * 2 * pi * waves + phase + 2))))
        rib.append((x, mid))
    pygame.draw.polygon(s, color, top + bottom[::-1])
    pygame.draw.polygon(s, mix(color, (10, 25, 15), 0.16), rib + bottom[::-1])
    if vein:
        light = mix(color, (245, 250, 215), vein)
        for i in range(1, veins + 1):
            j = round(i / (veins + 1) * 0.85 * 28)
            j2 = min(28, j + 5)
            for edge in (top, bottom):
                pygame.draw.line(s, light, rib[j], (edge[j2][0], mid + (edge[j2][1] - mid) * 0.78), 2)
        pygame.draw.polygon(s, light, [(5, mid - 3), (5 + length * 0.92, mid), (5, mid + 3)])
    pygame.draw.polygon(s, mix(color, (10, 25, 15), 0.45), top + bottom[::-1], 2)
    return s


def rosette(*rings):
    """Feuilles en couronnes, vues du dessus. rings : (nombre, longueur, fabrique de feuille)."""
    size = max(r[1] for r in rings) * 2.4
    s = layer(size, size)
    for count, length, make in rings:
        start = random.uniform(0, 360)
        for i in range(count):
            angle = start + i * 360 / count + random.uniform(-5, 5)
            img = pygame.transform.rotozoom(make(), angle, random.uniform(0.92, 1.06))
            a = math.radians(angle)
            s.blit(img, img.get_rect(center=(size / 2 + cos(a) * length / 2, size / 2 - sin(a) * length / 2)))
    return s


def frond(length, width, color, pairs=17, lean=58, slim=0.2):
    """Fronde de fougère ou palme, pointant vers la droite."""
    s = layer(length + 30, width * 2.3)
    mid = s.get_height() / 2
    for i in range(pairs):
        t = i / pairs
        size = width * (1 - t) ** 0.75 * min(1, 0.45 + t * 4) + 8
        for side in (-1, 1):
            angle = side * lean * (1 - 0.35 * t)
            tint = vary(mix(color, (206, 222, 120), t * 0.35), 7)
            img = pygame.transform.rotozoom(leaf(size, max(3, size * slim), tint, 0.35, 0.8, 0, 1, 0.22, 0), angle, 1)
            a = math.radians(angle)
            s.blit(img, img.get_rect(center=(12 + t * length + cos(a) * size / 2, mid - sin(a) * size / 2)))
    pygame.draw.polygon(s, mix(color, (40, 34, 16), 0.35), [(8, mid - 5), (12 + length, mid), (8, mid + 5)])
    return s


def tuft(size, dark, light, n=26, blade=0.05):
    """Touffe d'herbe vue du dessus."""
    s = layer(size * 2.2, size * 2.2)
    c = size * 1.1
    for i in range(n):
        a, r = random.uniform(0, 2 * pi), size * random.uniform(0.5, 1)
        bend = random.uniform(-0.5, 0.5)
        w = size * blade + 1
        nx, ny = -sin(a) * w, cos(a) * w
        mx, my = c + cos(a) * r * 0.55, c + sin(a) * r * 0.55
        tip = (c + cos(a + bend) * r, c + sin(a + bend) * r)
        pygame.draw.polygon(s, vary(mix(dark, light, i / n), 8),
                            [(c + nx, c + ny), (mx + nx, my + ny), tip, (mx - nx, my - ny), (c - nx, c - ny)])
    return s


def scatter(n, x0, y0, x1, y1):
    for _ in range(n):
        yield random.uniform(x0, x1), random.uniform(y0, y1)


def darken(dst, shape, color):
    """Assombrit le décor sous une forme blanche floutée (color : teinte de l'ombre)."""
    tint = shape.copy()
    tint.fill(tuple(255 - c for c in color), special_flags=pygame.BLEND_RGB_MULT)
    white = pygame.Surface(dst.get_size(), 0, 32)
    white.fill((255, 255, 255))
    white.blit(tint, (0, 0), special_flags=pygame.BLEND_RGB_SUB)
    dst.blit(white, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
