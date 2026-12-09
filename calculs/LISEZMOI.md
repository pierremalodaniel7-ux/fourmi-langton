# Calculs longs — sur le PC, jamais sur GitHub

GitHub Actions est INTERDIT pour ces calculs (compte suspendu du 02/12 au 09/12/2026 pour cette raison ;
Actions désactivé sur le dépôt). Ne jamais recréer de fichier dans `.github/workflows/`.

Lancer un calcul :
1. Écrire `calculs/a_lancer/NOM.sh` (bash). Variables : `$OUT` (dossier de résultats), `$NPROC` (cœurs).
   Écrire un RÉSUMÉ court dans `$OUT/resume.txt` (≤ 50 lignes) ; fichiers > 1 Mo hors du dépôt.
2. Pierre-Malo double-clique `LANCER-CALCULS.bat` (dans le dossier du projet sur son PC, via WSL).
   Les scripts pas encore faits tournent ; résultats dans `calculs/resultats/NOM/`, suivi dans `calculs/journal_pc.txt`.
3. Lire ensuite `calculs/resultats/NOM/resume.txt` et `FINI`. Un dossier avec FINI n'est pas relancé : pour relancer, nouveau nom.
