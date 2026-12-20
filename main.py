"""Snake : trois paysages, un serpent et des fruits à croquer. Fait par undefined.boy."""
import base64
import math
import os
import random
import sys
from collections import deque
from datetime import datetime
from functools import lru_cache

import pygame

from serpent import CELL, SKINS, STEP, draw_snake, name_path

os.chdir(os.path.dirname(os.path.abspath(__file__)))  # Images et sons sont à côté de ce fichier
SAVES = ''  # Record, réglages et journal aussi...
if getattr(sys, 'frozen', False):  # ... sauf pour le jeu installé : ils restent alors même après une mise à jour
    SAVES = os.path.join(os.environ['APPDATA'], 'undefined.boy', 'Snake', '')
    os.makedirs(SAVES, exist_ok=True)
os.environ.setdefault('SDL_WINDOWS_DPI_AWARENESS', 'permonitorv2')  # Sinon Windows agrandit l'image en flou sur les écrans à 125 ou 150 %

# Tout est dessiné sur une grande image (64 pixels par case), réduite ensuite à la taille de la fenêtre
COLS, ROWS = 26, 16  # Terrain
LEFT, TOP = 8, 3  # Position du terrain dans le décor
SCENE_COLS, SCENE_ROWS = 42, 22  # Décor complet
NARROW_COLS = 32  # Partie du décor visible dans une fenêtre étroite
MIDDLE = SCENE_COLS / 2

CHALK, YELLOW_CHALK = (238, 236, 224), (250, 214, 112)
INK, INK_LIGHT = (58, 34, 18), (112, 62, 22)

PLACES = {  # Fruits et animal de chaque paysage
    'jardin': (('fraise', 'pomme', 'cerises'), 'souris'),
    'plage': (('pasteque', 'orange', 'coco'), 'crabe'),
    'foret': (('framboise', 'myrtilles', 'girolle'), 'souris'),
}
SPEEDS = {'lente': 5.5, 'normale': 8, 'rapide': 11}  # Cases par seconde

MOVES = {'up': (0, -1), 'down': (0, 1), 'left': (-1, 0), 'right': (1, 0)}
OPPOSITE = {'up': 'down', 'down': 'up', 'left': 'right', 'right': 'left'}
ARROWS = {pygame.K_UP: 'up', pygame.K_DOWN: 'down', pygame.K_LEFT: 'left', pygame.K_RIGHT: 'right'}
CONTROLS = {  # Les flèches marchent toujours, en plus du choix du joueur
    'arrow': {},
    'zqsd': {pygame.K_z: 'up', pygame.K_s: 'down', pygame.K_q: 'left', pygame.K_d: 'right'},
    'wasd': {pygame.K_w: 'up', pygame.K_s: 'down', pygame.K_a: 'left', pygame.K_d: 'right'},
}

TEXTS = {
    'fr': {
        'play': "Jouer", 'place': "Terrain", 'speed': "Vitesse", 'settings': "Réglages", 'quit': "Quitter",
        'control': "Touches", 'lang': "Langue", 'volume': "Volume", 'muted': "Muet", 'back': "Retour",
        'resume': "Reprendre", 'again': "Rejouer", 'restart': "Recommencer", 'menu': "Menu",
        'jardin': "Jardin", 'plage': "Plage", 'foret': "Sous-bois",
        'lente': "Tranquille", 'normale': "Normale", 'rapide': "Rapide",
        'arrow': "Flèches", 'zqsd': "ZQSD + flèches", 'wasd': "WASD + flèches",
        'fr': "Français", 'en': "English", 'author': "Fait par undefined.boy",
        'record': "Record", 'new_record': "Nouveau record !", 'pause': "Pause", 'start': "Choisis une direction",
        'lost': "Perdu !", 'won': "Gagné !", 'bite': "Tu t'es mordu la queue.", 'full': "Tu as rempli tout le terrain.",
        'wall_jardin': "Tu as foncé dans le muret.", 'wall_plage': "Tu as foncé dans la corde.", 'wall_foret': "Tu as foncé dans un tronc.",
        'keys_arrow': "Flèches", 'keys_zqsd': "ZQSD ou flèches", 'keys_wasd': "WASD ou flèches",
        'turn': "tourner", 'space': "Espace", 'stop': "pause", 'mute': "couper le son", 'fullscreen': "plein écran",
        'souris': "Une souris passe ? 5 points !", 'crabe': "Un crabe passe ? 5 points !",
    },
    'en': {
        'play': "Play", 'place': "Place", 'speed': "Speed", 'settings': "Settings", 'quit': "Quit",
        'control': "Controls", 'lang': "Language", 'volume': "Volume", 'muted': "Muted", 'back': "Back",
        'resume': "Resume", 'again': "Play again", 'restart': "Restart", 'menu': "Menu",
        'jardin': "Garden", 'plage': "Beach", 'foret': "Woods",
        'lente': "Relaxed", 'normale': "Normal", 'rapide': "Fast",
        'arrow': "Arrow keys", 'zqsd': "ZQSD + arrows", 'wasd': "WASD + arrows",
        'fr': "Français", 'en': "English", 'author': "Made by undefined.boy",
        'record': "Best", 'new_record': "New best score!", 'pause': "Paused", 'start': "Pick a direction",
        'lost': "Game over", 'won': "You win!", 'bite': "You bit your own tail.", 'full': "You filled the whole field.",
        'wall_jardin': "You ran into the wall.", 'wall_plage': "You ran into the rope.", 'wall_foret': "You ran into a log.",
        'keys_arrow': "Arrow keys", 'keys_zqsd': "ZQSD or arrows", 'keys_wasd': "WASD or arrows",
        'turn': "turn", 'space': "Space", 'stop': "pause", 'mute': "mute", 'fullscreen': "full screen",
        'souris': "See a mouse? It's worth 5!", 'crabe': "See a crab? It's worth 5!",
    },
}

# --- Réglages et record ---

# Valeurs possibles de chaque réglage, dans l'ordre du fichier data.txt (après le record)
CHOICES = {
    'lang': ('fr', 'en'),
    'control': ('arrow', 'zqsd', 'wasd'),
    'place': tuple(PLACES),
    'speed': tuple(SPEEDS),
    'volume': tuple(str(n) for n in range(0, 101, 10)),
    'before_mute': tuple(str(n) for n in range(10, 101, 10)),  # Volume à retrouver quand on remet le son
}
settings = {'best': 0, 'lang': 'fr', 'control': 'arrow', 'place': 'jardin', 'speed': 'normale',
            'volume': '70', 'before_mute': '70'}


def save_data():
    """Enregistre le record puis les réglages, une valeur par ligne."""
    try:
        with open(SAVES + "data.txt", "w", encoding="utf-8") as file:
            file.write(base64.b64encode(str(settings['best']).encode()).decode() + "\n")
            file.writelines(settings[name] + "\n" for name in CHOICES)
    except OSError as e:
        print(f"Erreur lors de la sauvegarde des données: {e}")


def load_data():
    """Relit data.txt. Une ligne absente ou abîmée garde sa valeur par défaut."""
    if not os.path.exists(SAVES + "data.txt"):
        return
    try:
        with open(SAVES + "data.txt", "r", encoding="utf-8-sig") as file:
            lines = file.read().split("\n")
        for name, value in zip(CHOICES, lines[1:]):
            if value.strip() in CHOICES[name]:
                settings[name] = value.strip()
        settings['best'] = max(0, int(base64.b64decode(lines[0]).decode()))
    except (OSError, ValueError) as e:
        print(f"Erreur lors du chargement des données: {e}")


def log_event(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
    try:
        with open(SAVES + "log.txt", "a", encoding="utf-8") as log_file:
            log_file.write(f"[{timestamp}] {message}\n")
    except OSError as e:
        print(f"Erreur lors de l'enregistrement du log: {e}")


def tr(key):
    return TEXTS[settings['lang']][key]


# --- Fenêtre ---

def open_window():
    global win, canvas, clock
    pygame.mixer.pre_init(44100, -16, 1, 256)
    pygame.init()
    pygame.display.set_caption("Snake - undefined.boy")
    pygame.display.set_icon(pygame.image.load('images/icone.png'))
    width, height = pygame.display.get_desktop_sizes()[0]
    height = round(min(height * 0.8, width * 0.5))
    win = pygame.display.set_mode((round(height * 38 / SCENE_ROWS), height), pygame.RESIZABLE)
    canvas = pygame.Surface((SCENE_COLS * CELL, SCENE_ROWS * CELL)).convert()
    clock = pygame.time.Clock()
    fit_view()


def fit_view():
    """Montre plus ou moins de décor sur les côtés, selon la forme de la fenêtre."""
    global view, target, fitted
    width, height = fitted = win.get_size()
    cols = max(NARROW_COLS, min(SCENE_COLS, SCENE_ROWS * width / max(1, height)))
    view = pygame.Rect(0, 0, round(cols * CELL), SCENE_ROWS * CELL)
    view.centerx = round(MIDDLE * CELL)
    scale = min(width / view.w, height / view.h)
    target = pygame.Rect(0, 0, max(1, min(width, round(view.w * scale))), max(1, min(height, round(view.h * scale))))
    target.center = (width // 2, height // 2)
    win.fill((24, 20, 16))


def toggle_fullscreen():
    global win, window_size
    if win.get_flags() & pygame.FULLSCREEN:
        win = pygame.display.set_mode(window_size, pygame.RESIZABLE)
    else:
        window_size = win.get_size()
        win = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    fit_view()


def show(shake=0.0):
    """Réduit l'image de travail dans la fenêtre."""
    if win.get_size() != fitted:
        fit_view()
    area = view
    if shake:
        area = view.inflate(-24, -24).move(round(12 * shake * math.sin(shake * 40)), round(9 * shake * math.cos(shake * 31)))
    pygame.transform.smoothscale(canvas.subsurface(area), target.size, win.subsurface(target))
    pygame.display.flip()


def quit_game(message):
    log_event(message)
    pygame.quit()
    sys.exit()


def read_events(wait=0):
    """Événements à traiter par l'écran en cours ; ceux communs à tout le jeu sont réglés ici.

    wait : durée maximale d'attente en millisecondes, pour ne pas faire tourner le processeur dans les menus."""
    event = pygame.event.wait(wait) if wait else pygame.event.poll()
    while event.type != pygame.NOEVENT:
        if event.type == pygame.QUIT:
            quit_game("Le jeu a été fermé par l'utilisateur.")
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
            toggle_fullscreen()
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:
            choose('volume', settings['before_mute'] if settings['volume'] == '0' else '0')
        yield event
        event = pygame.event.poll()  # Un par un : ce qu'un écran n'a pas lu reste pour le suivant


def direction_of(key):
    return ARROWS.get(key) or CONTROLS[settings['control']].get(key)


def choose(name, value):
    """Donne sa nouvelle valeur à un réglage et l'enregistre."""
    if value == settings[name]:
        return
    if name == 'volume' and value == '0':
        settings['before_mute'] = settings['volume']
    settings[name] = value
    save_data()
    log_event(f"Réglage changé : {name} = {value}")
    play_sound('bois')


def change(name, step=1):
    """Passe au choix suivant d'un réglage. Le volume, lui, s'arrête à chaque bout."""
    values = CHOICES[name]
    i = values.index(settings[name]) + step
    choose(name, values[max(0, min(len(values) - 1, i)) if name == 'volume' else i % len(values)])


# --- Images, textes et sons ---

@lru_cache(maxsize=None)
def picture(name):
    return pygame.image.load(f'images/{name}.png').convert_alpha()


@lru_cache(maxsize=None)
def scenery(place):
    return pygame.image.load(f'images/{place}.jpg').convert()


@lru_cache(maxsize=None)
def font(size):
    return pygame.font.Font('polices/CaveatBrush-Regular.ttf', size)


@lru_cache(maxsize=None)
def chalk_grain():
    """Petits manques de craie, au hasard."""
    w, h = 700, 80
    dots = random.choices([b'\xff\xff\xff\xff', b'\xff\xff\xff\xd0', b'\xff\xff\xff\x90'], (74, 18, 8), k=w * h)
    return pygame.transform.scale(pygame.image.frombuffer(b''.join(dots), (w, h), 'RGBA'), (w * 2, h * 2))


@lru_cache(maxsize=300)
def chalk(text, size, color):
    image = font(size).render(text, True, color).convert_alpha()
    image.blit(chalk_grain(), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return image


def write(text, size, col, row, anchor='center', color=CHALK):
    """Écrit à la craie. La position est en cases."""
    image = chalk(text, size, color)
    canvas.blit(image, image.get_rect(**{anchor: (col * CELL, row * CELL)}))


def put(image, col, row):
    canvas.blit(image, image.get_rect(center=(col * CELL, row * CELL)))


@lru_cache(maxsize=None)
def sound(name):
    return pygame.mixer.Sound(f'sons/{name}.wav')


def play_sound(name):
    if pygame.mixer.get_init():  # Pas de carte son : on joue en silence
        effect = sound(name)
        effect.set_volume((int(settings['volume']) / 100) ** 1.4)  # Courbe adaptée à l'oreille, pour que chaque cran s'entende
        effect.play()


# --- Menus : des étiquettes de jardinier ---

TAG_COLS, TAG_ROWS, TAG_GAP = 8.8, 1.28, 1.5
HOLE, REACH = 3.4, 2.7  # Volume : place du trou sur l'étiquette et longueur du serpent à 100 %, en cases


def burrow(image, level, place):
    """Réglage du volume : un petit serpent sort plus ou moins de son trou. Dessiné en double, puis réduit."""
    image = pygame.transform.smoothscale_by(image, 2)
    x, y, reach = round((HOLE * CELL + 13) * 2), image.get_height() // 2, REACH * CELL * 2
    pygame.draw.line(image, (168, 126, 78), (x, y), (x + reach, y), 20)
    pygame.draw.circle(image, (44, 28, 18), (x, y), 40)
    if level:
        xs = [x + reach * level / 100 - (0.62 + i * STEP) * CELL for i in range(80)]
        points = [(px, y + 6 * math.sin((px - x) / 40)) for px in xs]
        image.set_clip((x, 0, image.get_width(), image.get_height()))
        draw_snake(image, points, SKINS[place], math.atan2(points[0][1] - points[1][1], STEP * CELL))
        image.set_clip(None)
    dark = pygame.Surface((12, 12), pygame.SRCALPHA)
    pygame.draw.circle(dark, (20, 12, 8), (6, 6), 3)
    image.blit(pygame.transform.smoothscale(dark, (120, 120)), (x - 72, y - 60))  # Très agrandi, donc flou
    return pygame.transform.smoothscale_by(image, 0.5)


@lru_cache(maxsize=200)
def tag(name, value, lang, place, angle, lit):
    """Étiquette en bois : le nom à gauche et, pour un réglage, sa valeur à droite. lang ne sert qu'à distinguer les images gardées."""
    image = picture('etiquette').copy()
    if name == 'volume':
        image = burrow(image, int(value), place)
        value = f"{value} %" if value != '0' else tr('muted')
    elif value:
        value = f"‹ {tr(value)} ›" if lit else tr(value)
    middle = image.get_height() // 2
    text = font(54).render(tr(name), True, INK)
    image.blit(text, text.get_rect(midleft=(44, middle - 1)))
    if value:
        text = font(46).render(value, True, INK_LIGHT)
        image.blit(text, text.get_rect(midright=(image.get_width() - 62, middle)))
    if lit:
        image.fill((22, 20, 14), special_flags=pygame.BLEND_RGB_ADD)
    return pygame.transform.rotozoom(image, angle, 1)


def menu(items, col, row, draw, animate=lambda dt: False, cancel=None):
    """Fait choisir une étiquette, au clavier ou à la souris, et renvoie son nom.

    Une étiquette qui porte le nom d'un réglage change sa valeur sur place."""
    current, redraw, pulling = 0, True, False
    clock.tick()
    while True:
        moving = animate(min(clock.tick(60) / 1000, 0.05))
        if moving or redraw:
            draw()
            for i, name in enumerate(items):
                lit = i == current
                label = tag(name, settings.get(name), settings['lang'], settings['place'], (-1.2, 0.8, -0.5, 1.1, -0.8)[i % 5], lit)
                put(label, col + TAG_COLS / 2 + 0.4 * lit, row + i * TAG_GAP)
                if lit:
                    put(picture(PLACES[settings['place']][0][0]), col - 0.45, row + i * TAG_GAP)
            show()
            redraw = False
        for event in read_events(0 if moving else 120):
            before, chosen, step = current, False, 0
            if event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
                x = ((event.pos[0] - target.x) / target.w * view.w + view.x) / CELL
                y = ((event.pos[1] - target.y) / target.h * view.h + view.y) / CELL
                pulling = pulling and event.type == pygame.MOUSEMOTION and event.buttons[0]
                for i in range(len(items)):
                    if not pulling and 0 <= x - col <= TAG_COLS and abs(y - row - i * TAG_GAP) <= TAG_ROWS / 2:
                        current = i
                        chosen = event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                if items[current] == 'volume':  # On attrape le serpent à la souris, puis on tire
                    reach = (x - col - 0.4 - HOLE) / REACH
                    pulling = pulling or chosen and -0.2 < reach < 1.1
                    chosen = False
                    if pulling:
                        choose('volume', str(10 * max(0, min(10, round(reach * 10)))))
                        redraw = True
            elif event.type == pygame.KEYDOWN:
                way = direction_of(event.key)
                if way in ('up', 'down'):
                    current = (current + MOVES[way][1]) % len(items)
                elif way:
                    step = MOVES[way][0]
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    chosen = True
                elif event.key in (pygame.K_ESCAPE, pygame.K_p) and cancel:
                    play_sound('bois')
                    return cancel
            if event.type != pygame.MOUSEMOTION or current != before:
                redraw = True
            if current != before and not chosen:
                play_sound('bois')
            if items[current] in CHOICES:
                if chosen or step:
                    change(items[current], step or 1)
            elif chosen:
                play_sound('bois')
                return items[current]


# --- Écran titre ---

def flick(now):
    """La langue sort deux fois de suite, toutes les trois secondes environ."""
    phase = now % 3.1
    return abs(math.sin(phase * 4 * math.pi)) if phase < 0.5 else 0.0


class Title:
    """Le serpent arrive par la gauche et écrit son nom avec son corps."""

    def __init__(self):
        self.points, self.size = name_path((LEFT + 2.1) * CELL, 9.75 * CELL, 190)
        self.head = 20.0
        self.tongue = 0.0

    def animate(self, dt):
        left = len(self.points) - 1 - self.head
        self.head += min(left, dt * min(230, 24 + left * 2.4))
        tongue, self.tongue = self.tongue, flick(pygame.time.get_ticks() / 1000)
        return left > 0 or tongue != self.tongue

    def draw(self):
        place = settings['place']
        canvas.blit(scenery(place), (0, 0))
        head = round(self.head)
        body = self.points[max(0, head - self.size):head + 1][::-1]
        (x0, y0), (x1, y1) = body[2], body[0]
        draw_snake(canvas, body, SKINS[place], math.atan2(y1 - y0, x1 - x0), tongue=self.tongue, crossing=True)

        put(picture('score'), MIDDLE, 1.32)
        write(tr('author'), 60, MIDDLE, 1.3)

        # Ardoise d'aide
        board = small_board()
        put(board, 27.9, 14.7)
        write(f"{tr('record')} {settings['best']}", 76, 27.9, 12.1, color=YELLOW_CHALK)
        for i, (key, action) in enumerate(((tr('keys_' + settings['control']), 'turn'), (tr('space'), 'stop'), ("M", 'mute'), ("F11", 'fullscreen'))):
            write(key, 42, 27.95, 13.35 + i * 0.82, 'midright')
            write(tr(action), 42, 28.35, 13.35 + i * 0.82, 'midleft', (176, 190, 192))
        animal = PLACES[place][1]
        write(tr(animal), 42, 28.5, 17.0)
        put(picture(animal + '-right'), 24.35, 17.0)


@lru_cache(maxsize=1)
def small_board():
    return pygame.transform.smoothscale_by(picture('ardoise'), 0.75)


# --- La partie ---

class Animal:
    """Souris ou crabe : traverse le terrain par petits bonds, vaut 5 points et finit par filer."""

    def __init__(self, kind, cell):
        self.kind, self.cell, self.previous = kind, cell, cell
        self.way = random.choice(list(MOVES))
        self.age, self.rest, self.caught = 0.0, 0.0, False

    def update(self, dt, blocked):
        self.age += dt
        self.rest += dt
        if self.rest > 0.55 and not self.caught:
            x, y = self.cell
            ways = [w for w, (dx, dy) in MOVES.items() if (x + dx, y + dy) not in blocked and 0 <= x + dx < COLS and 0 <= y + dy < ROWS]
            if ways:
                if self.way not in ways or random.random() < 0.35:
                    self.way = random.choice(ways)
                self.previous, self.rest = self.cell, 0.0
                self.cell = (x + MOVES[self.way][0], y + MOVES[self.way][1])

    def gone(self):
        return self.age > 9 and not self.caught

    def draw(self):
        t = min(1, self.rest / 0.22)
        t = t * t * (3 - 2 * t)
        size = min(1, self.age / 0.25, 1 if self.caught else max(0.05, (9 - self.age) / 0.3))
        image = picture(f'{self.kind}-{self.way}')
        if size < 1:
            image = pygame.transform.smoothscale_by(image, size)
        put(image, LEFT + 0.5 + self.previous[0] + (self.cell[0] - self.previous[0]) * t, TOP + 0.5 + self.previous[1] + (self.cell[1] - self.previous[1]) * t)


class Game:
    def __init__(self):
        self.score = 0
        self.length = 6
        self.turns = deque()  # Virages demandés, pas encore faits
        self.started = False
        self.over = None  # 'wall', 'bite' ou 'full' quand la partie est finie
        self.progress = 1.0  # Avancée entre deux cases, de 0 à 1
        self.slide = 0.0  # Petite glissade finale jusqu'à l'obstacle
        self.grew = False
        self.since_over = 0.0
        self.lumps = []  # Bosses des proies avalées, en cases depuis la tête
        self.drops = []  # Éclaboussures
        self.bonus = None  # « +5 » qui s'envole : (colonne, ligne, âge)
        self.animal = None
        self.to_beat = settings['best']
        self.lay_snake('right')
        self.new_fruit()

    def lay_snake(self, direction):
        """Pose le serpent en ligne droite. path va de la tête à la queue, avec deux cases de plus pour dessiner la queue."""
        self.direction = direction
        dx, dy = MOVES[direction]
        self.path = [(8 - i * dx, 8 - i * dy) for i in range(self.length + 2)]

    def new_fruit(self):
        busy = set(self.path[:self.length - self.grew]) | {self.animal and self.animal.cell}
        free = [(x, y) for x in range(COLS) for y in range(ROWS) if (x, y) not in busy]
        self.fruit = random.choice(free) if free else None
        self.fruit_kind = random.choice(PLACES[settings['place']][0])
        self.fruit_age = 0.0

    def turn(self, direction):
        """Met un virage en attente : deux touches très rapprochées donnent deux virages, jamais un demi-tour."""
        if not self.started:
            self.started = True
            if direction == OPPOSITE[self.direction]:
                self.lay_snake(direction)
                if self.fruit in self.path:
                    self.new_fruit()
        last = self.turns[-1] if self.turns else self.direction
        if direction not in (last, OPPOSITE[last]) and len(self.turns) < 3:
            self.turns.append(direction)

    def speed(self):
        return SPEEDS[settings['speed']] * (1 + min(self.score, 60) / 150)

    def swallow(self, kind, points):
        self.score += points
        if self.score > settings['best']:  # Enregistré tout de suite : quitter en pleine partie ne le perd pas
            settings['best'] = self.score
            save_data()
        self.length += 1
        self.grew = True
        self.lumps.append(0.4)
        color = picture(kind).get_at((48, 62))[:3]
        x, y = (self.path[0][0] + LEFT + 0.5) * CELL, (self.path[0][1] + TOP + 0.5) * CELL
        for _ in range(14):
            a, v = random.uniform(0, 2 * math.pi), random.uniform(90, 330)
            self.drops.append([x, y, math.cos(a) * v, math.sin(a) * v, random.uniform(0.25, 0.5), color])

    def step(self):
        """Avance d'une case. Le museau vient d'arriver sur path[0] : c'est à ce moment qu'il mange."""
        if self.turns:
            self.direction = self.turns.popleft()
        head = self.path[0]
        self.grew = False
        if head == self.fruit:
            self.swallow(self.fruit_kind, 1)
            play_sound(f'croque{random.randint(1, 4)}')
            self.new_fruit()
            if not self.animal and self.score >= 4 and random.random() < 0.22:
                self.release_animal()
        elif self.animal and head == self.animal.cell:
            self.swallow(self.animal.kind + '-right', 5)
            play_sound('bonus')
            self.bonus = [*head, 0.0]
            self.animal = None

        dx, dy = MOVES[self.direction]
        new = (head[0] + dx, head[1] + dy)
        if self.fruit is None:
            self.over = 'full'
        elif not (0 <= new[0] < COLS and 0 <= new[1] < ROWS):
            self.over = 'wall'
        elif new in self.path[:self.length - 1]:  # Le bout de la queue, lui, libère sa case
            self.over = 'bite'
        else:
            self.path.insert(0, new)
            del self.path[self.length + 2:]
            if self.animal and self.animal.cell == new:
                self.animal.caught = True

    def release_animal(self):
        busy = set(self.path[:self.length + 1]) | {self.fruit}
        hx, hy = self.path[0]
        free = [(x, y) for x in range(COLS) for y in range(ROWS) if (x, y) not in busy and abs(x - hx) + abs(y - hy) > 6]
        if free:
            self.animal = Animal(PLACES[settings['place']][1], random.choice(free))

    def update(self, dt):
        self.fruit_age += dt
        for drop in self.drops:
            drop[0] += drop[2] * dt
            drop[1] += drop[3] * dt
            drop[4] -= dt
        self.drops = [d for d in self.drops if d[4] > 0]
        if self.bonus:
            self.bonus[2] += dt
            if self.bonus[2] > 1:
                self.bonus = None
        if self.over:
            self.since_over += dt
            if self.over != 'full':
                self.slide = min(0.4, self.slide + dt * self.speed())
            return
        if not self.started:
            return
        self.lumps = [depth + dt * self.speed() * 0.7 for depth in self.lumps if depth < self.length]
        if self.animal:
            self.animal.update(dt, set(self.path[:self.length + 1]) | {self.fruit})
            if self.animal.gone():
                self.animal = None
        self.progress += dt * self.speed()
        while self.progress >= 1 and not self.over:
            self.progress -= 1
            self.step()
        if self.over:
            self.progress = 1.0
            self.length -= self.grew  # Un fruit avalé au moment du choc n'a plus le temps de l'allonger
            play_sound('record' if self.over == 'full' else 'choc')

    def place(self, distance):
        """Point du dos, en pixels. distance 0 à 1 : l'avant-dernière case parcourue ; 1 à 2 : la dernière ; négatif : le corps.

        La tête affichée suit la vraie avec un peu de retard : on connaît donc toujours la forme du prochain virage."""
        i = math.floor(distance)
        u, k = distance - i, 1 - i
        x, y = self.path[k]
        bx, by = self.path[k + 1]
        inx, iny = x - bx, y - by
        if k:
            outx, outy = self.path[k - 1][0] - x, self.path[k - 1][1] - y
        else:
            outx, outy = MOVES[self.direction]
        if (inx, iny) == (outx, outy):
            px, py = x + inx * (u - 0.5), y + iny * (u - 0.5)
        else:  # Quart de cercle d'un bord de la case à l'autre
            c, s = math.cos(u * math.pi / 2) / 2, math.sin(u * math.pi / 2) / 2
            px = x + (outx - inx) / 2 - c * outx + s * inx
            py = y + (outy - iny) / 2 - c * outy + s * iny
        return (px + LEFT + 0.5) * CELL, (py + TOP + 0.5) * CELL

    def spine(self):
        """Points du dos, du cou au bout de la queue."""
        head = self.progress + self.slide
        size = self.length - 2 - (1 - self.progress if self.grew else 0)  # Quand il grandit, la queue attend une case
        points = [self.place(head - i * STEP) for i in range(int(size / STEP) + 1)]
        points.append(self.place(head - size))
        return points

    def draw(self):
        place = settings['place']
        canvas.blit(scenery(place), (0, 0))
        if self.fruit:
            size = min(1, self.fruit_age / 0.18)
            size *= 1 + 0.18 * math.sin(math.pi * min(1, self.fruit_age / 0.36))  # Petit rebond à l'arrivée
            image = picture(self.fruit_kind)
            if size != 1:
                image = pygame.transform.smoothscale_by(image, max(0.05, size))
            put(image, self.fruit[0] + LEFT + 0.5, self.fruit[1] + TOP + 0.5)
        if self.animal:
            self.animal.draw()

        dx, dy = MOVES[self.direction]
        ahead = (self.path[0], (self.path[0][0] + dx, self.path[0][1] + dy))
        prey = (self.fruit, self.animal and self.animal.cell)
        gulp = self.progress if ahead[0] in prey else 0.4 * self.progress if ahead[1] in prey else 0
        for x, y, _, _, life, color in self.drops:
            pygame.draw.circle(canvas, color, (x, y), 2 + life * 16)
        body = self.spine()
        (x0, y0), (x1, y1) = body[1], body[0]
        draw_snake(canvas, body, SKINS[place], math.atan2(y1 - y0, x1 - x0), self.lumps,
                   0 if self.over else flick(pygame.time.get_ticks() / 1000), gulp, stunned=self.over in ('wall', 'bite'))
        if self.bonus:
            x, y, age = self.bonus
            write("+5", 84, x + LEFT + 0.5, y + TOP - 0.2 - age * 1.2)

        put(picture('score'), MIDDLE, 1.32)
        if self.started:
            put(picture(PLACES[place][0][0]), MIDDLE - 3.5, 1.3)
            write(str(self.score), 100, MIDDLE - 2.7, 1.3, 'midleft')
            write(f"{tr('record')} {settings['best']}", 54, MIDDLE + 4.0, 1.36, 'midright', (190, 200, 200))
        else:
            write(tr('start'), 64, MIDDLE, 1.3)


def dimmed():
    """Copie assombrie de l'écran, à mettre derrière une ardoise."""
    back = canvas.copy()
    back.fill((150, 146, 152), special_flags=pygame.BLEND_RGB_MULT)
    return back


def pause():
    back = dimmed()

    def draw():
        canvas.blit(back, (0, 0))
        put(picture('ardoise'), MIDDLE, 10.2)
        write(tr('pause'), 130, MIDDLE, 7.3)

    return menu(('resume', 'restart', 'menu'), MIDDLE - TAG_COLS / 2, 10.0, draw, cancel='resume')


def game_over(game):
    best = game.score > game.to_beat
    log_event(f"Game Over! Score final: {game.score}")
    if best:
        play_sound('record')
    back, fall = dimmed(), [0.0]
    reason = 'wall_' + settings['place'] if game.over == 'wall' else game.over

    def animate(dt):
        fall[0] += dt / 0.3
        return fall[0] - dt / 0.3 < 1

    def draw():
        canvas.blit(back, (0, 0))
        row = 10.2 - 12 * max(0, 1 - fall[0]) ** 3  # L'ardoise descend du haut de l'écran
        put(picture('ardoise'), MIDDLE, row)
        write(tr('won' if game.over == 'full' else 'lost'), 124, MIDDLE, row - 3.75)
        write(tr(reason), 50, MIDDLE, row - 2.35, color=(190, 200, 200))
        number = chalk(str(game.score), 130, CHALK)
        put(number, MIDDLE + 0.7, row - 0.65)
        put(picture(PLACES[settings['place']][0][0]), MIDDLE - 0.2 - number.get_width() / 2 / CELL, row - 0.65)
        if best:
            write(tr('new_record'), 56, MIDDLE, row + 0.8, color=YELLOW_CHALK)
        else:
            write(f"{tr('record')} {settings['best']}", 50, MIDDLE, row + 0.8, color=(190, 200, 200))

    return menu(('again', 'menu'), MIDDLE - TAG_COLS / 2, 12.35, draw, animate, cancel='menu')


def play():
    """Une partie, de la première touche à l'ardoise finale. Renvoie 'again' ou 'menu'."""
    log_event("Lancement de la partie")
    game = Game()
    clock.tick()
    while True:
        dt = min(clock.tick(60) / 1000, 0.05)
        stop = False
        for event in read_events():
            if event.type == pygame.KEYDOWN:
                if direction_of(event.key):
                    game.turn(direction_of(event.key))
                elif event.key in (pygame.K_SPACE, pygame.K_ESCAPE, pygame.K_p):
                    stop = True
            elif event.type == pygame.WINDOWFOCUSLOST and game.started:
                stop = True  # On a cliqué ailleurs : pause automatique
        game.update(dt)
        game.draw()
        show(max(0.0, 1 - game.since_over / 0.35) if game.over in ('wall', 'bite') else 0.0)
        if game.since_over > 0.8:
            return game_over(game)
        if stop and not game.over:
            choice = pause()
            if choice != 'resume':
                return 'again' if choice == 'restart' else 'menu'
            clock.tick()


def main():
    load_data()
    open_window()
    title = Title()
    while True:
        choice = menu(('play', 'place', 'speed', 'settings', 'quit'), LEFT + 1.5, 11.5, title.draw, title.animate)
        if choice == 'play':
            while play() == 'again':
                pass
        elif choice == 'settings':
            menu(('control', 'lang', 'volume', 'back'), LEFT + 1.5, 11.5, title.draw, title.animate, cancel='back')
        else:
            quit_game("Fermeture du jeu")


if __name__ == '__main__':
    main()
