#!/bin/bash
# Objectif 3 (30/11), suite de R-525 : sortie des portes X0/X1 (12 fourmis) branchée sur le pixel qui clignote (R-502) ;
# gardé : X0+pixel et X1+pixel CYCLE exact (fourmi_r) + tour hx exact, pixel différent selon le bit. 20 meilleures en JSON. ≤ 5 h 15.
set -u
R=$(cd "$(dirname "$0")/../.." && pwd); OUT=$(cd "$OUT" && pwd); cd "$R/recherche/regles"; export NPROC=${NPROC:-2}
[ -x fourmi_r ] || gcc -O2 -w -o fourmi_r fourmi_r.c
python3 -c "import numpy" 2>/dev/null || pip install --user -q numpy || true
echo "VERDICT : PARTIEL — démarrage" > "$OUT/resume.txt"
B=18600; [ "${PETIT:-0}" = 1 ] && B=420
BUDGET=$B python3 s2_horloge/porte_pixel.py "$OUT" "$R/calculs/resultats/t2_porte_verif/portes_top20.json"
