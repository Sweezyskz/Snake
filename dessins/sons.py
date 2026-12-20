"""Fabrique trois bruitages du jeu : choc, bois et record. Les bruits de repas sont de vrais enregistrements (voir sons/SOURCES.txt)."""
import array
import math
import random
import wave

RATE = 44100


def silence(seconds):
    return [0.0] * int(RATE * seconds)


def wood(track, start, freq, volume=0.5, length=0.35):
    """Note de marimba : une lame de bois frappée (fondamentale et deux harmoniques qui s'éteignent vite)."""
    for i in range(min(int(length * RATE), len(track) - int(start * RATE))):
        t = i / RATE
        s = (math.sin(2 * math.pi * freq * t) * math.exp(-t * 11)
             + 0.28 * math.sin(2 * math.pi * freq * 3.93 * t) * math.exp(-t * 34)
             + 0.10 * math.sin(2 * math.pi * freq * 9.2 * t) * math.exp(-t * 80))
        track[int(start * RATE) + i] += volume * s * min(1, i / 40)


def rustle(track, start, length, volume, low, high):
    """Souffle de bruit filtré entre deux fréquences."""
    a, b = 1 - math.exp(-2 * math.pi * high / RATE), 1 - math.exp(-2 * math.pi * low / RATE)
    fast = slow = 0.0
    for i in range(min(int(length * RATE), len(track) - int(start * RATE))):
        fast += a * (random.uniform(-1, 1) - fast)
        slow += b * (fast - slow)
        track[int(start * RATE) + i] += volume * (fast - slow) * math.exp(-5 * i / (length * RATE)) * min(1, i / 20)


def bump():
    """Le choc contre le muret : un coup sourd."""
    track = silence(0.45)
    phase = 0.0
    for i in range(len(track)):
        t = i / RATE
        phase += 2 * math.pi * (52 + 90 * math.exp(-t * 26)) / RATE
        track[i] += 0.85 * math.sin(phase) * math.exp(-t * 11) * min(1, i / 30)
    rustle(track, 0, 0.07, 1.3, 150, 1400)
    wood(track, 0.0, 196, 0.25, 0.2)
    return track


def tap():
    track = silence(0.12)
    wood(track, 0, 523.3, 0.30, 0.12)
    return track


def record():
    track = silence(1.1)
    for k, freq in enumerate((392.0, 523.3, 659.3, 784.0)):
        wood(track, k * 0.11, freq, 0.40, 0.6)
    return track


def save(name, track, peak=0.6):
    top = max(abs(s) for s in track)
    fade = int(0.01 * RATE)
    data = array.array('h', (round(s / top * peak * 32767 * min(1, (len(track) - i) / fade)) for i, s in enumerate(track)))
    with wave.open(f'sons/{name}.wav', 'wb') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(data.tobytes())


def make_all():
    random.seed(3)
    save('choc', bump(), 0.7)
    save('bois', tap(), 0.3)
    save('record', record(), 0.5)
