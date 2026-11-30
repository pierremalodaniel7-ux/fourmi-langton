#!/usr/bin/env python3
"""Fusion des tranches (calculs A et B, 30/11) : OUT/tranche_*/FICHIER.json {stats, trouves[ligne, na, ...]} → OUT/resume.txt global (≤ 50 lignes)
et OUT/FICHIER.json (tous les trouvés, ≤ 3 000). Usage : python3 fusion.py OUT FICHIER.json TITRE CLÉ_VIRAGE"""
import sys, json, glob, os, collections
OUT, F, TITRE = sys.argv[1], sys.argv[2], sys.argv[3]; KV = sys.argv[4] if len(sys.argv) > 4 else None
st = collections.Counter(); tr = []; nt = 0
for p in sorted(glob.glob(os.path.join(OUT, 'tranche_*', F))):
    d = json.load(open(p)); nt += 1; st.update(d['stats']); tr += d['trouves']
seen = set(); U = []
for f in sorted(tr, key=lambda f: (f.get('na', 99), f.get('P0', 0), f.get('k', 0), f.get('T', 0))):
    if f['ligne'] not in seen: seen.add(f['ligne']); U.append(f)
json.dump(dict(stats=dict(st), trouves=U[:3000]), open(os.path.join(OUT, F), 'w'))
L = [f'VERDICT : {"OK" if U else "RIEN"} — {TITRE} : {len(U)} ({nt} tranches lues)']
L.append('compteurs : ' + ' '.join(f'{k} {v}' for k, v in st.items()))
if KV:
    by = collections.Counter(str(f.get(KV)) for f in U); L.append(f'par {KV} : ' + ' ; '.join(f'{k} : {v}' for k, v in sorted(by.items())))
L.append('les 20 plus simples (moins de fourmis) :')
L += ['  ' + f['ligne'] for f in U[:20]]
open(os.path.join(OUT, 'resume.txt'), 'w').write('\n'.join(L[:50]) + '\n'); print('\n'.join(L[:8]))
