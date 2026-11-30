#!/usr/bin/env python3
"""Calcul B (30/11) — BOUCLE À 1 BIT : machine périodique M (horloge R-500, porte R-525, porte+pixel R-526) + un vaisseau « passager » V posé
dedans (phase t0 de M, place et direction au hasard). Gardé si : M seule CYCLE (P0) ; M + V CYCLE exact (fourmi_r, période P1) et retour exact
hx.py après P1 (2 moteurs) ; le passager VOYAGE (s'éloigne d'au moins max(10, R/2) de son départ, ≥ 100 places distinctes) et repasse au même
point, même cap, après T pas (T = 1er retour de sa fourmi ; T = P1 si toute la machine revient avec lui). Bonus noté : le passager sort de la
boîte de M (point où il pourrait être lu). Bit = passager présent (M+V) ou absent (M) : 2 machines périodiques.
Générateurs : 40 % au hasard dans la boîte, 60 % « ailier » (même cap qu'une fourmi de M, voie ±4, ±16 crans).
Tranches : TRANCHE < NTRANCHES/2 → horloges (6 fourmis), sinon portes et portes+pixel (12, 14) ; graine = TRANCHE.
Usage : TRANCHE=0 NTRANCHES=8 BUDGET=18000 python3 s4_boucle/boucle1bit.py OUTDIR"""
import os, sys, json, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blib import *
T00 = time.time(); OUT = sys.argv[1]; BUD = float(os.environ.get('BUDGET', 18000)); TR = int(os.environ.get('TRANCHE', 0)); NT = int(os.environ.get('NTRANCHES', 1))
NB = int(os.environ.get('NB', 1500)); PMUL = int(os.environ.get('PMUL', 12))
M = machines(); M = [m for m in M if (m['na'] == 6) == (TR < max(1, NT // 2))] if NT > 1 else M
rnd = random.Random(TR); st = dict(poses=0, cycle=0, deux_moteurs=0, voyage=0, retour_meme_point=0); found = []; seen = set()
def save(fin=False):
    json.dump(dict(stats=st, trouves=found[:3000]), open(os.path.join(OUT, 'boucles.json'), 'w'))
    best = sorted(found, key=lambda f: (f['na'], f['T'], f['P1']))[:20]
    L = [f'VERDICT : {"OK" if found else ("RIEN" if fin else "PARTIEL")} — boucles à 1 bit (M et M+passager CYCLE, 2 moteurs, passager qui voyage et revient) : {len(found)} ; tranche {TR}/{NT} ; {time.time()-T00:.0f} s']
    L.append('compteurs : ' + ' '.join(f'{k} {v}' for k, v in st.items()))
    L += ['  ' + f['ligne'] for f in best]
    open(os.path.join(OUT, 'resume.txt'), 'w').write('\n'.join(L[:50]) + '\n')
tour = 0
while time.time() - T00 < BUD and M:
    tour += 1
    for m in rnd.sample(M, len(M)):
        if time.time() - T00 > BUD: break
        A0, C0 = parse_sit(m['sit']); P0 = m['P']; c0, R = centre(A0, C0)
        if P0 * PMUL > 400000: continue
        T0s = sorted(rnd.sample(range(P0), min(P0, 40))); snap = {}; A = [list(a) for a in A0]; C = dict(C0)
        for t in range(P0):
            if t in T0s: snap[t] = ([list(a) for a in A], {k: 1 for k, v in C.items() if v})
            step(A, C)
        cand = []
        for _ in range(NB):
            t0 = rnd.choice(T0s); A, C = snap[t0]; r = rnd.randrange(6)
            p = (c0[0] + rnd.randint(-R // 2 - 4, R // 2 + 4), c0[1] + rnd.randint(-R // 2 - 4, R // 2 + 4))
            if rnd.random() < 0.6:   # « ailier » : copie d'une fourmi de M (même cap ⇒ même direction), décalée de voie et de quelques crans
                q = rnd.choice(A); r = next((rr for rr in range(6) if ship(rr)[0][2] == q[2]), r); dd = ship_dir(r); ee = rot((1, 0), r)
                kk, dl = rnd.randint(-4, 4), rnd.randint(-16, 16); p = (q[0] + ee[0] * kk + dd[0] * dl, q[1] + ee[1] * kk + dd[1] * dl)
            a, c = ship(r, p); occ = {(q[0], q[1]) for q in A}
            if any(hd(p[0] - q[0], p[1] - q[1]) < 4 for q in occ) or any(hd(c[0] - x, c[1] - y) <= 2 for (x, y) in C): continue
            CC = dict(C); CC[c] = 1; cand.append((t0, r, p, A + [list(a)], CC))
        st['poses'] += len(cand)
        rr = run([to_sit(x[3], x[4]) for x in cand], PMUL * P0 + 2000)
        for x, (l, _) in zip(cand, rr):
            P1 = cycle_P(l)
            if not P1: continue
            st['cycle'] += 1; A1, C1 = x[3], x[4]
            if not hx_return(A1, C1, P1): continue
            st['deux_moteurs'] += 1
            # trajet du passager (dernière fourmi) sur une période
            A = [list(a) for a in A1]; C = dict(C1); s0 = tuple(A[-1]); pos = set(); dmax = 0; Tret = None; sortie = False
            x0, x1, y0, y1 = box(*parse_sit(m['sit']))
            for t in range(1, P1 + 1):
                step(A, C); q = A[-1]; pos.add((q[0], q[1])); dmax = max(dmax, hd(q[0] - s0[0], q[1] - s0[1]))
                if not (x0 <= q[0] <= x1 and y0 <= q[1] <= y1): sortie = True
                if Tret is None and tuple(q) == s0 and dmax >= max(10, R // 2): Tret = t
            if dmax < max(10, R // 2) or len(pos) < 100: continue
            st['voyage'] += 1
            if Tret is None: continue
            st['retour_meme_point'] += 1
            k = (m['nom'], P1, Tret, len(pos))
            if k in seen: continue
            seen.add(k)
            found.append(dict(machine=m['nom'], na=m['na'] + 1, P0=P0, P1=P1, T=Tret, t0=x[0], r=x[1], pos=list(x[2]), dmax=dmax, places=len(pos), lisible_hors_boite=sortie,
                              sit=to_sit(A1, C1), ligne=f'{m["nom"]} fourmis {m["na"]}+1 P0 {P0} P1 {P1} T_passager {Tret} r {x[1]} t0 {x[0]} trajet {dmax} places {len(pos)} hors_boite {sortie}'))
        save()
save(fin=True); print(open(os.path.join(OUT, 'resume.txt')).read())
