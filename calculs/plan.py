#!/usr/bin/env python3
"""Plan des calculs : scripts de calculs/a_lancer/ ni lancés (LANCE) ni finis (FINI).
En-tête facultatif « # TRANCHES=N » → N jobs en parallèle. Écrit matrix=… et n=… pour GitHub,
et pose calculs/resultats/NOM/LANCE (date, tranches, run)."""
import os, re, json, glob, datetime
inc, noms = [], []
for f in sorted(glob.glob('calculs/a_lancer/*.sh')):
    n = os.path.basename(f)[:-3]; out = f'calculs/resultats/{n}'
    if os.path.exists(f'{out}/FINI') or os.path.exists(f'{out}/LANCE'):
        continue
    nt = 1
    for l in open(f).readlines()[:10]:
        m = re.match(r'\s*#\s*TRANCHES\s*=\s*(\d+)', l)
        if m: nt = max(1, min(32, int(m.group(1))))
    os.makedirs(out, exist_ok=True)
    now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    open(f'{out}/LANCE', 'w').write(f"debut={now} tranches={nt} run={os.environ.get('GITHUB_RUN_ID','?')}\n")
    noms.append(f'{n}:{nt}')
    inc += [{'nom': n, 'tranche': t, 'ntranches': nt} for t in range(nt)]
print('à lancer :', ' '.join(noms) or 'rien')
g = os.environ.get('GITHUB_OUTPUT')
if g:
    with open(g, 'a') as o:
        o.write('matrix=' + json.dumps({'include': inc}) + '\n')
        o.write(f'n={len(inc)}\n')
        o.write('noms=' + ' '.join(noms) + '\n')
