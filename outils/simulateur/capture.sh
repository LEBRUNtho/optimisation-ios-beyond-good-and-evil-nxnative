#!/bin/zsh
# capture.sh <udid du simulateur> <DuoHarness.app construit> <dossier de sortie> <nom> <taille 0|1|2> <dossier des images fixes> <image...>
# Installe le banc dm/ios/tests/duo-bge (patch 05) dans un simulateur, force la disposition 3D, puis pour chaque <image> lance le banc
# avec l'image fixe <image>169.png (16:9) et <image>43.png (4:3) en fond, le journal de géométrie de la manette et la taille de touches
# demandée, et enregistre une capture d'écran et le journal dans <dossier de sortie>.
# Variables facultatives : ECRAN=internal|external (écran du simulateur iPhone Duo à capturer), ROTATION=landscape|portrait.
# Les images fixes ne sont pas fournies (images du jeu) : les faire depuis sa propre copie, par exemple avec la commande « shot » de DM_CTL
# sur l'hôte Mac, une fois en 16:9 et une fois avec DM_SCREEN_ASPECT=1.3333.
# Sur iPad, le paysage n'est accepté qu'avec une copie de l'app faite par dm/ios/tests/duo-bge/ipad-landscape-copy.sh.
# Piège : simctl io screenshot peut bloquer en écrivant sur un disque externe ; la capture passe par un fichier temporaire.
set -u
U=$1; APP=$2; OUT=$3; N=$4; Z=$5; IMG=$6; shift 6
ID=org.nxnative.DuoHarness
mkdir -p "$OUT"; T=$(mktemp -d "${TMPDIR:-/tmp}/capture-banc.XXXXXX")
timeout 120 xcrun simctl install "$U" "$APP" || exit 1
xcrun simctl spawn "$U" defaults write $ID DmPadLayout -int 1
PL="$(xcrun simctl get_app_container "$U" $ID data)/Library/Preferences/$ID.plist"   # l'app lit le plist de son conteneur (un ancien choix Tap y l'emporte sur la ligne précédente)
[ -f "$PL" ] && plutil -replace DmPadLayout -integer 1 "$PL"
DA=(); [ -n "${ECRAN:-}" ] && DA=(--display=$ECRAN)
for P in "$@"; do
  xcrun simctl terminate "$U" $ID 2>/dev/null
  env ${ROTATION:+SIMCTL_CHILD_DM_ROTATION=$ROTATION} SIMCTL_CHILD_DM_KEEP_TOUCH_PAD=1 SIMCTL_CHILD_DM_PAD_GEOMETRY_LOG=1 \
    SIMCTL_CHILD_DUO_HARNESS_PICTURE="$IMG/${P}169.png" SIMCTL_CHILD_DUO_HARNESS_PICTURE_TALL="$IMG/${P}43.png" \
    SIMCTL_CHILD_DUO_HARNESS_RESET_PAD=1 SIMCTL_CHILD_DUO_HARNESS_PAD_SIZE=$Z SIMCTL_CHILD_DUO_HARNESS_PAD_DELAY=2 \
    timeout 16 xcrun simctl launch --console "$U" $ID > "$OUT/log_${N}_taille${Z}_$P.txt" 2>&1 &
  sleep 10
  timeout 60 xcrun simctl io "$U" screenshot --type=png $DA "$T/c.png" >/dev/null && cp "$T/c.png" "$OUT/capture_${N}_taille${Z}_$P.png"
  wait
done
xcrun simctl terminate "$U" $ID 2>/dev/null
rm -rf "$T"
echo ok
