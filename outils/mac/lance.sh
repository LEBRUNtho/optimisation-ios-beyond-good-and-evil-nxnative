#!/bin/zsh
# lance.sh NOM DOSSIER_SAUVEGARDE SECONDES [VAR=valeur ...] : lance le jeu dans l'hôte Mac de nxnative, sans fenêtre ni son, piloté par
# le fichier $BGE_ESSAIS/ctlNOM.txt (DM_CTL : chaque ligne ajoutée est exécutée, voir act.sh et c.sh), journal dans $BGE_ESSAIS/journalNOM.log.
# BGE_BUILD : le dossier de construction de build_ipa_from_nsp.py (<dossier du NSP>/0100E0A01DD20000_build) ; BGE_ESSAIS : un dossier de travail.
# Exemples de VAR : DM_SCREEN_ASPECT=1.3333 (image 4:3), DM_OPMODE=0 (mode portable), DM_ROMFS_OVERLAY=<dossier> (remplacer un fichier de la RomFS).
N=$1; S=$2; SEC=$3; shift 3
B=${BGE_BUILD:?dossier de construction}; W=${BGE_ESSAIS:?dossier de travail}
CTL=$W/ctl$N.txt; : > $CTL
mkdir -p $W/shots$N
cd $B/run
env "$@" DM_CTL=$CTL DM_ROOT=$B DM_ROMFS=$B/extract/v0/RomFS.img DM_SAVE=$S DM_TEMP=$B/run/temp DM_MSL_DIR=$B/shader/cache DM_FONT_DIR=$B/font DM_OBSOLETE=$B/obsolete DM_NVN_SHMAP=$B/profile/0100E0A01DD20000/shader_map.tsv DM_LANG=fr timeout $SEC $B/tools/dmhost $B/patched_v0 > $W/journal$N.log 2>&1 &
PID=$!
echo "$PID" > $W/pid$N.txt
wait $PID; echo "exit=$?" >> $W/journal$N.log
