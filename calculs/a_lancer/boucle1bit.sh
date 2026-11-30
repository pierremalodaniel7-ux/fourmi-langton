#!/bin/bash
# TRANCHES=8
# Calcul B (30/11) : BOUCLE À 1 BIT, passager qui fait le tour d'une machine périodique (R-500/R-525/R-526).
# Tranche = $TRANCHE (0..7), ≤ 5 h 15 ; TRANCHE=fusion : résumé global. Code : recherche/regles/s4_boucle/boucle1bit.py
set -u
R=$(cd "$(dirname "$0")/../.." && pwd); OUT=$(cd "$OUT" && pwd); cd "$R/recherche/regles"; export NPROC=${NPROC:-2}
if [ "${TRANCHE:-0}" = fusion ]; then python3 s4_boucle/fusion.py "$OUT" boucles.json "boucles à 1 bit (M et M+passager CYCLE, 2 moteurs, passager qui voyage et revient)" T; exit 0; fi
[ -x fourmi_r ] || gcc -O2 -w -o fourmi_r fourmi_r.c
echo "VERDICT : PARTIEL — démarrage tranche ${TRANCHE:-0}" > "$OUT/resume.txt"
B=18300; [ "${PETIT:-0}" = 1 ] && B=60
BUDGET=$B python3 s4_boucle/boucle1bit.py "$OUT"
