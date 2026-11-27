#!/bin/zsh
# act.sh NOM CAPTURE ATTENTE_S ACTION... : envoie les actions DM_CTL au jeu lancé par lance.sh (0,6 s entre deux), attend, puis fait une
# capture $BGE_ESSAIS/shotsNOM/CAPTURE.png et sa vignette .jpg. Actions : A~0.2 (appui de 0,2 s), A~1.5 (appui long), LUp~0.4 (stick gauche), Plus~0.2…
W=${BGE_ESSAIS:?dossier de travail}
N=$1; S=$2; D=$3; shift 3
for a in "$@"; do echo "$a" >> $W/ctl$N.txt; perl -e 'select undef,undef,undef,0.6'; done
perl -e "select undef,undef,undef,$D"
echo "shot $W/shots$N/$S.png" >> $W/ctl$N.txt
date "+%H:%M:%S shot $S" >> $W/temps$N.txt
i=0; until [ -f $W/shots$N/$S.png ] || [ $i -ge 30 ]; do perl -e 'select undef,undef,undef,0.5'; i=$((i+1)); done
perl -e 'select undef,undef,undef,0.5'
sips -Z 800 $W/shots$N/$S.png --out $W/shots$N/$S.jpg -s format jpeg >/dev/null 2>&1 && echo "ok $S"
