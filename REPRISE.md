# REPRISE — à lire en premier (1 page, mise à jour à la fin de chaque session)

But final : la « fourmi dans la fourmi » en hexa R2L2 = la petite fourmi RL sur le tore 2×2 (8 bits),
calculée pas après pas par des vaisseaux R2L2, affichée sur l'écran 2×2, et qui tourne seule.
Acquis (dans main) : portes, fusion R-403, additionneurs, mémoire, horloges, pixel qui clignote (R-502),
pas complet réutilisable (R-616/617), écran 2×2 et 4×4 (R-707, R-711), écran branché sur 1 pas (R-715).

But précisé 30/11 (Pierre-Malo) : la fourmi RL du tore 2×2 calculée par le bloc « 1 pas » R2L2 (R-617), affichée à l'écran 2×2,
qui tourne SEULE POUR TOUJOURS (machine entière = CYCLE exact). Pas de canon (T0) ⇒ tous les vaisseaux, bits ET constants, recyclés.
Version « étalée » : composants séparés et lisibles. Virages permis (R-801) : 0° ou ±120° seulement, ±120° demande 3 passages (ou 2 alternés).

| # | Objectif ouvert | Où ça en est | Prochaine action |
|---|---|---|---|
| A | Déviateur ±120° réutilisable | calcul `deviateur` lancé 30/11 ~22 h UTC, 8 tranches (R-802) | lire `calculs/resultats/deviateur/resume.txt` (TABLEAU.md) |
| B | Boucle à 1 bit (passager qui fait le tour) | calcul `boucle1bit` lancé 30/11, 8 tranches (R-802) | lire `calculs/resultats/boucle1bit/resume.txt` ; si 0 : passager = paire de vaisseaux |
| C | Fiche du bloc « 1 pas » | FAIT (R-800, ordinateur/interface_pas.json) : 65 entrées (48 paires, 17 impaires), 8 sorties toutes r = 0, 52 constants/pas | — |
| D | Recycleur de constants | après A + C : ramener les ~80 vaisseaux sortants vers les 52 constants + 65 littéraux | concevoir avec les déviateurs trouvés |
| E | Assemblage étalé | après A, B, D | — |
| — | chain8 (8 bits enchaînés) | EN PAUSE 30/11 (un seul bloc rebouclé suffit) | ne pas y toucher |

Acquis récents : porte qui lit un bit (R-525), porte + pixel (R-526, 597 machines), 2 pas à l'écran (R-723).

Calculs longs : `calculs/LISEZMOI.md` (GitHub Actions). Journal : `journal.md` (grep « R-6 », « R-5 », « R-7 »).

Inventaire 28/11 (préparation, rien d'autre lancé) — utilité / coût d'écriture :
- LANCÉS : porte X0/X1 (obj. 3, utile, script = t2_sym2.py BIT=both) ; diviseur par 4 en cascade (R-522 + 2e couche, BASE=, cherche P = 2 016).
- À FINIR : copie + routage 8 bits (chainN.py 'pos' / '7', descente sur $NPROC graines) : options à revoir (FDT trop grand ? garder REAL=1).
- ÉCARTÉ : compteur R-507 sur l'écran R-707 : les horloges n'émettent aucun vaisseau (R-521/522), rien pour piloter le démux ; R-507 a déjà ses 2 pixels.
- Base : calcul.yml installe numpy/matplotlib/pillow et met une croix rouge si un FINI a code ≠ 0 (après enregistrement).
- Outils : calculs/run_t2.py + commun_t2.sh (régénère data/t2) ; outils_r.lot utilise $NPROC.
