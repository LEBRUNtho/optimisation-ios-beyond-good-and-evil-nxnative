# Notes techniques

Notes de travail du portage de *Beyond Good & Evil 20th Anniversary Edition* (Switch) sur iPhone, iPhone Duo et iPad avec nxnative. Elles décrivent ce qui a été relevé dans le jeu, ce que font les patchs et comment ils ont été essayés. Les adresses sont relatives au module `main` de la version 1.0.0 du jeu.

## 1. Objet et état

- Jeu : ID `0100E0A01DD20000`, version 1.0.0, sans mise à jour.
- Outil : nxnative, commit `eed6ffc95a0f08e3a9419263ae740017e8e43f95`. Le jeu n'a pas de profil dans cette version de l'outil : un profil provisoire est généré à la première construction (voir `profil/LISEZMOI.md`).
- Ce qui marche dans l'état décrit ici : démarrage, menus en français, nouvelle partie, cinématiques, combat, carte, inventaire, pause, sauvegarde automatique et chargement, son, 30 images par seconde, vidéos du jeu. Image 4:3 plein écran sur l'iPhone Duo plié et déplié, 16:9 entière sur un iPhone classique. Menus du jeu utilisables au doigt. Manette tactile propre au jeu, en français, réglable. Une manette physique fait disparaître la manette tactile.
- Où cela a été vu : sur un iPhone Duo réel par le joueur (manette et image), sur un iPhone 17 Pro Max (essais du jeu complet), sur iPad au simulateur seulement (manette sur une image fixe du jeu, jamais le jeu lui-même).

## 2. Le jeu, techniquement

### 2.1 Identité et contenu

- SDK 16.2.0, 64 bits, API graphique NVN, audio Wwise, moteur Jade (Ubisoft).
- Modules : `main` (build ID `505d9b393fb14e661366433c3b7871d6`), `sdk` (`3053b22935e32ddf15ef81997603e5c2`), `subsdk0` (GLSLC, le compilateur de shaders, non chargé : les shaders du jeu sont précompilés). Pas de NRO.
- RomFS (8,63 Go, 89 fichiers) : `Data/Movies` (56 vidéos Bink 2 `.bk2`, 2,83 Go), `Data/Paks` (23 archives `.pak`, 5,80 Go, dont `Resources.pak` 3,2 Go et `Shaders.pak` 43 Mo), `Config/` (9 petits fichiers `.ini` et `.spe`), `Data/BigDir.jdproj`.
- Imports réseau et compte présents (`nn::socket`, `nn::ssl`, `nn::web`, `nn::account`, `nn::nifm`) pour Ubisoft Connect. L'hôte de nxnative y répond « hors ligne ».
- Langues : en-US, ja, fr, de, es, it, nl, ru, ko, zh-Hant, zh-Hans, pt-BR.

### 2.2 Archives BPAK et shaders

- En-tête de 0x18 octets : `"BPAK"`, u32 version (1), u32, u32, u32 nombre d'entrées, u32 taille de l'index.
- L'index est à la fin du fichier. Par entrée : u8 drapeau, u32 longueur du nom, nom, u32 taille, u32 taille stockée, u64 0, u64 position comptée depuis la fin de l'en-tête. Une entrée dont la taille stockée diffère de la taille est un bloc LZ4.
- Entrée `.sbc` (shader) : u32 étage NVN (0 sommets, 1 pixels, 5 calcul), u32 longueur de la section de contrôle (0x880), u32 longueur du code, u32 inconnu, puis la zone de code (magie `0x12345678`), puis la section de contrôle (magie `0x98761234`).
- `Shaders.pak` : 12 829 shaders (12 542 de pixels, 286 de sommets, 1 de calcul), 2 001 uniques après déduplication.
- Les 22 autres archives n'ont pas d'entrée `.sbc` et leur index a une autre forme (entrées sans nom de 29 octets, `Engine.pak` en version 0x201). Le lecteur ignore toute archive dont l'index ne cite aucun `.sbc`.
- Les shaders sont des programmes d'un seul étage, appariés au moment du dessin. Le libellé `#BPAK@` est donc ajouté à `SINGLE_STAGE` dans `shader_split.py`, pour que chaque shader de sommets reçoive une couverture de shaders de pixels. Sans cela, une pipeline était refusée (entrées de pixels non écrites par le shader de sommets).
- Lecteur autonome : `outils/bpak.py`. Lecteur intégré à l'outil : `bpak_shaders` dans `dm/gfx/tools/shader_split.py` (patch `patchs/amont/00-lecteur-bpak.patch`).

### 2.3 Sauvegardes

- `Saves/global.sav` et `Saves/slot1.sav` à `slot4.sav` : tourniquet de quatre sauvegardes automatiques.
- Charger une partie demande un appui maintenu d'environ une seconde (anneau autour de « (A) Charger »). Un appui de 0,8 s ou moins ne fait rien. La galerie anniversaire se quitte de la même façon, par un appui long sur B.
- Les dates des sauvegardes sont affichées au format américain et en UTC. C'est le comportement du jeu lui-même.

### 2.4 Fichiers de configuration

Le jeu lit `Config/*.ini` en clair dans la RomFS. Pour un essai, ils peuvent être remplacés par superposition (`DM_ROMFS_OVERLAY`).

- `Config/BGE.ini` : `[Display]` avec `WindowWidth/Height_Switch_Docked` (1920 x 1080), `RenderWidth/Height_Switch_Docked` (1600 x 900), les paires `_Handheld`, et `ScreenRatio` (0 personnalisé, 1 carré, 2 pour 4:3, 3 pour 16:9, la valeur livrée) ; `[LevelRenderResolution]` (tailles de rendu par niveau).
- `Config/BGE_InputMapping.ini` : commandes, dispositions « original » et « remaster ».
- Aussi `SKU.ini`, `BGE_Build.ini`, `BGE_ShaderParameters.ini`.

### 2.5 Adresses relevées dans `main`

| Adresse | Rôle |
|---|---|
| `0x12d3c30` | variables globales d'affichage (taille de rendu à +0xdc, taille de fenêtre à +0xe4) |
| `0x982f10` | réglage de la taille de rendu (w0 largeur, w1 hauteur) |
| `0x982f60` | réglage de la taille de fenêtre (w0, w1) |
| `0x12d391c` | table de 4 flottants hauteur / largeur indexée par `ScreenRatio` {1, 1, 0,75, 0,5625} ; entrée 2 en `0x12d3924`, entrée 3 en `0x12d3928` |
| `0x917be4` | constructeur des données d'affichage : seule écriture de `ScreenRatio` lu dans `BGE.ini` (`str w8, [x19, #0x1cc]`) |
| `0x917440`, `0x96e994`, `0x94866c` | zone d'affichage et projection ; champ de vision horizontal, donc une image plus haute montre plus en haut et en bas |
| `0x7a2d8`, `0x7a434`, `0x948b58` | tests `cmp #3` sur `ScreenRatio` dans le code d'interface (plus 73 constantes 16/9 en dur) |
| `0x9ddaa0` | `GetTouchScreenState<1>` : position ramenée à 1280 x 720, 52 appelants, dont des branches « Switch et toucher » pour les menus |
| `0x93cd10` | rejoue la liste des dessins différés |
| `0x93c720` | remplit la file différée des objets transparents |
| `0xd7320` | boucle du menu Pause : curseur borné de 0 à 3, table de saut en `0x1144615` |
| `0x6ae2b0` | menu principal : état = curseur x 100 + 100 ; Ubisoft Connect = 200, traité en `0x6b49d8`, échec en `0x6b7dc0` |

## 3. Le patch d'image (`profil/patches.py`)

Mécanisme de nxnative : le dictionnaire `FRAME_STEP` (build ID de `main` vers une fonction) donne à `main` la page d'état de l'hôte ; la capacité `SCREEN_ASPECT` déclare que le jeu suit `DM_SCREEN_ASPECT`. Champ utilisé : `state+0x48`, la hauteur de sortie (0 pour 16:9, 1440 pour 4:3 à 1920 de large). Le profil d'Animal Crossing dans nxnative a servi de modèle. Sans `DM_SCREEN_ASPECT`, la page reste à zéro et les crochets exécutent les instructions d'origine.

Trois crochets :

1. `0x982f10` (taille de rendu) et 2. `0x982f60` (taille de fenêtre) : si `state+0x48` n'est pas nul, hauteur = largeur x hauteur de sortie / 1920, puis les entrées 2 et 3 de la table `ScreenRatio` reçoivent hauteur de sortie / 1920. L'instruction d'origine `adrp x8, main+0x12d3000` est rejouée. Registres libres à l'entrée : x16, x17, w9, s16, s17.
3. `0x917be4` : sur un écran plus haut que 16:9, l'index `ScreenRatio` est forcé à 2 avant l'écriture d'origine.

Pourquoi l'index 2 : l'interface 2D a été écrite pour le 4:3 d'origine puis adaptée au 16:9 par des constantes en dur. Elle n'est cohérente qu'en 4:3 exact (index 2) ou en 16:9 exact (index 3). Avec l'index 3 sur un écran plus haut, les textes suivent la hauteur et les cadres la largeur. À 1,43:1, les textes des menus glissent. D'où le choix : rendre en 4:3 exact sur tout écran plus haut que 16:9 et en 16:9 ailleurs. L'arrondi à 4:3 est fait par l'app (patch 03).

Vérifications faites : essai par configuration d'abord (`BGE.ini` superposé en 1920 x 1440, 1600 x 1200, `ScreenRatio=2` : image 4:3 propre ; `ScreenRatio=3` avec la même fenêtre : image étirée), puis le patch seul sur l'hôte Mac (16:9 inchangé, 3D sans déformation en 1,43:1 et en 4:3), puis sur iPhone avec le 4:3 forcé, puis sur l'iPhone Duo réel.

## 4. Les modifications de l'outil, patch par patch

| Patch | Fichiers | Contenu |
|---|---|---|
| `amont/00` | `dm/gfx/tools/shader_split.py`, `dm/gfx/nvn/dmsh_chain.h` | lecteur `bpak_shaders`, aiguillage sur la magie `BPAK` dans `scan_file_in` (archive lue par projection mémoire, seuls les `.sbc` sont décompressés), `#BPAK@` dans `SINGLE_STAGE` ; `DMSH_CHAIN` passe de `343aa69bfb7a` à `9d4021fc239e` |
| `01` | `dm/host/hle_hid.c`, `dm/host/front.h`, `dm/ios/Sources/DmGamepad.m`, `dm/ios/tests/duo` | `dm_touch_console()` : touchers et gestes livrés aussi en mode console pour ce jeu (le jeu lit l'écran tactile pour ses menus, et le mode console garde l'image 1080p au lieu du 720p du mode portable) ; `DM_TOUCH_CONSOLE` pour forcer ou couper ; disposition Tap proposée dès que le jeu lit l'écran tactile |
| `02` | `dm/games/game.py`, `settings.tsv`, `README.md`, `dm/ios/Sources/front_ios.m`, `dm/ios/tests/duo` | clé de profil `picture_fit` (`fit` par défaut, `fill`), `#define DM_GAME_PICTURE_FIT`, valeur par défaut du réglage Image `DM_GAME_PICTURE_FIT\|fit` |
| `03` | `dm/ios/Sources/front_ios.m`, `dm/ios/tests/duo` | forme auto arrondie à 4:3 pour ce jeu ; `picture_fill_allowed()` ; sans lanceur (`DM_LAUNCHER=0`), un `DM_SCREEN_ASPECT` absent vaut « auto » |
| `04` | `dm/ios/Sources/DmGamepad.m`, `DmGameMenu.h`, `GameMenu.swift` | manette du jeu (`g_bge`, table `k_bge`), règles iPad (`g_bge_pad`, constantes `K_PAD_*`), taille, opacité et masquage pour tous les jeux, appui long sur la roue crantée (0,45 s), bulle d'aide, `DM_PAD_GEOMETRY_LOG`, `DM_KEEP_TOUCH_PAD` |
| `05` | `dm/ios/tests/duo-bge/` | banc d'essai de la manette au simulateur |
| `06` | `docs/env_switches.tsv` | documentation des trois variables ajoutées |

Clés `NSUserDefaults` utilisées par la manette : `DmPadLayout` (0 2D, 1 3D, 2 Tap ; existante), `DmPadSize` (0 petite x 0,85, 1 normale, 2 grande x 1,18), `DmPadOpacity2` (0 à 4, 3 par défaut), `DmPadHidden`, `DmPadHiddenHints` (la bulle d'aide s'affiche 3 fois).

Variables du banc d'essai (préfixe `SIMCTL_CHILD_` au lancement) : `DUO_HARNESS_PICTURE`, `DUO_HARNESS_PICTURE_TALL`, `DUO_HARNESS_PAD_OPACITY`, `DUO_HARNESS_PAD_SIZE`, `DUO_HARNESS_PAD_HIDDEN`, `DUO_HARNESS_PAD_DELAY`, `DUO_HARNESS_RESET_PAD`.

Une partie du code de 01, 03 et 04 est gardée par l'identifiant du jeu (`0100E0A01DD20000`) et une autre s'applique à tous les jeux (taille, opacité, masquage de la manette, Tap proposé dès que le jeu lit l'écran tactile). Ces patchs ne sont pas écrits pour être proposés tels quels à nxnative.

## 5. L'image

- 16:9 sur un écran large (iPhone classique, environ 2,17:1), affichée entière en « Ajuster » avec des bandes noires sur les côtés. « Remplir » y est ignoré, car l'interface 16:9 du jeu touche les bords.
- 4:3 exact sur un écran plus haut que 16:9 (iPhone Duo, iPad), en « Remplir » par défaut. L'interface du jeu reste dans la bande 16:9 centrale de l'image 4:3, donc le léger recadrage en haut et en bas ne coupe rien.
- iPhone Duo déplié (environ 1,42:1) : environ 3 % de la hauteur rognés en haut et en bas. Plié (environ 1,46:1) : un peu plus.
- iPad : « Remplir » seulement si le recadrage reste sous 8 % de la hauteur (vue jusqu'à 1,449:1). iPad Pro 13 pouces : 4:3 exact. iPad Air 11 pouces : rempli, environ 7 % rognés. iPad mini (1,532:1) : « Ajuster », avec deux fines bandes sur les côtés. Vu au simulateur seulement.
- La forme est choisie au lancement : plier ou déplier le Duo en cours de partie ne la recalcule pas, mais la décision « Remplir » est réévaluée à chaque mise en page.
- Un choix manuel « 1.43 » dans le lanceur n'est pas arrondi à 4:3 (les textes des menus glissent) ; seul « auto » arrondit.

## 6. La manette tactile

### 6.1 Disposition (disposition 3D, `pad_layout full`)

- Losange de droite : A « Saut » (deuxième ligne « Agir »), B « Esquive », X « Allié », Y « Frappe » (deuxième ligne « Tir »). A et Y environ 12 % plus grands. La lettre Switch figure en petit dans un coin de chaque touche, pour suivre les invites du jeu comme « (A) Sélect. ».
- Rangée du haut : ZL « Accroupi » (« Frein ») et L « Viseur » à gauche, R « Photo » et ZR « Courir » (« Boost ») à droite, R3 « Centrer » sous « Courir ». Pas de L3, que le jeu n'utilise pas. Moins « Carte », plus « Pause ».
- Barre d'objets à la place de la croix, au-dessus du stick gauche : ◀ (objet précédent), « Utiliser » (haut), ▶ (objet suivant), « Sac » (bas). Chaque touche est verrouillée au toucher : glisser hors d'« Utiliser » ne change pas d'objet.
- Caméra : glisser sur le tiers droit de l'écran (stick droit non dessiné).
- Roue crantée en haut au centre : appui bref pour le menu, appui long (0,45 s) pour masquer ou afficher la manette. Masquée, tous les touchers vont au jeu ; la roue reste visible à 35 % d'opacité.
- Si un mot ne tient pas dans sa touche à la plus petite taille, une forme courte le remplace (« Évite », « Vise », « Furtif », « Vue »).

### 6.2 Taille et placement

- Unité u = min(hauteur / 430, largeur / 900), bornée entre 0,74 et 1,05 sur iPhone (1,15 sur iPad), puis multipliée par la taille choisie. L'écran intérieur du Duo n'a donc pas de touches plus grosses, ni l'écran extérieur des touches qui couvrent l'image.
- Marge de 10 pt des zones sûres, 16 pt dans les coins arrondis.
- Zone de l'îlot dynamique : quand la marge latérale dépasse 40 pt et n'existe que d'un côté (Duo plié), les commandes peuvent aller dans cette marge, hors d'une bande centrale de 140 pt.
- En « Ajuster », les commandes vont dans les bandes noires latérales.
- Opacité : toute la couche des commandes (fond, contour, texte) suit les niveaux 0,25, 0,45, 0,70, 1 et 1 ; le niveau 4 a un fond trois fois plus marqué.
- iPad seulement (idiome `UIUserInterfaceIdiomPad`) : en paysage, deux blocs de prise ; la rangée des gâchettes descend à hauteur de pouce (haut du bloc à 400 x u du bas, en restant sous l'interface du jeu en haut à gauche, soit 40 % de la hauteur de l'image) ; marges de 28 pt ; en portrait, le bloc des commandes est centré à 58 % de la bande sous l'image ; R3 un peu plus grand. Les journaux de géométrie iPhone et Duo ont été comparés avant et après ces règles et n'avaient pas changé.

### 6.3 Rôles des boutons

Tirés de `BGE_InputMapping.ini` (disposition « remaster ») : A sauter, agir, valider ; B esquiver, retour ; Y frapper (véhicule : tirer) ; X allié ; L viseur ; R photo ; ZL accroupi (frein) ; ZR courir (boost) ; moins carte ; plus pause ; croix gauche et droite objet ; haut utiliser ; bas inventaire ; R3 recentrer la caméra.

Confirmés en jeu : Y frappe, moins carte, plus pause, croix bas inventaire, croix haut utiliser, L vue subjective, A valider (et charger par appui long). Non confirmés : A saut, B esquive, X allié, ZL, ZR, R3, croix gauche et droite, R. L'écran du jeu « Aide et options > Commandes » donne la correspondance officielle.

## 7. Méthodes d'essai

### 7.1 Hôte Mac, sans fenêtre ni son

La construction Mac de nxnative (`--platform mac`) se termine par la commande qui lance le jeu dans l'hôte Mac. Sans `DM_WINDOW=1 DM_AUDIO=1`, l'essai est invisible et muet. `outils/mac/lance.sh` reprend cette commande avec `DM_CTL`, `act.sh` envoie des actions puis fait une capture, `c.sh` ajoute des lignes. `DM_SCREEN_ASPECT=1.3333` donne l'image 4:3, `DM_OPMODE=0` le mode portable, `DM_ROMFS_OVERLAY=<dossier>` remplace un fichier de la RomFS.

### 7.2 Pilotage par `DM_CTL`

L'hôte relit le fichier toutes les 100 ms et exécute chaque ligne ajoutée : `A~0.2` (appui de 0,2 s), `A~1.5` (appui long), `~0.5` (pause), `Down~0.2`, `LUp~0.4` (stick gauche), `Plus~0.2`, `RS`, `shot <chemin.png>` (capture de l'image suivante), `atrace <adresse> <taille>` (trace des accès mémoire). Mettre une touche et ses `shot` dans le même envoi. `DM_PROBE_WATCH` fige ce jeu.

### 7.3 Banc d'essai au simulateur (patch 05)

- Construire : dans `dm/ios/tests/duo-bge`, `xcodegen generate --spec project.yml`, puis `xcodebuild build -project DuoHarness.xcodeproj -scheme DuoHarness -destination "platform=iOS Simulator,id=<udid>" -derivedDataPath <dossier> CODE_SIGNING_ALLOWED=NO`.
- Capturer : `outils/simulateur/capture.sh` installe le banc, force la disposition 3D, le lance avec `DM_KEEP_TOUCH_PAD=1`, `DM_PAD_GEOMETRY_LOG=1` et deux images fixes du jeu (16:9 et 4:3), puis fait une capture avec `simctl io`. `outils/simulateur/mesure.py` résume le journal de géométrie.
- Les images fixes ne sont pas fournies : elles se font depuis sa propre copie du jeu, par `shot` sur l'hôte Mac, en 16:9 puis avec `DM_SCREEN_ASPECT=1.3333`.
- Tests d'interface réels (UIKit) : schéma `DuoHarnessUI` (appui long sur la roue, menu, sous-menu d'opacité).
- Pièges : `simctl io screenshot` peut bloquer en écrivant sur un disque externe ; l'app lit le `.plist` de son conteneur, où un ancien choix « Tap » l'emporte sur `defaults write` (corriger avec `plutil -replace`) ; la manette du Mac compte comme connectée au simulateur (d'où `DM_KEEP_TOUCH_PAD`) ; la capture XCTest de l'écran intérieur du Duo sort noire ; sur iPad, le réglage Rotation « Paysage » est refusé en mode fenêtres, d'où `ipad-landscape-copy.sh`.

### 7.4 Pièges rencontrés

- Certaines validations demandent un appui d'environ une seconde : essayer `A~1.5` avant de conclure à un blocage.
- Sur iPhone, iOS peut relancer le processus de l'app en arrière-plan, écran éteint, et réécrire `Documents/log.txt`. Ni la liste des processus ni la date du journal ne prouvent qu'une partie tourne.
- Chaque réinstallation change le chemin du conteneur de données de l'app.
- `romfs.img` (8,6 Go) se copie par câble ; en Wi-Fi le transfert a échoué.
- Depuis la position « NOUVELLE PARTIE », haut boucle sur « SPEEDRUN ».

## 8. Défauts connus et pistes

1. Bande sombre en haut des sous-menus en 4:3 (Comment jouer, Options, Galerie, Charger, Pause et ses sous-écrans, Carte, Inventaire). Le menu principal, le jeu, l'interface en jeu et les cinématiques sont propres ; tout est correct en 16:9. Ces fonds sont des objets 3D vus par une caméra de menu à champ horizontal fixe : leur hauteur en pixels ne dépend pas de la hauteur de l'écran. Correctif envisagé, non fait : agrandir verticalement ces objets là où leur matrice monde est lue pour l'uniforme (caméra de menu : x > 4900 et 4990 < y < 5010). Le site `0x93c720` ne convient pas (il ne voit ni la base opaque ni le panneau de la carte).
2. Ubisoft Connect : la ligne reste dans le menu principal et dans la Pause, mais elle est inerte (échec silencieux grâce aux réponses hors ligne de l'hôte). Aucune clé de configuration ne la masque. Neutralisation possible, non appliquée : octet `main+0x1144616` de 06 à 02 (table de saut de la Pause) ; en `0x6b49d8`, brancher vers `0x6b7dc0`.
3. Rôles de boutons non confirmés en jeu (section 6.3).
4. iPad jamais essayé sur un appareil réel : la mémoire, la vitesse et la signature n'y sont pas connues ; Stage Manager non essayé.
5. Portrait non travaillé sur iPhone.
6. Recouvrements restants : sur iPhone classique, « Viseur » couvre le haut du portrait de l'héroïne ; sur Duo plié et iPhone classique, « Allié » et « Frappe » touchent le bout de certaines invites (lisibles par transparence) ; sur Duo plié, la barre d'objets est repoussée hors de la bande de l'îlot et n'est plus alignée sur le stick.
7. Profil encore provisoire.
8. Détails : le banc efface encore l'ancienne clé `DmPadOpacity` à sa remise à zéro ; au niveau d'opacité 4, le fond de la roue fonce aussi ; un commentaire de `DmGameMenu.h` décrit encore l'ancienne échelle d'opacité (`DmPadOpacity`, 2 = normal) alors que la clé est `DmPadOpacity2` et le niveau normal 3 ; le README du banc `duo-bge` indique `cd dm/ios/tests/duo` au lieu de `duo-bge`.

## 9. Points non vérifiés

- Le changement de `DMSH_CHAIN` dans `dmsh_chain.h` a probablement été régénéré par l'outil pendant une construction (`dmsh_chain.py --header`) après la modification de `shader_split.py`. Les tables générées du profil citent bien la chaîne `9d4021fc239e`, mais la régénération n'a pas été refaite pour le confirmer.
- Les rôles des boutons de la section 6.3 marqués « non confirmés ».
- Le comportement au pliage en cours de partie sur l'iPhone Duo réel.
- Le jeu sur iPad réel.
