"""Dessin du serpent : corps souple, motif de peau, tête, langue, et le mot « snake » de l'écran titre."""
import math

import pygame

CELL = 64  # Pixels par case sur l'image de travail
STEP = 1 / 7  # Écart entre deux points du dos, en cases
RADIUS = 0.40 * CELL

# Chaque paysage a son serpent, inspiré d'une espèce réelle
SKINS = {
    # Serpent des blés : orange, selles rouge brique
    'jardin': dict(edge=(70, 30, 16), shade=(172, 84, 30), base=(230, 138, 58), light=(250, 190, 118),
                   mark='saddles', color=(176, 50, 28), mark_edge=(84, 22, 14), eye=(250, 196, 70)),
    # Tricot rayé : bleu-gris à anneaux noirs, museau jaune ; on le croise vraiment sur les plages
    'plage': dict(edge=(20, 26, 38), shade=(84, 116, 146), base=(140, 180, 206), light=(166, 200, 221),
                  mark='bands', color=(30, 36, 50), mark_edge=(47, 56, 75), eye=(236, 226, 190)),
    # Python vert : pointillé blanc le long du dos
    'foret': dict(edge=(20, 52, 22), shade=(52, 124, 42), base=(110, 192, 62), light=(184, 232, 116),
                  mark='dashes', color=(250, 248, 206), mark_edge=(64, 140, 48), eye=(246, 222, 120)),
}


def smooth(points, n=6, closed=True):
    """Courbe souple passant par tous les points."""
    out = []
    count = len(points)
    for i in range(count if closed else count - 1):
        if closed:
            p = [points[(i + k) % count] for k in (-1, 0, 1, 2)]
        else:
            p = [points[max(0, min(count - 1, i + k))] for k in (-1, 0, 1, 2)]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                             for a, b, c, d in zip(*p)))
    return out if closed else out + [points[-1]]


def mirror(points):
    """Complète un contour dessiné d'un seul côté de l'axe."""
    return points + [(x, -y) for x, y in points[::-1] if y]


# Contours de la tête, en cases : x vers l'avant, y vers le côté
HEAD = smooth(mirror([(-0.40, 0.28), (-0.16, 0.42), (0.10, 0.44), (0.34, 0.35), (0.53, 0.20), (0.62, 0)]), 5)
CHEEK = smooth([(-0.46, 0.14), (-0.12, 0.20), (0.16, 0.23), (0.17, 0.34), (-0.10, 0.34), (-0.42, 0.27)], 4)
ARROW = smooth(mirror([(-0.48, 0.07), (-0.26, 0.14), (-0.02, 0.09), (0.20, 0)]), 4)
# Selle du serpent des blés : x le long du dos en pixels, y en fraction du rayon
SADDLE = smooth(mirror([(-18, 0.36), (-9, 0.76), (0, 0.82), (9, 0.76), (18, 0.36)]), 3)
MUZZLE = smooth(mirror([(0.18, 0.40), (0.34, 0.345), (0.53, 0.20), (0.62, 0)]) + [(0.28, -0.14), (0.32, 0), (0.28, 0.14)], 4)


def radii(count, bulges):
    """Rayon du corps en chaque point : cou fin, queue effilée, bosse des proies avalées."""
    out = []
    taper = min(4.0, count * STEP * 0.75)
    for i in range(count):
        depth = i * STEP
        left = (count - 1 - i) * STEP
        r = RADIUS * (0.78 + 0.22 * min(1, depth / 1.3))
        if left < taper:
            r *= 0.10 + 0.90 * math.sin(left / taper * math.pi / 2) ** 0.85
        for b in bulges:
            if abs(depth - b) < 1.1:
                r += 0.11 * CELL * math.exp(-((depth - b) / 0.55) ** 2) * min(1, left / 2)
        out.append(r)
    return out


def ribbon(spine, first, last, scale=1.0, grow=0.0, lift=0.0):
    """Bande qui suit le dos, du point first au point last. lift la décale vers le côté éclairé (soleil en haut à gauche)."""
    left, right = [], []
    for x, y, nx, ny, r in spine[first:last]:
        w = r * scale + grow
        side = -(nx + ny) * r * lift
        left.append((x + nx * (side + w), y + ny * (side + w)))
        right.append((x + nx * (side - w), y + ny * (side - w)))
    return left + right[::-1]


def draw_marks(surface, spine, skin, first, last):
    """Motif de la peau, pour les marques centrées entre first et last."""
    end = len(spine) - 3
    if skin['mark'] == 'saddles':
        for i in range(first - first % 7, last, 7):
            if first <= i < last and 4 < i < end - 4:
                x, y, nx, ny, r = spine[i]
                saddle = [(x + ny * u + nx * r * v, y - nx * u + ny * r * v) for u, v in SADDLE]
                pygame.draw.polygon(surface, skin['color'], saddle)
                pygame.draw.polygon(surface, skin['mark_edge'], saddle, 3)
                pygame.draw.polygon(surface, (212, 88, 50), ribbon(spine, i - 1, i + 2, 0.2, 0, 0.34))
    elif skin['mark'] == 'bands':
        for i in range(first - first % 5, last, 5):
            if first <= i < last and 3 < i < end - 2:
                pygame.draw.polygon(surface, skin['color'], ribbon(spine, i - 1, i + 2, 1.0, 1))
                pygame.draw.polygon(surface, skin['mark_edge'], ribbon(spine, i - 1, i + 2, 0.26, 0, 0.42))
    else:
        for i in range(first - first % 3, last, 3):
            if first <= i < last and 2 < i < end:
                x, y, nx, ny, r = spine[i]
                big = 0.30 if i % 2 else 0.20
                pygame.draw.polygon(surface, skin['color'], [(x - ny * r * 0.42, y + nx * r * 0.42), (x + nx * r * big, y + ny * r * big),
                                                             (x + ny * r * 0.42, y - nx * r * 0.42), (x - nx * r * big, y - ny * r * big)])


def draw_head(surface, x, y, angle, skin, tongue=0.0, gulp=0.0, stunned=False):
    ca, sa = math.cos(angle) * CELL, math.sin(angle) * CELL
    wide = 1 + 0.16 * gulp

    def place(points, scale=1.0, dx=0.0, dy=0.0):
        return [(x + dx + (px * ca - py * wide * sa) * scale, y + dy + (px * sa + py * wide * ca) * scale) for px, py in points]

    if tongue:
        reach = 0.58 + 0.46 * tongue
        wave = 0.05 * math.sin(tongue * 9)
        root, fork = place([(0.55, 0), (reach - 0.12, wave)])
        pygame.draw.line(surface, (150, 24, 40), root, fork, 5)
        for side in (-1, 1):
            pygame.draw.line(surface, (150, 24, 40), fork, place([(reach + 0.06, wave + side * 0.09)])[0], 4)
    pygame.draw.polygon(surface, skin['edge'], place(HEAD, 1.11))
    pygame.draw.polygon(surface, skin['shade'], place(HEAD))
    pygame.draw.polygon(surface, skin['base'], place(HEAD, 0.88, -2.5, -2.5))
    pygame.draw.polygon(surface, skin['light'], place(HEAD, 0.46, -6, -6))
    if skin['mark'] == 'saddles':
        pygame.draw.polygon(surface, skin['color'], place(ARROW))
        for flip in (1, -1):
            pygame.draw.polygon(surface, skin['color'], place([(px, py * flip) for px, py in CHEEK]))
    elif skin['mark'] == 'bands':
        pygame.draw.polygon(surface, skin['color'], place(HEAD, 0.98))
        pygame.draw.polygon(surface, skin['mark_edge'], place(HEAD, 0.34, -7, -7))
        pygame.draw.polygon(surface, (244, 206, 92), place(MUZZLE))
    else:
        for px, py in ((-0.24, 0), (-0.06, 0.07), (-0.10, -0.09), (0.12, 0.02)):
            pygame.draw.circle(surface, skin['color'], place([(px, py)])[0], 3.4)
    for side in (-1, 1):
        eye = place([(0.19, side * 0.31)])[0]
        pygame.draw.circle(surface, skin['edge'], eye, 9.5)
        if stunned:  # Sonné : les yeux se ferment
            a, b = place([(0.11, side * 0.32), (0.27, side * 0.29)])
            pygame.draw.line(surface, skin['eye'], a, b, 4)
        else:
            pygame.draw.circle(surface, skin['eye'], eye, 7.6)
            pygame.draw.circle(surface, (16, 12, 12), place([(0.205, side * 0.31)])[0], 4.7)
            pygame.draw.circle(surface, (255, 255, 255), (eye[0] - 2.2, eye[1] - 2.2), 1.9)
        pygame.draw.circle(surface, skin['edge'], place([(0.50, side * 0.07)])[0], 2.2)


def draw_shadow(surface, spine, shade=(150, 152, 168), offset=(9, 13)):
    """Ombre douce au sol : dessinée quatre fois plus petite, puis agrandie."""
    xs, ys = [p[0] for p in spine], [p[1] for p in spine]
    area = pygame.Rect(min(xs) - 60, min(ys) - 60, max(xs) - min(xs) + 130, max(ys) - min(ys) + 130).clip(surface.get_rect())
    if area.w < 8 or area.h < 8:
        return
    small = pygame.Surface((area.w // 4 + 1, area.h // 4 + 1), 0, surface)
    small.fill((255, 255, 255))
    ox, oy = offset[0] - area.x, offset[1] - area.y
    for x, y, _, _, r in spine[::2]:
        pygame.draw.circle(small, shade, ((x + ox) / 4, (y + oy) / 4), max(1, r / 4))
    x, y = spine[0][:2]
    pygame.draw.circle(small, shade, ((x + ox) / 4, (y + oy) / 4), RADIUS / 4)
    big = pygame.transform.smoothscale(small, (small.get_width() * 4, small.get_height() * 4))
    surface.blit(big, area.topleft, special_flags=pygame.BLEND_RGB_MULT)


def draw_snake(surface, points, skin, angle, bulges=(), tongue=0.0, gulp=0.0, stunned=False, crossing=False):
    """points : ligne du dos en pixels, de la tête vers la queue, un point tous les STEP.

    Le corps est peint par tronçons, queue d'abord. crossing : tronçons courts, car il passe par-dessus lui-même (écran titre)."""
    count = len(points)
    size = radii(count, bulges)
    spine = []
    for i, (x, y) in enumerate(points):
        ax, ay = points[max(0, i - 1)]
        bx, by = points[min(count - 1, i + 1)]
        dx, dy = ax - bx, ay - by
        d = math.hypot(dx, dy) or 1
        spine.append((x, y, -dy / d, dx / d, size[i]))
    draw_shadow(surface, spine)
    x, y, _, _, r = spine[-1]  # Bout de la queue, arrondi
    pygame.draw.circle(surface, skin['edge'], (x, y), r + 4.5)
    pygame.draw.circle(surface, skin['shade'], (x, y), r)
    layers = ((skin['edge'], 1, 4.5, 0), (skin['shade'], 1, 0, 0), (skin['base'], 0.84, 0, 0.12), (skin['light'], 0.30, 0, 0.42))
    chunk = 4 if crossing else 28
    for start in range((count - 1) // chunk * chunk, -1, -chunk):
        stop = min(count, start + chunk + 1)
        for over, (color, scale, grow, lift) in enumerate(layers):  # Chaque couche déborde un peu plus, pour cacher la jointure
            if stop - start > 1:
                pygame.draw.polygon(surface, color, ribbon(spine, start, min(count, stop + over), scale, grow, lift))
        draw_marks(surface, spine, skin, start + 5, start + chunk + 5)
    x, y = points[0]
    draw_head(surface, x, y, angle, skin, tongue, gulp, stunned)


def resample(points, step):
    """Redécoupe une courbe en points régulièrement espacés."""
    out, left = [points[0]], step
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        d = math.hypot(x1 - x0, y1 - y0)
        done = 0.0
        while d - done >= left:
            done += left
            left = step
            out.append((x0 + (x1 - x0) * done / d, y0 + (y1 - y0) * done / d))
        left -= d - done
    return out


# Le mot « snake » en écriture cursive, d'un seul trait : x vers la droite, y vers le haut, unité = hauteur du « n »
WORD = [(-9, 0.05), (-7, -0.04), (-5, 0.07), (-3, -0.03), (-1.4, 0.06), (-0.6, 0.04),
        (0.0, 0.0), (0.42, 0.0), (0.70, 0.22), (0.56, 0.46), (0.26, 0.60), (0.16, 0.84), (0.40, 1.03), (0.74, 1.0),  # s
        (1.02, 0.84), (1.12, 0.50), (1.12, 0.16), (1.22, 0.02), (1.32, 0.18), (1.38, 0.56), (1.58, 0.92), (1.86, 1.0),  # n
        (2.08, 0.80), (2.12, 0.42), (2.22, 0.10), (2.48, -0.02),
        (2.86, 0.02), (3.12, 0.20), (3.18, 0.60), (3.04, 0.92), (2.80, 1.0), (2.56, 0.78), (2.50, 0.40), (2.68, 0.07),  # a
        (2.96, 0.08), (3.14, 0.36), (3.22, 0.78), (3.34, 0.98), (3.46, 0.80), (3.48, 0.38), (3.60, 0.05), (3.86, 0.0),
        (4.18, 0.36), (4.42, 1.0), (4.48, 1.62), (4.32, 1.94), (4.14, 1.72), (4.10, 1.1), (4.10, 0.40), (4.16, 0.04),  # k
        (4.28, 0.12), (4.36, 0.48), (4.60, 0.82), (4.90, 0.86), (4.94, 0.62), (4.62, 0.46), (4.54, 0.40), (4.82, 0.22), (5.12, 0.0),
        (5.44, 0.06), (5.78, 0.36), (6.04, 0.72), (5.92, 1.0), (5.64, 0.96), (5.46, 0.62), (5.56, 0.20), (5.88, 0.0),  # e
        (6.26, 0.12), (6.56, 0.44), (6.76, 0.84)]


def name_path(left, base, height):
    """Trajet du serpent qui écrit son nom. Renvoie les points et le nombre de points qu'occupe le mot."""
    curve = smooth([(left + x * height, base - y * height) for x, y in WORD], 12, closed=False)
    points = resample(curve, STEP * CELL)
    start = next(i for i, p in enumerate(points) if p[0] > left - 0.3 * height)
    return points, len(points) - start
