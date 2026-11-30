# REPRISE — à lire en premier (1 page, mise à jour à la fin de chaque session)

But final : la « fourmi dans la fourmi » en hexa R2L2 = la petite fourmi RL sur le tore 2×2 (8 bits),
calculée pas après pas par des vaisseaux R2L2, affichée sur l'écran 2×2, et qui tourne seule.
Acquis (dans main) : portes, fusion R-403, additionneurs, mémoire, horloges, pixel qui clignote (R-502),
pas complet réutilisable (R-616/617), écran 2×2 et 4×4 (R-707, R-711), écran branché sur 1 pas (R-715).

| # | Objectif ouvert | Branche | Où ça en est | Prochaine action |
|---|---|---|---|---|
| 1 | Enchaîner N pas, taille linéaire (8 bits) | claude/t1-deux-pas | greffe = ×4 par pas (R-621) ; copie + routage linéaire pour h0 seul (R-622/623) ; h1'' 2 pas VÉRIFIÉ 256/256 (C) + 16/16 hx (R-624, 28/11) | chain8 (claude/calc-30-11-b, pas de calcul lancé) : chain8.py écrit (h1 = h1_tree2 R-616 ajouté à chainN, départs H et aléa + recuit) ; bug corrigé dans chainN.assign_ok (liste de 19! permutations → mémoire saturée). BLOQUE : une évaluation à 8 bits, N = 2 usages, coûte ≈ 70 s (routes) et avec KR/MAXSOL réduits les routes manquent (score 10^6). RESTE : accélérer route() (cache par géométrie relative ou numpy), puis test PETIT et calculs/a_lancer/chain8.sh |
| 2 | Deux pas de suite à l'écran | claude/fusion-29-11 | FAIT : R-723 VÉRIFIÉ, 2 pas à l'écran, 256/256 justes et propres (hx + C), 29/11 | — |
| 3 | Un calcul dans une machine qui tourne seule | claude/lecture-30-11 | porte qui lit un bit VÉRIFIÉE (R-525) : 91 028 portes X0/X1, périodes ≠, 12 fourmis min | brancher la sortie d'une porte (période X0 ≠ X1) sur une 2e porte / un pixel : la machine change d'état selon le bit |
| 4 | Reboucler le pas (fourmi dans fourmi qui tourne) | — | dépend de 1, 2, 3 | version A : constants qui arrivent de loin en file |

Calculs longs : `calculs/LISEZMOI.md` (GitHub Actions). Journal : `journal.md` (grep « R-6 », « R-5 », « R-7 »).

Inventaire 28/11 (préparation, rien d'autre lancé) — utilité / coût d'écriture :
- LANCÉS : porte X0/X1 (obj. 3, utile, script = t2_sym2.py BIT=both) ; diviseur par 4 en cascade (R-522 + 2e couche, BASE=, cherche P = 2 016).
- À FINIR : copie + routage 8 bits (chainN.py 'pos' / '7', descente sur $NPROC graines) : options à revoir (FDT trop grand ? garder REAL=1).
- ÉCARTÉ : compteur R-507 sur l'écran R-707 : les horloges n'émettent aucun vaisseau (R-521/522), rien pour piloter le démux ; R-507 a déjà ses 2 pixels.
- Base : calcul.yml installe numpy/matplotlib/pillow et met une croix rouge si un FINI a code ≠ 0 (après enregistrement).
- Outils : calculs/run_t2.py + commun_t2.sh (régénère data/t2) ; outils_r.lot utilise $NPROC.
