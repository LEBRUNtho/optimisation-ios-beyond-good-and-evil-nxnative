# Profil du jeu 0100E0A01DD20000

Deux fichiers du profil utilisé pour ce portage :

- `game.tsv` : identité, mémoire, découpe des shaders, `pad_layout full` (disposition 3D de la manette) et `picture_fit fill` (clé ajoutée par le patch 02 ; sans ce patch, `game.py` refuse la clé).
- `patches.py` : le patch du jeu qui donne une image 4:3 sans déformation sur un écran plus haut que 16:9 (trois crochets dans `main` 1.0.0, build ID `505d9b393fb14e661366433c3b7871d6`, capacité `SCREEN_ASPECT`). Détails dans `NOTES.md`, section 3.

Les autres tables du profil (`shader_map.tsv`, `cb_extent.tsv`, `shader_pairs.tsv`, etc.) ne sont pas fournies : la construction les régénère à partir de la copie du jeu.

## Où les poser

Le jeu n'a pas de profil dans `dm/games` de nxnative (commit eed6ffc). `scripts/build_ipa_from_nsp.py` crée alors un profil provisoire dans le dossier de construction, puis le réutilise :

```
<dossier du NSP>/0100E0A01DD20000_build/profile/0100E0A01DD20000/
```

(ou `<dossier de --work-dir>/profile/0100E0A01DD20000/` avec `--work-dir`). Il suffit de créer ce dossier avant la première construction, ou après une première construction, et d'y copier `game.tsv` et `patches.py` en remplaçant ceux qui ont été générés.

Un profil provisoire fait afficher deux lignes `[RED]` « provisional game profile » pendant la construction. C'est attendu.

Si le support standard du jeu est intégré un jour à nxnative, son profil se trouvera dans `dm/games/0100E0A01DD20000/` ; il faudra alors y reporter la clé `picture_fit fill` et le patch d'image, qui ne font pas partie de la proposition faite à nxnative.
