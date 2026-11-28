# Optimisation iOS de Beyond Good & Evil (nxnative)

Ce dépôt rassemble des modifications faites pour jouer à *Beyond Good & Evil 20th Anniversary Edition* (version Switch, ID `0100E0A01DD20000`) sur iPhone, iPhone Duo (pliant) et iPad, à partir de l'outil libre [nxnative](https://github.com/seedds/nxnative) (licence MIT). NX2Apple est une interface graphique de cet outil.

> **À savoir.** Ce dépôt est un travail personnel. Il a été écrit pour une version précise du jeu et pour un commit figé de nxnative, et il est partagé tel quel, sans suivi ni garantie. Les questions sur nxnative lui-même sont à poser au projet nxnative.

nxnative transforme un jeu Switch dont on possède une copie en application iOS native. Le support standard de ce jeu (lecture de ses archives de shaders et profil du jeu) est proposé séparément à nxnative. Ce dépôt contient seulement ce qui sort de l'interface prévue par l'outil, sous forme de patchs à appliquer sur un commit précis de nxnative. Ce n'est pas une copie complète de l'outil.

## Contenu

- Manette tactile adaptée au jeu : touches nommées par leur action en français (la lettre Switch reste en petit dans un coin, pour suivre les invites du jeu), A et Y un peu plus grands, pas de L3, barre d'objets à la place de la croix.
- Réglages de la manette dans le menu de la roue crantée : opacité, taille des touches, masquer la manette (aussi par un appui long sur la roue).
- Menus du jeu utilisables au doigt : le jeu reçoit les touchers en mode console, mode gardé pour son image en 1080p.
- Image 4:3 plein écran, sans déformation, sur les écrans plus hauts que 16:9 : un patch du jeu, une clé de profil `picture_fit` et une règle qui décide quand « Remplir » s'applique.
- Règles de placement pour l'iPhone Duo plié et déplié, et pour l'iPad.
- Un banc d'essai de la manette au simulateur iOS.

Captures de la manette au simulateur, sur une image fixe du jeu :

| iPhone Duo plié | iPhone Duo déplié | iPad Pro 13 pouces |
|---|---|---|
| ![Duo plié](captures/manette-duo-plie-simulateur.jpg) | ![Duo déplié](captures/manette-duo-deplie-simulateur.jpg) | ![iPad](captures/manette-ipad-pro-13-simulateur.jpg) |

## Appareils et état des essais

| Appareil | Image | Ce qui a été essayé |
|---|---|---|
| iPhone Duo (plié et déplié) | 4:3 en « Remplir » | jeu, image et manette validés sur un appareil réel par le joueur |
| iPhone 17 Pro Max | 16:9 entière, bandes sur les côtés | essais du jeu sur un appareil réel (menus, partie, sauvegarde, son, 30 images par seconde) |
| iPad | 4:3, « Remplir » si le recadrage reste sous 8 % | simulateur seulement, manette sur une image fixe ; le jeu n'a jamais tourné sur un iPad |

## Les patchs

Tous s'appliquent sur nxnative au commit `eed6ffc95a0f08e3a9419263ae740017e8e43f95`, dans l'ordre.

| Patch | Sujet | Dépend de |
|---|---|---|
| `patchs/amont/00-lecteur-bpak.patch` | lecteur des archives BPAK du jeu (shaders) ; fait partie du support standard proposé à nxnative, fourni ici pour pouvoir construire le jeu en attendant | aucun |
| `patchs/01-touchers-mode-console.patch` | touchers livrés au jeu en mode console (`DM_TOUCH_CONSOLE`) | aucun |
| `patchs/02-cle-picture-fit.patch` | clé de profil `picture_fit` (réglage Image par défaut) | aucun |
| `patchs/03-image-4-3-et-remplir.patch` | arrondi de la forme de l'image à 4:3, règle « Remplir » (iPhone, Duo, iPad) | 02 |
| `patchs/04-manette-et-menu.patch` | manette du jeu, opacité, taille, masquage, menu de la roue crantée | 01 (et 03 pour le banc générique `dm/ios/tests/duo`) |
| `patchs/05-banc-simulateur.patch` | banc d'essai `dm/ios/tests/duo-bge` | 01 à 04 |
| `patchs/06-doc-variables.patch` | documentation des variables ajoutées dans `docs/env_switches.tsv` | aucun (décrit 01 et 04) |

Chaque patch commence par quelques lignes de description.

Le dossier `profil/` contient `game.tsv` et `patches.py`, le patch du jeu qui rend l'image en 4:3. Le fichier `profil/LISEZMOI.md` indique où les poser.

## Appliquer et construire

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
- `-l fr` : jeu en français, langue des libellés de la manette.
- `--bundle-id` : à remplacer par son propre identifiant. La signature de l'IPA se fait avec ses propres moyens.
- `--app-name "BG&E"` : le nom complet du jeu est tronqué sous l'icône.

## Défauts connus, non corrigés

- En 4:3, le fond de plusieurs sous-menus (Pause, Options, Carte, Inventaire, etc.) ne couvre pas toute la hauteur : une bande sombre reste en haut. Tout est correct en 16:9.
- La ligne « Ubisoft Connect » reste visible dans les menus ; elle ne fait rien.
- Les dates des sauvegardes sont en UTC, au format américain (comportement du jeu).
- Plusieurs rôles de boutons de la manette n'ont pas été confirmés en jeu (voir `NOTES.md`, section 6.3).
- Le portrait n'a pas été travaillé sur iPhone.
- Sur iPhone classique et sur Duo plié, quelques touches recouvrent un peu l'interface du jeu (lisible par transparence).
- Le profil du jeu reste un profil provisoire de nxnative.

Le détail et les pistes sont dans `NOTES.md`.

## Ce que ce dépôt ne contient pas

Aucun fichier du jeu (ni ROM, ni RomFS, ni shader extrait), aucune clé, aucune IPA, aucune sauvegarde. Il faut sa propre copie légale du jeu. Les captures du dossier `captures/` montrent la manette au simulateur sur une image fixe du jeu.

## Outils

- `outils/bpak.py` : lit l'index d'une archive BPAK du jeu.
- `outils/simulateur/capture.sh` : captures du banc d'essai au simulateur, avec le journal de géométrie de la manette ; `outils/simulateur/mesure.py` résume ce journal.
- `outils/mac/` : lancer le jeu dans l'hôte Mac de nxnative sans fenêtre ni son, et le piloter par `DM_CTL` (appuis, captures).

## Licence

MIT, comme nxnative, dont ces patchs modifient le code. Voir `LICENSE`.

*Beyond Good & Evil* est une marque d'Ubisoft. Ce dépôt n'a aucun lien avec Ubisoft, Nintendo ni les auteurs de nxnative.
