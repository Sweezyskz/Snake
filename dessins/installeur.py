"""Icône du jeu et images de l'assistant d'installation, avec le serpent et le jardin du jeu."""
import io
import math
import struct

import pygame

from serpent import CELL, SKINS, STEP, draw_snake, resample, smooth


def snake(surface, points, tongue=0.0):
    """Serpent du jardin qui passe par ces points, de la tête à la queue."""
    body = resample(smooth(points, 16, closed=False), STEP * CELL)
    (x1, y1), (x0, y0) = body[0], body[3]
    draw_snake(surface, body, SKINS['jardin'], math.atan2(y1 - y0, x1 - x0), tongue=tongue)


def paint_icon():
    """Un S, prêt à croquer une fraise."""
    s = pygame.Surface((288, 288), pygame.SRCALPHA)
    snake(s, [(176, 66), (108, 42), (48, 78), (74, 136), (150, 150), (222, 180), (216, 238), (140, 250), (66, 236), (24, 204)])
    s.blit(pygame.transform.smoothscale(pygame.image.load('images/fraise.png').convert_alpha(), (118, 118)), (172, 14))
    return pygame.transform.scale2x(pygame.transform.scale2x(s))  # Très grand : les bords seront lisses une fois réduit


def paint_wizard():
    """Image de 493 x 312 pixels : à gauche, il passe par-dessus le muret ; à droite, la place du texte."""
    s = pygame.image.load('images/jardin.jpg').convert().subsurface((300, 545, 328, 624)).copy()
    snake(s, [(252, 170), (196, 148), (136, 184), (152, 246), (232, 286), (268, 354), (196, 412), (110, 434), (60, 504), (120, 564), (170, 664)], tongue=0.6)
    s.blit(pygame.image.load('images/fraise.png').convert_alpha(), (224, 44))
    page = pygame.Surface((493, 312), depth=24)
    page.fill((240, 240, 240))  # Le gris des fenêtres de Windows
    page.blit(pygame.transform.smoothscale(s, (164, 312)), (0, 0))
    return page


def save_ico(image, path):
    """Un fichier .ico contient une image PNG par taille."""
    sizes, pngs = (16, 20, 24, 32, 40, 48, 64, 128, 256), []
    for size in sizes:
        file = io.BytesIO()
        pygame.image.save(pygame.transform.smoothscale(image, (size, size)), file, 'icone.png')
        pngs.append(file.getvalue())
    start = 6 + 16 * len(sizes)
    with open(path, 'wb') as ico:
        ico.write(struct.pack('<3H', 0, 1, len(sizes)))
        for size, png in zip(sizes, pngs):
            ico.write(struct.pack('<4B2H2I', size % 256, size % 256, 0, 0, 1, 32, len(png), start))
            start += len(png)
        ico.write(b''.join(pngs))


def paint_all():
    icon = paint_icon()
    pygame.image.save(pygame.transform.smoothscale(icon, (64, 64)), 'images/icone.png')
    save_ico(icon, 'installeur/icone.ico')
    pygame.image.save(paint_wizard(), 'installeur/fond.bmp')
    banner = pygame.Surface((493, 58), depth=24)
    banner.fill((255, 255, 255))
    banner.blit(pygame.transform.smoothscale(icon, (50, 50)), (435, 4))
    pygame.image.save(banner, 'installeur/bandeau.bmp')
