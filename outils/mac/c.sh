#!/bin/zsh
# c.sh NOM LIGNE... : ajoute des lignes au fichier de pilotage DM_CTL du jeu lancé par lance.sh
W=${BGE_ESSAIS:?dossier de travail}
N=$1; shift; for l in "$@"; do echo "$l" >> $W/ctl$N.txt; done
