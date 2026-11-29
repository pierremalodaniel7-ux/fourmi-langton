#!/bin/bash
# Objectif 3 (29/11) : vérifier les portes X0/X1 de R-523 (CYCLE fourmi_r + tour hx exact par bit, différence X0/X1),
# garder les 20 plus simples (portes_top20.json, par paire de périodes), puis élargir (décalages ±3, retards ±12, retraits) jusqu'à 5 h 15.
# Les JSON de t2_porte_x0x1 étaient tronqués à 300 hits : les candidats sont régénérés (t2_sym2.py, ≈ 5 min) dans data/.
source "$(dirname "$0")/../commun_t2.sh"
python3 -c "import numpy" 2>/dev/null || pip install --user -q numpy || true
D=../../data/t2; mkdir -p $D
echo "VERDICT : PARTIEL — régénération des candidats" > "$OUT/resume.txt"
if [ "${PETIT:-0}" = 1 ]; then
  BIT=both OUTJ=$D/pv_0.json NJMAX=600 python3 s2_horloge/t2_sym2.py 520 retard 20 | tail -3
else
  BIT=both OUTJ=$D/pv_0.json python3 s2_horloge/t2_sym2.py 1200 exact 30 | tail -3
  BIT=both OUTJ=$D/pv_1.json python3 s2_horloge/t2_sym2.py 900 retard 300 | tail -3
fi
B=$(( BUDGET - ($(date +%s) - T0) - 300 )); [ "${PETIT:-0}" = 1 ] && B=60
BUDGET=$B python3 s2_horloge/porte_verif.py "$OUT" $D/pv_0.json $D/pv_1.json
