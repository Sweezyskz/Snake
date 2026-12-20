# Snake

Un serpent, trois paysages et des fruits à croquer. Un jeu fait par **undefined.boy**.

![Écran titre : dans un jardin, le serpent écrit « snake » avec son corps](captures/jardin.jpg)

## Télécharger

Pour Windows 10 ou 11 (64 bits) : **[Snake-Setup.msi](https://github.com/Sweezyskz/Snake/raw/main/Snake-Setup.msi)** (14 Mo)

Double-clique dessus et suis les étapes. Il n'y a rien d'autre à installer et pas besoin d'être administrateur.

Si Windows affiche « Windows a protégé votre ordinateur », clique sur « Informations complémentaires », puis sur « Exécuter quand même ». Ce message apparaît parce que le fichier n'est pas signé.

## Comment jouer

Mange les fruits pour grandir, sans toucher le bord ni te mordre la queue. Plus tu marques de points, plus le serpent va vite.

- Un fruit vaut 1 point.
- De temps en temps, une souris ou un crabe traverse le terrain : 5 points si tu l'attrapes avant qu'il file.
- Ton record est enregistré tout seul.

| Touche | Effet |
| --- | --- |
| Flèches | tourner |
| Espace | pause |
| M | couper ou remettre le son |
| F11 | plein écran |

Le terrain et la vitesse se choisissent sur l'écran titre. Les réglages permettent aussi de jouer avec ZQSD ou WASD, de régler le volume et de passer le jeu en anglais.

| Plage | Sous-bois |
| --- | --- |
| ![Partie sur la plage, avec un crabe](captures/plage.jpg) | ![Partie dans le sous-bois, avec une souris](captures/foret.jpg) |

## Lancer le jeu depuis le code

Il faut [Python](https://www.python.org/downloads/) 3.12 ou plus récent :

```
pip install pygame-ce
python main.py
```

## Licence

© 2025-2026 undefined.boy, tous droits réservés. Tu peux télécharger le jeu et y jouer. Sans accord écrit, il est interdit de le modifier, de réutiliser son code ou ses images, de le redistribuer ou de le vendre. Le texte complet est dans [LICENSE](LICENSE).

Ces éléments viennent d'autres personnes et gardent leur propre licence :

- [pygame-ce](https://github.com/pygame-community/pygame-ce) (LGPL 2.1) et [Python](https://www.python.org) (PSF)
- la police [Caveat Brush](https://fonts.google.com/specimen/Caveat+Brush) (OFL 1.1)
- les bruits de repas : [7 Eating Crunches](https://opengameart.org/content/7-eating-crunches) de StarNinjas et Tito, et [202 More Sound Effects](https://opengameart.org/content/202-more-sound-effects) d'OwlishMedia (CC0)

## In English

A Snake game set in a garden, on a beach and in the woods, made by undefined.boy. On Windows 10 or 11 (64-bit), download [Snake-Setup.msi](https://github.com/Sweezyskz/Snake/raw/main/Snake-Setup.msi) and double-click it. The installer is in French; to switch the game to English, open « Réglages », then « Langue ».

All rights reserved: you may download and play the game, but not modify, reuse, redistribute or sell it without written permission. See [LICENSE](LICENSE).
