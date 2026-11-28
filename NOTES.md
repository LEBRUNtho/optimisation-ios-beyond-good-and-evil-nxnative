# Technical notes

[English](#english) | [Français](#français)

## English

Working notes on the port of *Beyond Good & Evil 20th Anniversary Edition* (Switch) to iPhone, iPhone Duo and iPad with nxnative. They describe what was found in the game, what the patches do and how they were tested. Addresses are relative to the `main` module of version 1.0.0 of the game.

### 1. Purpose and status

- Game: ID `0100E0A01DD20000`, version 1.0.0, without update.
- Tool: nxnative, commit `eed6ffc95a0f08e3a9419263ae740017e8e43f95`. The game has no profile in this version of the tool: a provisional profile is generated on the first build (see `profil/LISEZMOI.md`).
- What works in the state described here: startup, menus in French, new game, cutscenes, combat, map, inventory, pause, autosave and loading, sound, 30 frames per second, game videos. Full screen 4:3 picture on the iPhone Duo folded and unfolded, full 16:9 on a regular iPhone. Game menus usable by touch. Touch controller specific to the game, in French, adjustable. A physical controller makes the touch controller disappear.
- Where this was seen: on a real iPhone Duo (controller and picture), on an iPhone 17 Pro Max (tests of the full game), on iPad in the simulator only (controller over a still image of the game, never the game itself).

### 2. The game, technically

#### 2.1 Identity and content

- SDK 16.2.0, 64 bit, NVN graphics API, Wwise audio, Jade engine (Ubisoft).
- Modules: `main` (build ID `505d9b393fb14e661366433c3b7871d6`), `sdk` (`3053b22935e32ddf15ef81997603e5c2`), `subsdk0` (GLSLC, the shader compiler, not loaded: the game's shaders are precompiled). No NRO.
- RomFS (8.63 GB, 89 files): `Data/Movies` (56 Bink 2 videos `.bk2`, 2.83 GB), `Data/Paks` (23 `.pak` archives, 5.80 GB, including `Resources.pak` 3.2 GB and `Shaders.pak` 43 MB), `Config/` (9 small `.ini` and `.spe` files), `Data/BigDir.jdproj`.
- Network and account imports present (`nn::socket`, `nn::ssl`, `nn::web`, `nn::account`, `nn::nifm`) for Ubisoft Connect. The nxnative host answers « offline ».
- Languages: en-US, ja, fr, de, es, it, nl, ru, ko, zh-Hant, zh-Hans, pt-BR.

#### 2.2 BPAK archives and shaders

- Header of 0x18 bytes: `"BPAK"`, u32 version (1), u32, u32, u32 number of entries, u32 index size.
- The index is at the end of the file. Per entry: u8 flag, u32 name length, name, u32 size, u32 stored size, u64 0, u64 offset counted from the end of the header. An entry whose stored size differs from its size is an LZ4 block.
- `.sbc` entry (shader): u32 NVN stage (0 vertex, 1 pixel, 5 compute), u32 length of the control section (0x880), u32 code length, u32 unknown, then the code area (magic `0x12345678`), then the control section (magic `0x98761234`).
- `Shaders.pak`: 12,829 shaders (12,542 pixel, 286 vertex, 1 compute), 2,001 unique after deduplication.
- The 22 other archives have no `.sbc` entry and their index has another form (nameless 29 byte entries, `Engine.pak` in version 0x201). The reader ignores any archive whose index names no `.sbc`.
- The shaders are single stage programs, paired at draw time. The label `#BPAK@` is therefore added to `SINGLE_STAGE` in `shader_split.py`, so that each vertex shader gets a coverage of pixel shaders. Without this, a pipeline was rejected (pixel inputs not written by the vertex shader).
- Standalone reader: `outils/bpak.py`. Reader built into the tool: `bpak_shaders` in `dm/gfx/tools/shader_split.py` (patch `patchs/amont/00-lecteur-bpak.patch`).

#### 2.3 Saves

- `Saves/global.sav` and `Saves/slot1.sav` to `slot4.sav`: rotation of four autosaves.
- Loading a game requires holding the button for about one second (ring around « (A) Charger »). A press of 0.8 s or less does nothing. The anniversary gallery is left the same way, with a long press on B.
- Save dates are shown in American format and in UTC. This is the behaviour of the game itself.

#### 2.4 Configuration files

The game reads `Config/*.ini` in plain text from the RomFS. For a test, they can be replaced by overlay (`DM_ROMFS_OVERLAY`).

- `Config/BGE.ini`: `[Display]` with `WindowWidth/Height_Switch_Docked` (1920 x 1080), `RenderWidth/Height_Switch_Docked` (1600 x 900), the `_Handheld` pairs, and `ScreenRatio` (0 custom, 1 square, 2 for 4:3, 3 for 16:9, the shipped value); `[LevelRenderResolution]` (render sizes per level).
- `Config/BGE_InputMapping.ini`: controls, « original » and « remaster » layouts.
- Also `SKU.ini`, `BGE_Build.ini`, `BGE_ShaderParameters.ini`.

#### 2.5 Addresses found in `main`

| Address | Role |
|---|---|
| `0x12d3c30` | display globals (render size at +0xdc, window size at +0xe4) |
| `0x982f10` | sets the render size (w0 width, w1 height) |
| `0x982f60` | sets the window size (w0, w1) |
| `0x12d391c` | table of 4 height / width floats indexed by `ScreenRatio` {1, 1, 0.75, 0.5625}; entry 2 at `0x12d3924`, entry 3 at `0x12d3928` |
| `0x917be4` | constructor of the display data: only write of `ScreenRatio` read from `BGE.ini` (`str w8, [x19, #0x1cc]`) |
| `0x917440`, `0x96e994`, `0x94866c` | viewport and projection; horizontal field of view, so a taller picture shows more at the top and bottom |
| `0x7a2d8`, `0x7a434`, `0x948b58` | `cmp #3` tests on `ScreenRatio` in the interface code (plus 73 hard coded 16/9 constants) |
| `0x9ddaa0` | `GetTouchScreenState<1>`: position scaled to 1280 x 720, 52 callers, including « Switch and touch » branches for the menus |
| `0x93cd10` | replays the list of deferred draws |
| `0x93c720` | fills the deferred queue of transparent objects |
| `0xd7320` | Pause menu loop: cursor bounded from 0 to 3, jump table at `0x1144615` |
| `0x6ae2b0` | main menu: state = cursor x 100 + 100; Ubisoft Connect = 200, handled at `0x6b49d8`, failure at `0x6b7dc0` |

### 3. The picture patch (`profil/patches.py`)

nxnative mechanism: the `FRAME_STEP` dictionary (build ID of `main` to a function) gives `main` the host state page; the `SCREEN_ASPECT` capability declares that the game follows `DM_SCREEN_ASPECT`. Field used: `state+0x48`, the output height (0 for 16:9, 1440 for 4:3 at 1920 wide). The Animal Crossing profile in nxnative served as a model. Without `DM_SCREEN_ASPECT`, the page stays at zero and the hooks run the original instructions.

Three hooks:

1. `0x982f10` (render size) and 2. `0x982f60` (window size): if `state+0x48` is not zero, height = width x output height / 1920, then entries 2 and 3 of the `ScreenRatio` table receive output height / 1920. The original instruction `adrp x8, main+0x12d3000` is replayed. Free registers on entry: x16, x17, w9, s16, s17.
3. `0x917be4`: on a screen taller than 16:9, the `ScreenRatio` index is forced to 2 before the original write.

Why index 2: the 2D interface was written for the original 4:3 and then adapted to 16:9 with hard coded constants. It is only consistent in exact 4:3 (index 2) or exact 16:9 (index 3). With index 3 on a taller screen, texts follow the height and frames follow the width. At 1.43:1, menu texts drift. Hence the choice: render in exact 4:3 on any screen taller than 16:9 and in 16:9 elsewhere. Rounding to 4:3 is done by the app (patch 03).

Checks done: first a test by configuration (`BGE.ini` overlaid at 1920 x 1440, 1600 x 1200, `ScreenRatio=2`: clean 4:3 picture; `ScreenRatio=3` with the same window: stretched picture), then the patch alone on the Mac host (16:9 unchanged, 3D without distortion at 1.43:1 and at 4:3), then on iPhone with 4:3 forced, then on the real iPhone Duo.

### 4. Changes to the tool, patch by patch

| Patch | Files | Content |
|---|---|---|
| `amont/00` | `dm/gfx/tools/shader_split.py`, `dm/gfx/nvn/dmsh_chain.h` | `bpak_shaders` reader, dispatch on the `BPAK` magic in `scan_file_in` (archive read by memory mapping, only the `.sbc` are decompressed), `#BPAK@` in `SINGLE_STAGE`; `DMSH_CHAIN` goes from `343aa69bfb7a` to `9d4021fc239e` |
| `01` | `dm/host/hle_hid.c`, `dm/host/front.h`, `dm/ios/Sources/DmGamepad.m`, `dm/ios/tests/duo` | `dm_touch_console()`: touches and gestures also delivered in docked mode for this game (the game reads the touch screen for its menus, and docked mode keeps the 1080p picture instead of the 720p of handheld mode); `DM_TOUCH_CONSOLE` to force or disable; Tap layout offered as soon as the game reads the touch screen |
| `02` | `dm/games/game.py`, `settings.tsv`, `README.md`, `dm/ios/Sources/front_ios.m`, `dm/ios/tests/duo` | profile key `picture_fit` (`fit` by default, `fill`), `#define DM_GAME_PICTURE_FIT`, default value of the Picture setting `DM_GAME_PICTURE_FIT\|fit` |
| `03` | `dm/ios/Sources/front_ios.m`, `dm/ios/tests/duo` | auto shape rounded to 4:3 for this game; `picture_fill_allowed()`; without launcher (`DM_LAUNCHER=0`), a missing `DM_SCREEN_ASPECT` means « auto » |
| `04` | `dm/ios/Sources/DmGamepad.m`, `DmGameMenu.h`, `GameMenu.swift` | game controller (`g_bge`, table `k_bge`), iPad rules (`g_bge_pad`, constants `K_PAD_*`), size, opacity and hiding for all games, long press on the gear (0.45 s), help bubble, `DM_PAD_GEOMETRY_LOG`, `DM_KEEP_TOUCH_PAD` |
| `05` | `dm/ios/tests/duo-bge/` | controller test bench in the simulator |
| `06` | `docs/env_switches.tsv` | documentation of the three added variables |

`NSUserDefaults` keys used by the controller: `DmPadLayout` (0 2D, 1 3D, 2 Tap; existing), `DmPadSize` (0 small x 0.85, 1 normal, 2 large x 1.18), `DmPadOpacity2` (0 to 4, 3 by default), `DmPadHidden`, `DmPadHiddenHints` (the help bubble is shown 3 times).

Test bench variables (prefix `SIMCTL_CHILD_` at launch): `DUO_HARNESS_PICTURE`, `DUO_HARNESS_PICTURE_TALL`, `DUO_HARNESS_PAD_OPACITY`, `DUO_HARNESS_PAD_SIZE`, `DUO_HARNESS_PAD_HIDDEN`, `DUO_HARNESS_PAD_DELAY`, `DUO_HARNESS_RESET_PAD`.

Part of the code of 01, 03 and 04 is guarded by the game identifier (`0100E0A01DD20000`) and another part applies to all games (size, opacity, hiding of the controller, Tap offered as soon as the game reads the touch screen). These patches are not written to be offered as is to nxnative.

### 5. The picture

- 16:9 on a wide screen (regular iPhone, about 2.17:1), shown in full in « Ajuster » (Fit) with black bars on the sides. « Remplir » (Fill) is ignored there, because the game's 16:9 interface touches the edges.
- Exact 4:3 on a screen taller than 16:9 (iPhone Duo, iPad), in « Remplir » by default. The game interface stays in the central 16:9 band of the 4:3 picture, so the slight crop at the top and bottom cuts nothing.
- iPhone Duo unfolded (about 1.42:1): about 3 % of the height trimmed at the top and bottom. Folded (about 1.46:1): a little more.
- iPad: « Remplir » only if the crop stays under 8 % of the height (view up to 1.449:1). iPad Pro 13 inch: exact 4:3. iPad Air 11 inch: filled, about 7 % trimmed. iPad mini (1.532:1): « Ajuster », with two thin bars on the sides. Seen in the simulator only.
- The shape is chosen at launch: folding or unfolding the Duo during play does not recompute it, but the « Remplir » decision is re-evaluated on each layout.
- A manual choice « 1.43 » in the launcher is not rounded to 4:3 (menu texts drift); only « auto » rounds.

### 6. The touch controller

#### 6.1 Layout (3D layout, `pad_layout full`)

- Right diamond: A « Saut » (Jump) (second line « Agir », Act), B « Esquive » (Dodge), X « Allié » (Ally), Y « Frappe » (Strike) (second line « Tir », Shoot). A and Y about 12 % larger. The Switch letter appears small in a corner of each button, to follow the game's prompts such as « (A) Sélect. ».
- Top row: ZL « Accroupi » (Crouch) (« Frein », Brake) and L « Viseur » (Aim) on the left, R « Photo » (Photo) and ZR « Courir » (Run) (« Boost », Boost) on the right, R3 « Centrer » (Center) under « Courir ». No L3, which the game does not use. Minus « Carte » (Map), plus « Pause » (Pause).
- Item bar instead of the D-pad, above the left stick: ◀ (previous item), « Utiliser » (Use) (up), ▶ (next item), « Sac » (Bag) (down). Each button is locked on touch: sliding off « Utiliser » does not change item.
- Camera: swipe on the right third of the screen (right stick not drawn).
- Gear at the top center: short press for the menu, long press (0.45 s) to hide or show the controller. When hidden, all touches go to the game; the gear stays visible at 35 % opacity.
- If a word does not fit in its button at the smallest size, a short form replaces it (« Évite », « Vise », « Furtif », « Vue »).
- Language: these French words are used when the game is built in French (`-l fr`, or French picked in the app's settings), tested by one function, `dm_pad_french()` in `DmGamepad.m`, which reads `DM_LANG`. In any other language the buttons read in English: A « Jump » (« Act »), B « Dodge », X « Ally », Y « Attack » (« Shoot »), ZL « Crouch » (« Brake »), L « Aim », R « Photo », ZR « Run » (« Boost »), R3 « Recenter », minus « Map », plus « Pause », item bar « Use » and « Items ». English short forms: « Sneak » (Crouch) and « Cam » (Recenter); « Dodge » and « Aim » are short enough to need none. The hint (« Long press: show the controls ») and the menu rows (« Hide the controls », « Button opacity », « Button size ») are then the English ones nxnative uses for the other games. These English words follow the roles of `BGE_InputMapping.ini`; they were not compared with the game's own English texts.

#### 6.2 Size and placement

- Unit u = min(height / 430, width / 900), bounded between 0.74 and 1.05 on iPhone (1.15 on iPad), then multiplied by the chosen size. The inner screen of the Duo therefore does not get bigger buttons, nor the outer screen buttons that cover the picture.
- Margin of 10 pt from the safe areas, 16 pt in the rounded corners.
- Dynamic Island area: when the side margin exceeds 40 pt and exists on one side only (folded Duo), controls may go into this margin, outside a central band of 140 pt.
- In « Ajuster », the controls go into the black side bars.
- Opacity: the whole control layer (background, outline, text) follows the levels 0.25, 0.45, 0.70, 1 and 1; level 4 has a background three times stronger.
- iPad only (idiom `UIUserInterfaceIdiomPad`): in landscape, two grip blocks; the trigger row moves down to thumb height (top of the block at 400 x u from the bottom, staying below the game interface at the top left, that is 40 % of the picture height); margins of 28 pt; in portrait, the control block is centered at 58 % of the band below the picture; R3 slightly larger. The iPhone and Duo geometry logs were compared before and after these rules and had not changed.

#### 6.3 Button roles

Taken from `BGE_InputMapping.ini` (« remaster » layout): A jump, act, confirm; B dodge, back; Y strike (vehicle: shoot); X ally; L aim; R photo; ZL crouch (brake); ZR run (boost); minus map; plus pause; D-pad left and right item; up use; down inventory; R3 recenter the camera.

Confirmed in game: Y strike, minus map, plus pause, D-pad down inventory, D-pad up use, L first person view, A confirm (and load with a long press). Not confirmed: A jump, B dodge, X ally, ZL, ZR, R3, D-pad left and right, R. The game screen « Aide et options > Commandes » gives the official mapping.

### 7. Test methods

#### 7.1 Mac host, without window or sound

The nxnative Mac build (`--platform mac`) ends with the command that runs the game in the Mac host. Without `DM_WINDOW=1 DM_AUDIO=1`, the test is invisible and silent. `outils/mac/lance.sh` reuses this command with `DM_CTL`, `act.sh` sends actions then takes a screenshot, `c.sh` appends lines. `DM_SCREEN_ASPECT=1.3333` gives the 4:3 picture, `DM_OPMODE=0` handheld mode, `DM_ROMFS_OVERLAY=<dossier>` replaces a RomFS file.

#### 7.2 Driving through `DM_CTL`

The host rereads the file every 100 ms and runs each added line: `A~0.2` (press of 0.2 s), `A~1.5` (long press), `~0.5` (pause), `Down~0.2`, `LUp~0.4` (left stick), `Plus~0.2`, `RS`, `shot <chemin.png>` (screenshot of the next frame), `atrace <adresse> <taille>` (trace of memory accesses). Put a button and its `shot` in the same send. `DM_PROBE_WATCH` freezes this game.

#### 7.3 Test bench in the simulator (patch 05)

- Build: in `dm/ios/tests/duo-bge`, `xcodegen generate --spec project.yml`, then `xcodebuild build -project DuoHarness.xcodeproj -scheme DuoHarness -destination "platform=iOS Simulator,id=<udid>" -derivedDataPath <dossier> CODE_SIGNING_ALLOWED=NO`.
- Capture: `outils/simulateur/capture.sh` installs the bench, forces the 3D layout, launches it with `DM_KEEP_TOUCH_PAD=1`, `DM_PAD_GEOMETRY_LOG=1` and two still images of the game (16:9 and 4:3), then takes a screenshot with `simctl io`. `outils/simulateur/mesure.py` summarises the geometry log.
- The still images are not provided: they are made from your own copy of the game, with `shot` on the Mac host, in 16:9 and then with `DM_SCREEN_ASPECT=1.3333`.
- Real interface tests (UIKit): scheme `DuoHarnessUI` (long press on the gear, menu, opacity submenu).
- Pitfalls: `simctl io screenshot` can hang when writing to an external disk; the app reads the `.plist` of its container, where an old « Tap » choice wins over `defaults write` (fix with `plutil -replace`); the Mac's controller counts as connected to the simulator (hence `DM_KEEP_TOUCH_PAD`); the XCTest screenshot of the Duo inner screen comes out black; on iPad, the « Paysage » (Landscape) Rotation setting is refused in windowed mode, hence `ipad-landscape-copy.sh`.

#### 7.4 Pitfalls met

- Some confirmations need a press of about one second: try `A~1.5` before concluding that something is stuck.
- On iPhone, iOS can relaunch the app process in the background, screen off, and rewrite `Documents/log.txt`. Neither the process list nor the log date prove that a game is running.
- Each reinstall changes the path of the app's data container.
- `romfs.img` (8.6 GB) is copied by cable; over Wi-Fi the transfer failed.
- From the « NOUVELLE PARTIE » (New game) position, up loops to « SPEEDRUN ».

### 8. Known issues and leads

1. Dark band at the top of the submenus in 4:3 (How to play, Options, Gallery, Load, Pause and its subscreens, Map, Inventory). The main menu, the game, the in-game interface and the cutscenes are clean; everything is correct in 16:9. These backgrounds are 3D objects seen by a menu camera with a fixed horizontal field: their height in pixels does not depend on the screen height. Fix considered, not done: stretch these objects vertically where their world matrix is read for the uniform (menu camera: x > 4900 and 4990 < y < 5010). The site `0x93c720` is not suitable (it sees neither the opaque base nor the map panel).
2. Ubisoft Connect: the line stays in the main menu and in the Pause menu, but it is inert (silent failure thanks to the host's offline answers). No configuration key hides it. Possible neutralisation, not applied: byte `main+0x1144616` from 06 to 02 (Pause jump table); at `0x6b49d8`, branch to `0x6b7dc0`.
3. Button roles not confirmed in game (section 6.3).
4. iPad never tried on a real device: memory, speed and signing are not known there; Stage Manager not tried.
5. Portrait not worked on for iPhone.
6. Remaining overlaps: on a regular iPhone, « Viseur » covers the top of the heroine's portrait; on the folded Duo and the regular iPhone, « Allié » and « Frappe » touch the end of some prompts (readable through transparency); on the folded Duo, the item bar is pushed out of the island band and is no longer aligned with the stick.
7. Profile still provisional.
8. Details: the bench still erases the old key `DmPadOpacity` on reset; at opacity level 4, the gear background darkens too; a comment in `DmGameMenu.h` still describes the old opacity scale (`DmPadOpacity`, 2 = normal) while the key is `DmPadOpacity2` and the normal level is 3; the README of the `duo-bge` bench says `cd dm/ios/tests/duo` instead of `duo-bge`.

### 9. Points not verified

- The change of `DMSH_CHAIN` in `dmsh_chain.h` was probably regenerated by the tool during a build (`dmsh_chain.py --header`) after `shader_split.py` was modified. The generated tables of the profile do cite the chain `9d4021fc239e`, but the regeneration was not redone to confirm it.
- The button roles of section 6.3 marked « not confirmed ».
- The behaviour when folding during play on the real iPhone Duo.
- The game on a real iPad.

## Français

**Notes techniques**

Notes de travail du portage de *Beyond Good & Evil 20th Anniversary Edition* (Switch) sur iPhone, iPhone Duo et iPad avec nxnative. Elles décrivent ce qui a été relevé dans le jeu, ce que font les patchs et comment ils ont été essayés. Les adresses sont relatives au module `main` de la version 1.0.0 du jeu.

### 1. Objet et état

- Jeu : ID `0100E0A01DD20000`, version 1.0.0, sans mise à jour.
- Outil : nxnative, commit `eed6ffc95a0f08e3a9419263ae740017e8e43f95`. Le jeu n'a pas de profil dans cette version de l'outil : un profil provisoire est généré à la première construction (voir `profil/LISEZMOI.md`).
- Ce qui marche dans l'état décrit ici : démarrage, menus en français, nouvelle partie, cinématiques, combat, carte, inventaire, pause, sauvegarde automatique et chargement, son, 30 images par seconde, vidéos du jeu. Image 4:3 plein écran sur l'iPhone Duo plié et déplié, 16:9 entière sur un iPhone classique. Menus du jeu utilisables au doigt. Manette tactile propre au jeu, en français, réglable. Une manette physique fait disparaître la manette tactile.
- Où cela a été vu : sur un iPhone Duo réel (manette et image), sur un iPhone 17 Pro Max (essais du jeu complet), sur iPad au simulateur seulement (manette sur une image fixe du jeu, jamais le jeu lui-même).

### 2. Le jeu, techniquement

#### 2.1 Identité et contenu

- SDK 16.2.0, 64 bits, API graphique NVN, audio Wwise, moteur Jade (Ubisoft).
- Modules : `main` (build ID `505d9b393fb14e661366433c3b7871d6`), `sdk` (`3053b22935e32ddf15ef81997603e5c2`), `subsdk0` (GLSLC, le compilateur de shaders, non chargé : les shaders du jeu sont précompilés). Pas de NRO.
- RomFS (8,63 Go, 89 fichiers) : `Data/Movies` (56 vidéos Bink 2 `.bk2`, 2,83 Go), `Data/Paks` (23 archives `.pak`, 5,80 Go, dont `Resources.pak` 3,2 Go et `Shaders.pak` 43 Mo), `Config/` (9 petits fichiers `.ini` et `.spe`), `Data/BigDir.jdproj`.
- Imports réseau et compte présents (`nn::socket`, `nn::ssl`, `nn::web`, `nn::account`, `nn::nifm`) pour Ubisoft Connect. L'hôte de nxnative y répond « hors ligne ».
- Langues : en-US, ja, fr, de, es, it, nl, ru, ko, zh-Hant, zh-Hans, pt-BR.

#### 2.2 Archives BPAK et shaders

- En-tête de 0x18 octets : `"BPAK"`, u32 version (1), u32, u32, u32 nombre d'entrées, u32 taille de l'index.
- L'index est à la fin du fichier. Par entrée : u8 drapeau, u32 longueur du nom, nom, u32 taille, u32 taille stockée, u64 0, u64 position comptée depuis la fin de l'en-tête. Une entrée dont la taille stockée diffère de la taille est un bloc LZ4.
- Entrée `.sbc` (shader) : u32 étage NVN (0 sommets, 1 pixels, 5 calcul), u32 longueur de la section de contrôle (0x880), u32 longueur du code, u32 inconnu, puis la zone de code (magie `0x12345678`), puis la section de contrôle (magie `0x98761234`).
- `Shaders.pak` : 12 829 shaders (12 542 de pixels, 286 de sommets, 1 de calcul), 2 001 uniques après déduplication.
- Les 22 autres archives n'ont pas d'entrée `.sbc` et leur index a une autre forme (entrées sans nom de 29 octets, `Engine.pak` en version 0x201). Le lecteur ignore toute archive dont l'index ne cite aucun `.sbc`.
- Les shaders sont des programmes d'un seul étage, appariés au moment du dessin. Le libellé `#BPAK@` est donc ajouté à `SINGLE_STAGE` dans `shader_split.py`, pour que chaque shader de sommets reçoive une couverture de shaders de pixels. Sans cela, une pipeline était refusée (entrées de pixels non écrites par le shader de sommets).
- Lecteur autonome : `outils/bpak.py`. Lecteur intégré à l'outil : `bpak_shaders` dans `dm/gfx/tools/shader_split.py` (patch `patchs/amont/00-lecteur-bpak.patch`).

#### 2.3 Sauvegardes

- `Saves/global.sav` et `Saves/slot1.sav` à `slot4.sav` : tourniquet de quatre sauvegardes automatiques.
- Charger une partie demande un appui maintenu d'environ une seconde (anneau autour de « (A) Charger »). Un appui de 0,8 s ou moins ne fait rien. La galerie anniversaire se quitte de la même façon, par un appui long sur B.
- Les dates des sauvegardes sont affichées au format américain et en UTC. C'est le comportement du jeu lui-même.

#### 2.4 Fichiers de configuration

Le jeu lit `Config/*.ini` en clair dans la RomFS. Pour un essai, ils peuvent être remplacés par superposition (`DM_ROMFS_OVERLAY`).

- `Config/BGE.ini` : `[Display]` avec `WindowWidth/Height_Switch_Docked` (1920 x 1080), `RenderWidth/Height_Switch_Docked` (1600 x 900), les paires `_Handheld`, et `ScreenRatio` (0 personnalisé, 1 carré, 2 pour 4:3, 3 pour 16:9, la valeur livrée) ; `[LevelRenderResolution]` (tailles de rendu par niveau).
- `Config/BGE_InputMapping.ini` : commandes, dispositions « original » et « remaster ».
- Aussi `SKU.ini`, `BGE_Build.ini`, `BGE_ShaderParameters.ini`.

#### 2.5 Adresses relevées dans `main`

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

### 3. Le patch d'image (`profil/patches.py`)

Mécanisme de nxnative : le dictionnaire `FRAME_STEP` (build ID de `main` vers une fonction) donne à `main` la page d'état de l'hôte ; la capacité `SCREEN_ASPECT` déclare que le jeu suit `DM_SCREEN_ASPECT`. Champ utilisé : `state+0x48`, la hauteur de sortie (0 pour 16:9, 1440 pour 4:3 à 1920 de large). Le profil d'Animal Crossing dans nxnative a servi de modèle. Sans `DM_SCREEN_ASPECT`, la page reste à zéro et les crochets exécutent les instructions d'origine.

Trois crochets :

1. `0x982f10` (taille de rendu) et 2. `0x982f60` (taille de fenêtre) : si `state+0x48` n'est pas nul, hauteur = largeur x hauteur de sortie / 1920, puis les entrées 2 et 3 de la table `ScreenRatio` reçoivent hauteur de sortie / 1920. L'instruction d'origine `adrp x8, main+0x12d3000` est rejouée. Registres libres à l'entrée : x16, x17, w9, s16, s17.
3. `0x917be4` : sur un écran plus haut que 16:9, l'index `ScreenRatio` est forcé à 2 avant l'écriture d'origine.

Pourquoi l'index 2 : l'interface 2D a été écrite pour le 4:3 d'origine puis adaptée au 16:9 par des constantes en dur. Elle n'est cohérente qu'en 4:3 exact (index 2) ou en 16:9 exact (index 3). Avec l'index 3 sur un écran plus haut, les textes suivent la hauteur et les cadres la largeur. À 1,43:1, les textes des menus glissent. D'où le choix : rendre en 4:3 exact sur tout écran plus haut que 16:9 et en 16:9 ailleurs. L'arrondi à 4:3 est fait par l'app (patch 03).

Vérifications faites : essai par configuration d'abord (`BGE.ini` superposé en 1920 x 1440, 1600 x 1200, `ScreenRatio=2` : image 4:3 propre ; `ScreenRatio=3` avec la même fenêtre : image étirée), puis le patch seul sur l'hôte Mac (16:9 inchangé, 3D sans déformation en 1,43:1 et en 4:3), puis sur iPhone avec le 4:3 forcé, puis sur l'iPhone Duo réel.

### 4. Les modifications de l'outil, patch par patch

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

### 5. L'image

- 16:9 sur un écran large (iPhone classique, environ 2,17:1), affichée entière en « Ajuster » avec des bandes noires sur les côtés. « Remplir » y est ignoré, car l'interface 16:9 du jeu touche les bords.
- 4:3 exact sur un écran plus haut que 16:9 (iPhone Duo, iPad), en « Remplir » par défaut. L'interface du jeu reste dans la bande 16:9 centrale de l'image 4:3, donc le léger recadrage en haut et en bas ne coupe rien.
- iPhone Duo déplié (environ 1,42:1) : environ 3 % de la hauteur rognés en haut et en bas. Plié (environ 1,46:1) : un peu plus.
- iPad : « Remplir » seulement si le recadrage reste sous 8 % de la hauteur (vue jusqu'à 1,449:1). iPad Pro 13 pouces : 4:3 exact. iPad Air 11 pouces : rempli, environ 7 % rognés. iPad mini (1,532:1) : « Ajuster », avec deux fines bandes sur les côtés. Vu au simulateur seulement.
- La forme est choisie au lancement : plier ou déplier le Duo en cours de partie ne la recalcule pas, mais la décision « Remplir » est réévaluée à chaque mise en page.
- Un choix manuel « 1.43 » dans le lanceur n'est pas arrondi à 4:3 (les textes des menus glissent) ; seul « auto » arrondit.

### 6. La manette tactile

#### 6.1 Disposition (disposition 3D, `pad_layout full`)

- Losange de droite : A « Saut » (deuxième ligne « Agir »), B « Esquive », X « Allié », Y « Frappe » (deuxième ligne « Tir »). A et Y environ 12 % plus grands. La lettre Switch figure en petit dans un coin de chaque touche, pour suivre les invites du jeu comme « (A) Sélect. ».
- Rangée du haut : ZL « Accroupi » (« Frein ») et L « Viseur » à gauche, R « Photo » et ZR « Courir » (« Boost ») à droite, R3 « Centrer » sous « Courir ». Pas de L3, que le jeu n'utilise pas. Moins « Carte », plus « Pause ».
- Barre d'objets à la place de la croix, au-dessus du stick gauche : ◀ (objet précédent), « Utiliser » (haut), ▶ (objet suivant), « Sac » (bas). Chaque touche est verrouillée au toucher : glisser hors d'« Utiliser » ne change pas d'objet.
- Caméra : glisser sur le tiers droit de l'écran (stick droit non dessiné).
- Roue crantée en haut au centre : appui bref pour le menu, appui long (0,45 s) pour masquer ou afficher la manette. Masquée, tous les touchers vont au jeu ; la roue reste visible à 35 % d'opacité.
- Si un mot ne tient pas dans sa touche à la plus petite taille, une forme courte le remplace (« Évite », « Vise », « Furtif », « Vue »).
- Langue : ces mots français servent quand le jeu est construit en français (`-l fr`, ou français choisi dans les réglages de l'app), par une seule fonction, `dm_pad_french()` dans `DmGamepad.m`, qui lit `DM_LANG`. Dans toute autre langue, les touches sont en anglais : A « Jump » (« Act »), B « Dodge », X « Ally », Y « Attack » (« Shoot »), ZL « Crouch » (« Brake »), L « Aim », R « Photo », ZR « Run » (« Boost »), R3 « Recenter », moins « Map », plus « Pause », barre d'objets « Use » et « Items ». Formes courtes anglaises : « Sneak » (Crouch) et « Cam » (Recenter) ; « Dodge » et « Aim » sont assez courts pour s'en passer. La bulle d'aide (« Long press: show the controls ») et les lignes du menu (« Hide the controls », « Button opacity », « Button size ») sont alors celles, en anglais, que nxnative montre pour les autres jeux. Ces mots anglais suivent les rôles de `BGE_InputMapping.ini` ; ils n'ont pas été comparés aux textes anglais du jeu.

#### 6.2 Taille et placement

- Unité u = min(hauteur / 430, largeur / 900), bornée entre 0,74 et 1,05 sur iPhone (1,15 sur iPad), puis multipliée par la taille choisie. L'écran intérieur du Duo n'a donc pas de touches plus grosses, ni l'écran extérieur des touches qui couvrent l'image.
- Marge de 10 pt des zones sûres, 16 pt dans les coins arrondis.
- Zone de l'îlot dynamique : quand la marge latérale dépasse 40 pt et n'existe que d'un côté (Duo plié), les commandes peuvent aller dans cette marge, hors d'une bande centrale de 140 pt.
- En « Ajuster », les commandes vont dans les bandes noires latérales.
- Opacité : toute la couche des commandes (fond, contour, texte) suit les niveaux 0,25, 0,45, 0,70, 1 et 1 ; le niveau 4 a un fond trois fois plus marqué.
- iPad seulement (idiome `UIUserInterfaceIdiomPad`) : en paysage, deux blocs de prise ; la rangée des gâchettes descend à hauteur de pouce (haut du bloc à 400 x u du bas, en restant sous l'interface du jeu en haut à gauche, soit 40 % de la hauteur de l'image) ; marges de 28 pt ; en portrait, le bloc des commandes est centré à 58 % de la bande sous l'image ; R3 un peu plus grand. Les journaux de géométrie iPhone et Duo ont été comparés avant et après ces règles et n'avaient pas changé.

#### 6.3 Rôles des boutons

Tirés de `BGE_InputMapping.ini` (disposition « remaster ») : A sauter, agir, valider ; B esquiver, retour ; Y frapper (véhicule : tirer) ; X allié ; L viseur ; R photo ; ZL accroupi (frein) ; ZR courir (boost) ; moins carte ; plus pause ; croix gauche et droite objet ; haut utiliser ; bas inventaire ; R3 recentrer la caméra.

Confirmés en jeu : Y frappe, moins carte, plus pause, croix bas inventaire, croix haut utiliser, L vue subjective, A valider (et charger par appui long). Non confirmés : A saut, B esquive, X allié, ZL, ZR, R3, croix gauche et droite, R. L'écran du jeu « Aide et options > Commandes » donne la correspondance officielle.

### 7. Méthodes d'essai

#### 7.1 Hôte Mac, sans fenêtre ni son

La construction Mac de nxnative (`--platform mac`) se termine par la commande qui lance le jeu dans l'hôte Mac. Sans `DM_WINDOW=1 DM_AUDIO=1`, l'essai est invisible et muet. `outils/mac/lance.sh` reprend cette commande avec `DM_CTL`, `act.sh` envoie des actions puis fait une capture, `c.sh` ajoute des lignes. `DM_SCREEN_ASPECT=1.3333` donne l'image 4:3, `DM_OPMODE=0` le mode portable, `DM_ROMFS_OVERLAY=<dossier>` remplace un fichier de la RomFS.

#### 7.2 Pilotage par `DM_CTL`

L'hôte relit le fichier toutes les 100 ms et exécute chaque ligne ajoutée : `A~0.2` (appui de 0,2 s), `A~1.5` (appui long), `~0.5` (pause), `Down~0.2`, `LUp~0.4` (stick gauche), `Plus~0.2`, `RS`, `shot <chemin.png>` (capture de l'image suivante), `atrace <adresse> <taille>` (trace des accès mémoire). Mettre une touche et ses `shot` dans le même envoi. `DM_PROBE_WATCH` fige ce jeu.

#### 7.3 Banc d'essai au simulateur (patch 05)

- Construire : dans `dm/ios/tests/duo-bge`, `xcodegen generate --spec project.yml`, puis `xcodebuild build -project DuoHarness.xcodeproj -scheme DuoHarness -destination "platform=iOS Simulator,id=<udid>" -derivedDataPath <dossier> CODE_SIGNING_ALLOWED=NO`.
- Capturer : `outils/simulateur/capture.sh` installe le banc, force la disposition 3D, le lance avec `DM_KEEP_TOUCH_PAD=1`, `DM_PAD_GEOMETRY_LOG=1` et deux images fixes du jeu (16:9 et 4:3), puis fait une capture avec `simctl io`. `outils/simulateur/mesure.py` résume le journal de géométrie.
- Les images fixes ne sont pas fournies : elles se font depuis sa propre copie du jeu, par `shot` sur l'hôte Mac, en 16:9 puis avec `DM_SCREEN_ASPECT=1.3333`.
- Tests d'interface réels (UIKit) : schéma `DuoHarnessUI` (appui long sur la roue, menu, sous-menu d'opacité).
- Pièges : `simctl io screenshot` peut bloquer en écrivant sur un disque externe ; l'app lit le `.plist` de son conteneur, où un ancien choix « Tap » l'emporte sur `defaults write` (corriger avec `plutil -replace`) ; la manette du Mac compte comme connectée au simulateur (d'où `DM_KEEP_TOUCH_PAD`) ; la capture XCTest de l'écran intérieur du Duo sort noire ; sur iPad, le réglage Rotation « Paysage » est refusé en mode fenêtres, d'où `ipad-landscape-copy.sh`.

#### 7.4 Pièges rencontrés

- Certaines validations demandent un appui d'environ une seconde : essayer `A~1.5` avant de conclure à un blocage.
- Sur iPhone, iOS peut relancer le processus de l'app en arrière-plan, écran éteint, et réécrire `Documents/log.txt`. Ni la liste des processus ni la date du journal ne prouvent qu'une partie tourne.
- Chaque réinstallation change le chemin du conteneur de données de l'app.
- `romfs.img` (8,6 Go) se copie par câble ; en Wi-Fi le transfert a échoué.
- Depuis la position « NOUVELLE PARTIE », haut boucle sur « SPEEDRUN ».

### 8. Défauts connus et pistes

1. Bande sombre en haut des sous-menus en 4:3 (Comment jouer, Options, Galerie, Charger, Pause et ses sous-écrans, Carte, Inventaire). Le menu principal, le jeu, l'interface en jeu et les cinématiques sont propres ; tout est correct en 16:9. Ces fonds sont des objets 3D vus par une caméra de menu à champ horizontal fixe : leur hauteur en pixels ne dépend pas de la hauteur de l'écran. Correctif envisagé, non fait : agrandir verticalement ces objets là où leur matrice monde est lue pour l'uniforme (caméra de menu : x > 4900 et 4990 < y < 5010). Le site `0x93c720` ne convient pas (il ne voit ni la base opaque ni le panneau de la carte).
2. Ubisoft Connect : la ligne reste dans le menu principal et dans la Pause, mais elle est inerte (échec silencieux grâce aux réponses hors ligne de l'hôte). Aucune clé de configuration ne la masque. Neutralisation possible, non appliquée : octet `main+0x1144616` de 06 à 02 (table de saut de la Pause) ; en `0x6b49d8`, brancher vers `0x6b7dc0`.
3. Rôles de boutons non confirmés en jeu (section 6.3).
4. iPad jamais essayé sur un appareil réel : la mémoire, la vitesse et la signature n'y sont pas connues ; Stage Manager non essayé.
5. Portrait non travaillé sur iPhone.
6. Recouvrements restants : sur iPhone classique, « Viseur » couvre le haut du portrait de l'héroïne ; sur Duo plié et iPhone classique, « Allié » et « Frappe » touchent le bout de certaines invites (lisibles par transparence) ; sur Duo plié, la barre d'objets est repoussée hors de la bande de l'îlot et n'est plus alignée sur le stick.
7. Profil encore provisoire.
8. Détails : le banc efface encore l'ancienne clé `DmPadOpacity` à sa remise à zéro ; au niveau d'opacité 4, le fond de la roue fonce aussi ; un commentaire de `DmGameMenu.h` décrit encore l'ancienne échelle d'opacité (`DmPadOpacity`, 2 = normal) alors que la clé est `DmPadOpacity2` et le niveau normal 3 ; le README du banc `duo-bge` indique `cd dm/ios/tests/duo` au lieu de `duo-bge`.

### 9. Points non vérifiés

- Le changement de `DMSH_CHAIN` dans `dmsh_chain.h` a probablement été régénéré par l'outil pendant une construction (`dmsh_chain.py --header`) après la modification de `shader_split.py`. Les tables générées du profil citent bien la chaîne `9d4021fc239e`, mais la régénération n'a pas été refaite pour le confirmer.
- Les rôles des boutons de la section 6.3 marqués « non confirmés ».
- Le comportement au pliage en cours de partie sur l'iPhone Duo réel.
- Le jeu sur iPad réel.
