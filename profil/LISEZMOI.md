# Game profile 0100E0A01DD20000

[English](#english) | [Français](#français)

## English

Two files of the profile used for this port:

- `game.tsv`: identity, memory, shader split, `pad_layout full` (3D controller layout) and `picture_fit fill` (key added by patch 02; without this patch, `game.py` rejects the key).
- `patches.py`: the game patch that gives a 4:3 picture without distortion on a screen taller than 16:9 (three hooks in `main` 1.0.0, build ID `505d9b393fb14e661366433c3b7871d6`, capability `SCREEN_ASPECT`). Details in `NOTES.md`, section 3.

The other tables of the profile (`shader_map.tsv`, `cb_extent.tsv`, `shader_pairs.tsv`, etc.) are not provided: the build regenerates them from the copy of the game.

### Where to put them

The game has no profile in `dm/games` of nxnative (commit eed6ffc). `scripts/build_ipa_from_nsp.py` then creates a provisional profile in the build folder, and reuses it:

```
<dossier du NSP>/0100E0A01DD20000_build/profile/0100E0A01DD20000/
```

(or `<dossier de --work-dir>/profile/0100E0A01DD20000/` with `--work-dir`). Simply create this folder before the first build, or after a first build, and copy `game.tsv` and `patches.py` into it, replacing the generated ones.

A provisional profile makes two `[RED]` lines « provisional game profile » appear during the build. This is expected.

If standard support for the game is one day merged into nxnative, its profile will be in `dm/games/0100E0A01DD20000/`; the key `picture_fit fill` and the picture patch, which are not part of the proposal made to nxnative, will then have to be carried over there.

## Français

**Profil du jeu 0100E0A01DD20000**

Deux fichiers du profil utilisé pour ce portage :

- `game.tsv` : identité, mémoire, découpe des shaders, `pad_layout full` (disposition 3D de la manette) et `picture_fit fill` (clé ajoutée par le patch 02 ; sans ce patch, `game.py` refuse la clé).
- `patches.py` : le patch du jeu qui donne une image 4:3 sans déformation sur un écran plus haut que 16:9 (trois crochets dans `main` 1.0.0, build ID `505d9b393fb14e661366433c3b7871d6`, capacité `SCREEN_ASPECT`). Détails dans `NOTES.md`, section 3.

Les autres tables du profil (`shader_map.tsv`, `cb_extent.tsv`, `shader_pairs.tsv`, etc.) ne sont pas fournies : la construction les régénère à partir de la copie du jeu.

### Où les poser

Le jeu n'a pas de profil dans `dm/games` de nxnative (commit eed6ffc). `scripts/build_ipa_from_nsp.py` crée alors un profil provisoire dans le dossier de construction, puis le réutilise :

```
<dossier du NSP>/0100E0A01DD20000_build/profile/0100E0A01DD20000/
```

(ou `<dossier de --work-dir>/profile/0100E0A01DD20000/` avec `--work-dir`). Il suffit de créer ce dossier avant la première construction, ou après une première construction, et d'y copier `game.tsv` et `patches.py` en remplaçant ceux qui ont été générés.

Un profil provisoire fait afficher deux lignes `[RED]` « provisional game profile » pendant la construction. C'est attendu.

Si le support standard du jeu est intégré un jour à nxnative, son profil se trouvera dans `dm/games/0100E0A01DD20000/` ; il faudra alors y reporter la clé `picture_fit fill` et le patch d'image, qui ne font pas partie de la proposition faite à nxnative.
