#!/usr/bin/env python3
"""Rassemble les artifacts r-NOM-T (dans le dossier donné) vers calculs/resultats/NOM/.
1 tranche : copie telle quelle. N tranches : tranche_T/, puis fusion (NOM.sh appelé avec TRANCHE=fusion
s'il le gère, sinon resume.txt global = 1re ligne de chaque tranche), FINI global."""
import os, sys, re, glob, shutil, subprocess, datetime
src, noms = sys.argv[1], sys.argv[2].split()
now = datetime.datetime.now(datetime.timezone.utc)
for nn in noms:
    n, nt = nn.rsplit(':', 1); nt = int(nt); out = f'calculs/resultats/{n}'
    os.makedirs(out, exist_ok=True)
    la = dict(re.findall(r'(\w+)=(\S+)', open(f'{out}/LANCE').read())) if os.path.exists(f'{out}/LANCE') else {}
    codes, durs, manq = [], [], []
    for t in range(nt):
        a = f'{src}/r-{n}-{t}'
        if not os.path.isdir(a):
            manq.append(t); codes.append(99); continue
        dst = out if nt == 1 else f'{out}/tranche_{t}'
        shutil.copytree(a, dst, dirs_exist_ok=True)
        fp = f'{dst}/FINI' if nt == 1 else f'{dst}/FINI_TRANCHE'
        if nt > 1 and os.path.exists(f'{dst}/FINI'): os.replace(f'{dst}/FINI', fp)
        f = dict(re.findall(r'(\w+)=(\S+)', open(fp).read())) if os.path.exists(fp) else {}
        codes.append(int(f.get('code', 99))); durs.append(int(f.get('duree_s', 0)))
    if nt == 1:
        if manq: open(f'{out}/FINI', 'w').write(f"code=99 duree_s=0 fin={now:%Y-%m-%dT%H:%M:%SZ} (artifact manquant)\n")
        continue
    txt = open(f'calculs/a_lancer/{n}.sh').read()
    r = subprocess.CompletedProcess([], 1, '', 'pas de fusion dans le script\n')
    if re.search(r'TRANCHE.{0,20}fusion', txt):
      env = dict(os.environ, OUT=out, TRANCHE='fusion', NTRANCHES=str(nt), NPROC=str(os.cpu_count()))
      r = subprocess.run(['bash', f'calculs/a_lancer/{n}.sh'], env=env, capture_output=True, text=True, timeout=1200)
    open(f'{out}/fusion.txt', 'w').write((r.stdout + r.stderr)[-20000:])
    if not os.path.exists(f'{out}/resume.txt') or r.returncode != 0:
        L = [f'RÉSUMÉ GLOBAL {n} : {nt} tranches, codes {codes}' + (f', manquantes {manq}' if manq else '')]
        for t in range(nt):
            try: L.append(f'tranche {t} : ' + open(f'{out}/tranche_{t}/resume.txt').readline().strip())
            except OSError: L.append(f'tranche {t} : (pas de resume.txt)')
        open(f'{out}/resume.txt', 'w').write('\n'.join(L[:50]) + '\n')
    else:  # tronquer à 50 lignes
        L = open(f'{out}/resume.txt').read().splitlines()[:50]
        open(f'{out}/resume.txt', 'w').write('\n'.join(L) + '\n')
    d0 = la.get('debut'); tot = max(durs or [0])
    if d0:
        tot = int((now - datetime.datetime.strptime(d0, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=datetime.timezone.utc)).total_seconds())
    code = max(codes)
    open(f'{out}/FINI', 'w').write(f"code={code} duree_s={tot} fin={now:%Y-%m-%dT%H:%M:%SZ} tranches={nt} max_tranche_s={max(durs or [0])}\n")
