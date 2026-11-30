#!/bin/bash
# TRANCHES=8
# Calcul A (30/11) : DÉVIATEUR PÉRIODIQUE (R-801 : ±120°, k = 3 même virage ou k = 2 alternés), machines R-500/R-525/R-526.
# Tranche = $TRANCHE (0..7), ≤ 5 h 15 ; TRANCHE=fusion : résumé global. Code : recherche/regles/s4_boucle/deviateur.py
set -u
R=$(cd "$(dirname "$0")/../.." && pwd); OUT=$(cd "$OUT" && pwd); cd "$R/recherche/regles"; export NPROC=${NPROC:-2}
if [ "${TRANCHE:-0}" = fusion ]; then python3 s4_boucle/fusion.py "$OUT" deviateurs.json "déviateurs ±120° réutilisables (retour sur l'orbite de M0 après k passages, 2 moteurs)" virages; exit 0; fi
[ -x fourmi_r ] || gcc -O2 -w -o fourmi_r fourmi_r.c
echo "VERDICT : PARTIEL — démarrage tranche ${TRANCHE:-0}" > "$OUT/resume.txt"
B=18300; [ "${PETIT:-0}" = 1 ] && B=60
BUDGET=$B python3 s4_boucle/deviateur.py "$OUT"
