"""Vérifie les règles du jeu, sans ouvrir de fenêtre : python test_snake.py"""
import contextlib
import os
import tempfile

os.environ['SDL_VIDEODRIVER'] = os.environ['SDL_AUDIODRIVER'] = 'dummy'

import main

main.open_window()
main.play_sound = lambda name: None
for fruits, _ in main.PLACES.values():
    for kind in fruits:
        main.picture(kind)
os.chdir(tempfile.mkdtemp())  # Tout ce que le test enregistre va là, jamais dans le vrai data.txt


def new_game(path, direction):
    game = main.Game()
    game.started, game.direction, game.length = True, direction, len(path)
    tail = path[-1]
    game.path = path + [tail, tail]
    game.fruit = (25, 15)
    return game


# Haut puis gauche dans le même instant : deux virages, pas un demi-tour mortel
game = new_game([(8, 8), (7, 8), (6, 8), (5, 8), (4, 8)], 'right')
game.turn('up')
game.turn('left')
game.step()
game.step()
assert game.path[:2] == [(7, 7), (8, 7)] and not game.over

# Demi-tour direct : ignoré
game = new_game([(8, 8), (7, 8), (6, 8)], 'right')
game.turn('left')
game.step()
assert game.path[0] == (9, 8)

# Au départ, on peut partir dans les quatre directions
for way, (dx, dy) in main.MOVES.items():
    game = main.Game()
    x, y = game.path[0]
    game.turn(way)
    game.step()
    assert game.path[0] == (x + dx, y + dy) and not game.over, way

# Un fruit : un point, une case de plus, et un nouveau fruit ailleurs que sur le serpent
game = new_game([(8, 8), (7, 8), (6, 8)], 'right')
game.fruit = (8, 8)
game.step()
assert (game.score, game.length) == (1, 4) and game.path[:4] == [(9, 8), (8, 8), (7, 8), (6, 8)]
assert game.fruit not in game.path[1:4]

# Un record battu est enregistré tout de suite, même si on quitte ensuite sans perdre
main.settings['best'] = 0
main.load_data()
assert main.settings['best'] == 1 and game.to_beat == 0

# Partir vers la gauche retourne le serpent : le fruit ne doit pas se retrouver dessous
game = main.Game()
game.fruit = (10, 8)
game.turn('left')
assert game.fruit not in game.path[:game.length]

# Il reste une seule case libre, celle que la queue vient de quitter : le dernier fruit y tombe et la partie continue
snake = [(x if y % 2 else 25 - x, y) for y in range(16) for x in range(26)]
game = new_game(snake[1:], 'right')
game.path[-2:] = snake[:1] * 2
game.fruit = snake[1]
game.step()
assert not game.over and game.fruit == snake[0]
game.step()
assert game.over == 'full' and len(set(game.path[:416])) == 416

# Suivre le bout de sa queue est permis, mordre son corps ne l'est pas
loop = [(5, 5), (6, 5), (6, 6), (5, 6)]
game = new_game(loop, 'down')
game.step()
assert not game.over
game = new_game(loop + [(4, 6)], 'down')
game.step()
assert game.over == 'bite'

# Le mur
game = new_game([(25, 3), (24, 3), (23, 3)], 'right')
game.step()
assert game.over == 'wall'

# data.txt : les anciens formats et un fichier abîmé restent lisibles
for content, best, lang in (("Mw==\nen\nwasd\n", 3, 'en'), ("\ufeffMTI=\nen\n", 12, 'en'), ("MTA=\nfr\nwasd\nplage\nrapide\non\n", 10, 'fr'), ("", 0, 'fr'), ("###\nxx\n\n\n", 0, 'fr')):
    main.settings.update(best=0, lang='fr', control='arrow')
    with open("data.txt", "w", encoding="utf-8") as file:
        file.write(content)
    with contextlib.redirect_stdout(None):  # Un fichier abîmé affiche un message, c'est normal
        main.load_data()
    assert (main.settings['best'], main.settings['lang']) == (best, lang), content
main.settings.update(best=41, place='plage', volume='30')
main.save_data()
main.settings.update(best=0, place='jardin', volume='70')
main.load_data()
assert (main.settings['best'], main.settings['place'], main.settings['volume']) == (41, 'plage', '30')

# Volume : il s'arrête à 0 et à 100, et M coupe le son puis retrouve le niveau d'avant
for start, step, end in (('100', 1, '100'), ('0', -1, '0'), ('30', 1, '40')):
    main.settings['volume'] = start
    main.change('volume', step)
    assert main.settings['volume'] == end
for end in ('0', 'relance', '40'):
    if end == 'relance':
        main.settings.update(volume='70', before_mute='70')
        main.load_data()
        continue
    main.pygame.event.post(main.pygame.event.Event(main.pygame.KEYDOWN, key=main.pygame.K_m))
    list(main.read_events())
    assert main.settings['volume'] == end

# Fermer la fenêtre au même instant qu'un choix : la fermeture n'est pas oubliée
for kind in (main.pygame.MOUSEBUTTONUP, main.pygame.QUIT):
    main.pygame.event.post(main.pygame.event.Event(kind))
next(main.read_events())
assert main.pygame.event.peek(main.pygame.QUIT)

print("Tout est bon.")
