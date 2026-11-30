#!/usr/bin/env python3
"""Fiche du bloc « 1 pas » R2L2 (R-617) : entrées (littéraux des 8 bits), constants (puissances), sorties (8 bits).
Écrit ordinateur/interface_pas.json. Lit seulement les paramètres de R-617 (step_reuse.py) ; simule 256 cas avec le moteur C
existant (run_c de s3lib) pour compter les vaisseaux restants. Usage : python3 ordinateur/interface_pas.py"""
import os, sys, json, collections
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'recherche', 'regles', 's3_pas'); sys.path.insert(0, H); os.chdir(H)
from step import Step, load_params
from s3lib import transwl, at, run_c, decode
from modules import VARS
P = load_params(); P['h1'] = json.load(open('h1R_param_OK.json'))
off = {'h0': (0, 0), 'x': (-3799, 3325), 'y': (-4967, -1821), 'c00': (-4069, 2117), 'c10': (1364, 1737), 'c01': (4675, 219),
       'c11': (-2561, -4463), 'h1': (3116, 4523)}
S = Step(P, off)
Q = {0: 2, 1: 2, 2: 1, 3: 1, 4: 0, 5: 0}              # invariant I2 de R-331
ent, cst, sor = [], [], []
for nm in S.names:
    L = S.L[nm]; tg = {g[5]: g[2] for g in L.gates}   # instant de passage à la porte
    for pn, kind, w in L.ships:
        W = transwl(w, off[nm]); r, gx, gy, ph = W
        d = dict(module=nm, nom=pn, r=r, germe_t0=[gx, gy], phase_t0=ph)
        if kind == 'lit':
            v = pn.split('@')[0]; d.update(bit=v.lstrip('~'), negation=v.startswith('~'), t_porte=tg.get(pn))
            ent.append(d)
        elif w == L.out:
            r2, x2, y2, p2 = at(W, L.tmax); d.update(t_sortie=L.tmax, germe_t_sortie=[x2, y2], phase_t_sortie=p2); sor.append(d)
        else: cst.append(d)
# vaisseaux restants après un pas (moteur C), par cas
envs = S.cases(); T = S.tmax + 1200; R = run_c([S.sit(e) for e in envs], T)
rest = collections.Counter(); kons = []
outs = {tuple(transwl(S.L[nm].out, off[nm])) for nm in S.names}
for e, (a, c) in zip(envs, R):
    dd = decode(a, c, T)
    if dd is None: rest['sale'] += 1; continue
    nin = sum(1 for w in S.present(e) if tuple(w) not in outs) ; nout_bits = sum(1 for w in dd if tuple(w) in outs)
    kons.append((len(S.present(e)), len(dd), nout_bits)); rest.update(f'sortant_r{w[0]}' for w in dd if tuple(w) not in outs)
n_in_min = min(k[0] for k in kons); n_in_max = max(k[0] for k in kons)
res = dict(source='R-617 (recherche/regles/s3_pas/step_reuse.py, h1R_param_OK.json)', T_pas=T, delta_reutilisation=384744,
    convention='ligne d univers (r, gx, gy, ph) à t=0 : germe ship(r,(gx,gy)) de hx.py avancé de ph pas ; vitesse 1 cran / 8 pas',
    n_entrees_litteraux=len(ent), litteraux_par_bit={v: sum(1 for d in ent if d['bit'] == v) for v in VARS},
    directions_entrees=dict(collections.Counter(d['r'] for d in ent)), directions_constants=dict(collections.Counter(d['r'] for d in cst)),
    directions_sorties={d['module']: d['r'] for d in sor}, n_constants=len(cst),
    vaisseaux_poses_min_max=[n_in_min, n_in_max], vaisseaux_apres_pas_min_max=[min(k[1] for k in kons), max(k[1] for k in kons)],
    cas_sales=rest['sale'], sortants_hors_bits_par_direction_moyenne={k: round(v/256, 2) for k, v in sorted(rest.items()) if k != 'sale'},
    bilan='chaque pas consomme les 44 constants + 8 puissances de sortie (52, toujours posés) + les littéraux vrais ; tout ressort en vaisseaux libres (nombre conservé, T0) : bits à 1 sur les 8 lignes de sortie, le reste part en débris rectilignes', entrees=ent, constants=cst, sorties=sor)
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'interface_pas.json'), 'w'), ensure_ascii=False, indent=0)
for k in ('n_entrees_litteraux', 'litteraux_par_bit', 'directions_entrees', 'directions_constants', 'directions_sorties', 'n_constants',
          'vaisseaux_poses_min_max', 'vaisseaux_apres_pas_min_max', 'cas_sales', 'sortants_hors_bits_par_direction_moyenne'): print(k, res[k])
