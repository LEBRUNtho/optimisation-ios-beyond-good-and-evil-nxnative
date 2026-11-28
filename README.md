# iOS optimisation of Beyond Good & Evil (nxnative)

[English](#english) | [Français](#français)

## English

This repository gathers changes made to play *Beyond Good & Evil 20th Anniversary Edition* (Switch version, ID `0100E0A01DD20000`) on iPhone, iPhone Duo (foldable) and iPad, using the free tool [nxnative](https://github.com/seedds/nxnative) (MIT licence). NX2Apple is a graphical interface for this tool.

> **Good to know.** This repository is personal work. It was written for one specific version of the game and for a fixed commit of nxnative, and it is shared as is, with no follow-up and no warranty. Questions about nxnative itself should go to the nxnative project.

nxnative turns a Switch game you own a copy of into a native iOS app. Standard support for this game (reading its shader archives and the game profile) is offered separately to nxnative. This repository only contains what goes beyond the interface provided by the tool, as patches to apply on a specific nxnative commit. It is not a full copy of the tool.

### Contents

- Touch controller suited to the game: buttons named by their action, in French when the game is built in French and in English otherwise (the Switch letter stays small in a corner, to follow the game's prompts), A and Y slightly larger, no L3, item bar instead of the D-pad.
- Controller settings in the gear menu: opacity, button size, hide the controller (also with a long press on the gear).
- Game menus usable by touch: the game receives touches in docked mode, a mode kept for its 1080p picture.
- Full screen 4:3 picture, without distortion, on screens taller than 16:9: a game patch, a profile key `picture_fit` and a rule that decides when « Remplir » (Fill) applies.
- Layout rules for the iPhone Duo folded and unfolded, and for the iPad.
- A test bench for the controller in the iOS simulator.

Screenshots of the controller in the simulator, over a still image of the game:

| iPhone Duo folded | iPhone Duo unfolded | iPad Pro 13 inch |
|---|---|---|
| ![Duo folded](captures/manette-duo-plie-simulateur.jpg) | ![Duo unfolded](captures/manette-duo-deplie-simulateur.jpg) | ![iPad](captures/manette-ipad-pro-13-simulateur.jpg) |

### Devices and test status

| Device | Picture | What was tried |
|---|---|---|
| iPhone Duo (folded and unfolded) | 4:3 in « Remplir » (Fill) | game, picture and controller validated on a real device |
| iPhone 17 Pro Max | full 16:9, bars on the sides | game tests on a real device (menus, play, save, sound, 30 frames per second) |
| iPad | 4:3, « Remplir » if the crop stays under 8 % | simulator only, controller over a still image; the game has never run on an iPad |

### The patches

They all apply on nxnative at commit `eed6ffc95a0f08e3a9419263ae740017e8e43f95`, in order.

| Patch | Subject | Depends on |
|---|---|---|
| `patchs/amont/00-lecteur-bpak.patch` | reader for the game's BPAK archives (shaders); part of the standard support offered to nxnative, provided here so the game can be built in the meantime | none |
| `patchs/01-touchers-mode-console.patch` | touches delivered to the game in docked mode (`DM_TOUCH_CONSOLE`) | none |
| `patchs/02-cle-picture-fit.patch` | profile key `picture_fit` (default Picture setting) | none |
| `patchs/03-image-4-3-et-remplir.patch` | rounding of the picture shape to 4:3, « Remplir » rule (iPhone, Duo, iPad) | 02 |
| `patchs/04-manette-et-menu.patch` | game controller (French or English labels), opacity, size, hiding, gear menu | 01 (and 03 for the generic bench `dm/ios/tests/duo`) |
| `patchs/05-banc-simulateur.patch` | test bench `dm/ios/tests/duo-bge` | 01 to 04 |
| `patchs/06-doc-variables.patch` | documentation of the added variables in `docs/env_switches.tsv` | none (describes 01 and 04) |

Each patch starts with a few lines of description.

The `profil/` folder contains `game.tsv` and `patches.py`, the game patch that renders the picture in 4:3. The file `profil/LISEZMOI.md` explains where to put them.

### Applying and building

Requirements: a Mac with Xcode, what nxnative needs (see its documentation), the Python module `lz4` for the BPAK reader (`pip install lz4`), and your own legal copy of the game with its keys.

```sh
git clone https://github.com/seedds/nxnative
cd nxnative
git checkout eed6ffc95a0f08e3a9419263ae740017e8e43f95
for p in <ce dépôt>/patchs/amont/00-lecteur-bpak.patch <ce dépôt>/patchs/0[1-6]-*.patch; do
  git apply --check "$p" && git apply "$p" || break
done
```

(`<ce dépôt>` is the path to this repository.)

Then put the profile in place (see `profil/LISEZMOI.md`), and build the app:

```sh
python3 scripts/build_ipa_from_nsp.py <dossier contenant le .nsp> -k <prod.keys> \
  --romfs separate --bundle-id com.example.bge --app-name "BG&E" -l fr --no-show-fps \
  -o <sortie.ipa> --progress lines
```

- `--romfs separate`: the 8.6 GB of game data stay outside the IPA (under 200 MB) and are copied once into the app, by cable (see the nxnative documentation, or the Finder: iPhone > Files).
- `-l fr`: game in French, and controller labels in French. With any other language (`-l en-US` for example, or no `-l`), the controller labels, its hint and its rows in the gear menu are in English. The controller follows the game language the app starts with: the one given to `-l`, or the one picked later in the app's settings.
- `--bundle-id`: replace with your own identifier. Signing the IPA is done with your own means.
- `--app-name "BG&E"`: the full name of the game is cut off under the icon.

### Known issues, not fixed

- In 4:3, the background of several submenus (Pause, Options, Map, Inventory, etc.) does not cover the full height: a dark band remains at the top. Everything is correct in 16:9.
- The « Ubisoft Connect » line stays visible in the menus; it does nothing.
- Save dates are in UTC, in American format (behaviour of the game).
- Several controller button roles have not been confirmed in game (see `NOTES.md`, section 6.3).
- Portrait has not been worked on for iPhone.
- On a regular iPhone and on the folded Duo, a few buttons slightly cover the game interface (readable through transparency).
- The game profile is still a provisional nxnative profile.

Details and leads are in `NOTES.md`.

### What this repository does not contain

No game file (no ROM, no RomFS, no extracted shader), no key, no IPA, no save. You need your own legal copy of the game. The screenshots in the `captures/` folder show the controller in the simulator over a still image of the game.

### Tools

- `outils/bpak.py`: reads the index of a BPAK archive of the game.
- `outils/simulateur/capture.sh`: screenshots of the test bench in the simulator, with the controller geometry log; `outils/simulateur/mesure.py` summarises this log.
- `outils/mac/`: run the game in the nxnative Mac host without window or sound, and drive it through `DM_CTL` (presses, screenshots).

### Licence

MIT, like nxnative, whose code these patches modify. See `LICENSE`.

*Beyond Good & Evil* is a trademark of Ubisoft. This repository has no link with Ubisoft, Nintendo or the authors of nxnative.

## Français

**Optimisation iOS de Beyond Good & Evil (nxnative)**

Ce dépôt rassemble des modifications faites pour jouer à *Beyond Good & Evil 20th Anniversary Edition* (version Switch, ID `0100E0A01DD20000`) sur iPhone, iPhone Duo (pliant) et iPad, à partir de l'outil libre [nxnative](https://github.com/seedds/nxnative) (licence MIT). NX2Apple est une interface graphique de cet outil.

> **À savoir.** Ce dépôt est un travail personnel. Il a été écrit pour une version précise du jeu et pour un commit figé de nxnative, et il est partagé tel quel, sans suivi ni garantie. Les questions sur nxnative lui-même sont à poser au projet nxnative.

nxnative transforme un jeu Switch dont on possède une copie en application iOS native. Le support standard de ce jeu (lecture de ses archives de shaders et profil du jeu) est proposé séparément à nxnative. Ce dépôt contient seulement ce qui sort de l'interface prévue par l'outil, sous forme de patchs à appliquer sur un commit précis de nxnative. Ce n'est pas une copie complète de l'outil.

### Contenu

- Manette tactile adaptée au jeu : touches nommées par leur action, en français quand le jeu est construit en français et en anglais sinon (la lettre Switch reste en petit dans un coin, pour suivre les invites du jeu), A et Y un peu plus grands, pas de L3, barre d'objets à la place de la croix.
- Réglages de la manette dans le menu de la roue crantée : opacité, taille des touches, masquer la manette (aussi par un appui long sur la roue).
- Menus du jeu utilisables au doigt : le jeu reçoit les touchers en mode console, mode gardé pour son image en 1080p.
- Image 4:3 plein écran, sans déformation, sur les écrans plus hauts que 16:9 : un patch du jeu, une clé de profil `picture_fit` et une règle qui décide quand « Remplir » s'applique.
- Règles de placement pour l'iPhone Duo plié et déplié, et pour l'iPad.
- Un banc d'essai de la manette au simulateur iOS.

Captures de la manette au simulateur, sur une image fixe du jeu :

| iPhone Duo plié | iPhone Duo déplié | iPad Pro 13 pouces |
|---|---|---|
| ![Duo plié](captures/manette-duo-plie-simulateur.jpg) | ![Duo déplié](captures/manette-duo-deplie-simulateur.jpg) | ![iPad](captures/manette-ipad-pro-13-simulateur.jpg) |

### Appareils et état des essais

| Appareil | Image | Ce qui a été essayé |
|---|---|---|
| iPhone Duo (plié et déplié) | 4:3 en « Remplir » | jeu, image et manette validés sur un appareil réel |
| iPhone 17 Pro Max | 16:9 entière, bandes sur les côtés | essais du jeu sur un appareil réel (menus, partie, sauvegarde, son, 30 images par seconde) |
| iPad | 4:3, « Remplir » si le recadrage reste sous 8 % | simulateur seulement, manette sur une image fixe ; le jeu n'a jamais tourné sur un iPad |

### Les patchs

Tous s'appliquent sur nxnative au commit `eed6ffc95a0f08e3a9419263ae740017e8e43f95`, dans l'ordre.

| Patch | Sujet | Dépend de |
|---|---|---|
| `patchs/amont/00-lecteur-bpak.patch` | lecteur des archives BPAK du jeu (shaders) ; fait partie du support standard proposé à nxnative, fourni ici pour pouvoir construire le jeu en attendant | aucun |
| `patchs/01-touchers-mode-console.patch` | touchers livrés au jeu en mode console (`DM_TOUCH_CONSOLE`) | aucun |
| `patchs/02-cle-picture-fit.patch` | clé de profil `picture_fit` (réglage Image par défaut) | aucun |
| `patchs/03-image-4-3-et-remplir.patch` | arrondi de la forme de l'image à 4:3, règle « Remplir » (iPhone, Duo, iPad) | 02 |
| `patchs/04-manette-et-menu.patch` | manette du jeu (libellés en français ou en anglais), opacité, taille, masquage, menu de la roue crantée | 01 (et 03 pour le banc générique `dm/ios/tests/duo`) |
| `patchs/05-banc-simulateur.patch` | banc d'essai `dm/ios/tests/duo-bge` | 01 à 04 |
| `patchs/06-doc-variables.patch` | documentation des variables ajoutées dans `docs/env_switches.tsv` | aucun (décrit 01 et 04) |

Chaque patch commence par quelques lignes de description.

Le dossier `profil/` contient `game.tsv` et `patches.py`, le patch du jeu qui rend l'image en 4:3. Le fichier `profil/LISEZMOI.md` indique où les poser.

### Appliquer et construire

Prérequis : un Mac avec Xcode, ce qu'il faut pour nxnative (voir sa documentation), le module Python `lz4` pour le lecteur BPAK (`pip install lz4`), et sa propre copie légale du jeu avec ses clés.

```sh
git clone https://github.com/seedds/nxnative
cd nxnative
git checkout eed6ffc95a0f08e3a9419263ae740017e8e43f95
for p in <ce dépôt>/patchs/amont/00-lecteur-bpak.patch <ce dépôt>/patchs/0[1-6]-*.patch; do
  git apply --check "$p" && git apply "$p" || break
done
```

Poser ensuite le profil (voir `profil/LISEZMOI.md`), puis construire l'application :

```sh
python3 scripts/build_ipa_from_nsp.py <dossier contenant le .nsp> -k <prod.keys> \
  --romfs separate --bundle-id com.example.bge --app-name "BG&E" -l fr --no-show-fps \
  -o <sortie.ipa> --progress lines
```

- `--romfs separate` : les 8,6 Go de données du jeu restent hors de l'IPA (moins de 200 Mo) et se copient une fois dans l'application, par câble (voir la documentation de nxnative, ou le Finder : iPhone > Fichiers).
- `-l fr` : jeu en français, et libellés de la manette en français. Avec toute autre langue (`-l en-US` par exemple, ou sans `-l`), les libellés de la manette, sa bulle d'aide et ses lignes dans le menu de la roue sont en anglais. La manette suit la langue du jeu au démarrage de l'app : celle donnée à `-l`, ou celle choisie ensuite dans les réglages de l'app.
- `--bundle-id` : à remplacer par son propre identifiant. La signature de l'IPA se fait avec ses propres moyens.
- `--app-name "BG&E"` : le nom complet du jeu est tronqué sous l'icône.

### Défauts connus, non corrigés

- En 4:3, le fond de plusieurs sous-menus (Pause, Options, Carte, Inventaire, etc.) ne couvre pas toute la hauteur : une bande sombre reste en haut. Tout est correct en 16:9.
- La ligne « Ubisoft Connect » reste visible dans les menus ; elle ne fait rien.
- Les dates des sauvegardes sont en UTC, au format américain (comportement du jeu).
- Plusieurs rôles de boutons de la manette n'ont pas été confirmés en jeu (voir `NOTES.md`, section 6.3).
- Le portrait n'a pas été travaillé sur iPhone.
- Sur iPhone classique et sur Duo plié, quelques touches recouvrent un peu l'interface du jeu (lisible par transparence).
- Le profil du jeu reste un profil provisoire de nxnative.

Le détail et les pistes sont dans `NOTES.md`.

### Ce que ce dépôt ne contient pas

Aucun fichier du jeu (ni ROM, ni RomFS, ni shader extrait), aucune clé, aucune IPA, aucune sauvegarde. Il faut sa propre copie légale du jeu. Les captures du dossier `captures/` montrent la manette au simulateur sur une image fixe du jeu.

### Outils

- `outils/bpak.py` : lit l'index d'une archive BPAK du jeu.
- `outils/simulateur/capture.sh` : captures du banc d'essai au simulateur, avec le journal de géométrie de la manette ; `outils/simulateur/mesure.py` résume ce journal.
- `outils/mac/` : lancer le jeu dans l'hôte Mac de nxnative sans fenêtre ni son, et le piloter par `DM_CTL` (appuis, captures).

### Licence

MIT, comme nxnative, dont ces patchs modifient le code. Voir `LICENSE`.

*Beyond Good & Evil* est une marque d'Ubisoft. Ce dépôt n'a aucun lien avec Ubisoft, Nintendo ni les auteurs de nxnative.
