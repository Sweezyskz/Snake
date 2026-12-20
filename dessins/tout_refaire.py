"""Refabrique les images et les sons du jeu. Inutile pour jouer : à lancer seulement après avoir modifié un dessin.

    python dessins/tout_refaire.py                  tout refaire (environ deux minutes)
    python dessins/tout_refaire.py jardin objets    seulement ce qui est cité
"""
import os
import sys

os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.append(os.getcwd())  # Pour serpent.py

import pygame

import foret
import installeur
import jardin
import objets
import plage
import sons

pygame.display.init()
pygame.display.set_mode((1, 1))
os.makedirs('images', exist_ok=True)
os.makedirs('sons', exist_ok=True)

wanted = sys.argv[1:] or ['jardin', 'plage', 'foret', 'objets', 'sons', 'installeur']
for name in wanted:
    print(name, '...')
    if name == 'objets':
        for picture, surface in objets.paint_all().items():
            pygame.image.save(surface, f'images/{picture}.png')
    elif name == 'sons':
        sons.make_all()
    elif name == 'installeur':
        installeur.paint_all()
    else:
        pygame.image.save({'jardin': jardin, 'plage': plage, 'foret': foret}[name].paint(), f'images/{name}.jpg')
print('Terminé.')
