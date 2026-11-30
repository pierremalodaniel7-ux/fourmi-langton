#!/usr/bin/env python3
"""Calcul A (30/11) — DÉVIATEUR PÉRIODIQUE réutilisable (cible R-801) : machine périodique M0 (horloge R-500, porte R-525, porte+pixel R-526)
qui reçoit des vaisseaux tous sur la MÊME ligne d'univers (direction r, même voie, retards multiples de 8), en renvoie à chaque passage
exactement un en r ± 2 (±120°), reste périodique après chaque passage (CYCLE exact fourmi_r + retour exact hx.py), et revient sur
l'orbite de M0 (même place) après k = 3 passages (même virage) ou k = 2 (virages alternés). Confirmation finale : système complet
(M0 + k vaisseaux posés dès t = 0) simulé par hx.py ET fourmi_r (états finaux identiques), reste = orbite de M0, CYCLE de période P0.
Tranches : paires (machine, r) d'indice ≡ TRANCHE (mod NTRANCHES). Usage : TRANCHE=0 NTRANCHES=8 BUDGET=18000 python3 s4_boucle/deviateur.py OUTDIR"""
import os, sys, json, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blib import *
T00 = time.time(); OUT = sys.argv[1]; BUD = float(os.environ.get('BUDGET', 18000)); TR = int(os.environ.get('TRANCHE', 0)); NT = int(os.environ.get('NTRANCHES', 1))
NPH = int(os.environ.get('NPH', 24)); KMAX = int(os.environ.get('KMAX', 6)); NE = int(os.environ.get('NE', 16)); PETIT = os.environ.get('PETIT') == '1'; TESTCONF = os.environ.get('TESTCONF') == '1'
M = machines(); pairs = [(i, r) for i in range(len(M)) for r in range(6)]
pairs = [p for j, p in enumerate(pairs) if j % NT == TR]; random.Random(TR).shuffle(pairs)
if PETIT: pairs = pairs[:2]
st = dict(paires=0, poses=0, un_sortant_120=0, reste_cycle=0, passe2=0, passe3=0, retour_orbite=0, confirmes=0)
found = []
def save(fin=False):
    for f in found: f['ligne'] = f'{f["machine"]} na {f["na"]} P0 {f["P0"]} r {f["r"]} virages {f["virages"]} k {f["k"]} voie {f["voie"]} t0 {f["t0"]} e {f["e"]} P {f["P"]}'
    json.dump(dict(stats=st, trouves=found[:3000]), open(os.path.join(OUT, 'deviateurs.json'), 'w'))
    by = {}
    for f in found: by[f'{f["r"]}->{f["virages"]}'] = by.get(f'{f["r"]}->{f["virages"]}', 0) + 1
    best = sorted(found, key=lambda f: (f['na'], f['P0'], f['k']))[:20]
    L = [f'VERDICT : {"OK" if found else ("RIEN" if fin else "PARTIEL")} — déviateurs confirmés (2 moteurs, retour sur l orbite de M0) : {len(found)} ; tranche {TR}/{NT} ; {time.time()-T00:.0f} s']
    L.append('compteurs : ' + ' '.join(f'{k} {v}' for k, v in st.items()))
    L.append('par virage (r -> virages) : ' + ' '.join(f'{k}:{v}' for k, v in sorted(by.items())))
    for f in best: L.append(f'  {f["machine"]} na {f["na"]} P0 {f["P0"]} r {f["r"]} virages {f["virages"]} k {f["k"]} voie {f["voie"]} t0 {f["t0"]} e {f["e"]} P {f["P"]}')
    open(os.path.join(OUT, 'resume.txt'), 'w').write('\n'.join(L[:50]) + '\n')
TRIED = {}
for rnd in range(6):
  NPHr, NEr, CAP = NPH * 3 ** rnd, NE * 2 ** rnd, 20 * 2 ** rnd
  if time.time() - T00 > BUD: break
  for (i, r) in pairs:
    if time.time() - T00 > BUD: break
    m = M[i]; A0, C0 = parse_sit(m['sit']); P0 = m['P']; c0, R = centre(A0, C0); st['paires'] += rnd == 0
    O = orbit(A0, C0, P0)
    d = ship_dir(r); e_ = rot((1, 0), r); n = R + 24; p1 = (c0[0] - d[0] * n, c0[1] - d[1] * n)
    Tb = 8 * (2 * n + 300) + 2 * P0; Tb += (-Tb) % 8
    # phases de M0
    ph = sorted(set(range(rnd % 7, P0, max(1, P0 // NPHr)))); snap = {}; A = [list(a) for a in A0]; C = dict(C0)
    for t in range(P0):
        if t in ph: snap[t] = ([list(a) for a in A], {k: 1 for k, v in C.items() if v})
        step(A, C)
    lanes = range(-R - 3, R + 4)
    def essai(cands):
        """cands : (A, C, lane, e, Tsim, hist) → passages réussis"""
        sits = []
        for (A, C, k, e, Ts, h) in cands:
            pos = (p1[0] + e_[0] * k - d[0] * e, p1[1] + e_[1] * k - d[1] * e); a, c = ship(r, pos)
            CC = dict(C); CC[c] = 1; sits.append(to_sit(A + [list(a)], CC))
        st['poses'] += len(sits); res = run(sits, 0, dump=True) if False else None
        out = []
        # simulation de longueur variable : regroupe par Ts
        byT = {}
        for j, cd in enumerate(cands): byT.setdefault(cd[4], []).append(j)
        R1 = [None] * len(cands)
        for Ts, js in byT.items():
            rr = run([sits[j] for j in js], Ts, dump=True)
            for j, x in zip(js, rr): R1[j] = x
        ok = []
        for cd, x in zip(cands, R1):
            if not x or not x[1]: continue
            l, (A1, C1) = x; an = parse_ants(l)
            esc = [j for j, q in enumerate(an) if q is not None]
            if len(esc) != 1 or len(an) != len(A1): continue
            q = an[esc[0]]; r2 = ship_dir_of(q[1], q[2], q[0])
            if r2 not in ((r + 2) % 6, (r - 2) % 6): continue
            rem = retire_vaisseaux(A1, C1, esc, c0, R)
            if rem is None: continue
            st['un_sortant_120'] += 1; ok.append((cd, rem, r2))
        if not ok: return []
        rc = run([to_sit(*o[1]) for o in ok], max(60000, 40 * P0))
        good = []
        for (cd, rem, r2), (l, _) in zip(ok, rc):
            P1 = cycle_P(l)
            if P1 and P1 <= 40 * P0 and hx_return(rem[0], rem[1], P1):
                st['reste_cycle'] += 1; good.append((rem, r2, P1, cd))
        return good
    # passe 1, puis passages suivants (profondeur ≤ KMAX) ; retour testé quand (nb +120°) − (nb −120°) ≡ 0 (mod 3) (R-801)
    tried = TRIED.setdefault((i, r), set()); ph1 = [t for t in ph if t not in tried]; tried.update(ph1)
    g1 = essai([(snap[t][0], snap[t][1], k, 0, Tb, None) for t in ph1 for k in lanes])
    def suite(rem, Pk, seq, k, t0, depth):
        if time.time() - T00 > BUD or depth >= KMAX: return
        Ek = sorted(set(range(0, Pk // 8 + 2, max(1, (Pk // 8 + 2) // NEr))))
        g = essai([(rem[0], rem[1], k, e, Tb + 8 * e, None) for e in Ek]); st['passe%d' % min(depth + 1, 3)] += len(g)
        for (rem2, r2, P2, cd2) in g[:CAP]:
            s2 = seq + [(r2, P2, cd2[3])]; vir = [x[0] for x in s2]
            bal = sum(1 if v == (r + 2) % 6 else -1 for v in vir)
            if bal % 3 == 0 and key(*rem2) in O:
                found.append(dict(machine=m['nom'], na=m['na'], P0=P0, r=r, virages=vir, k=len(vir), voie=k, t0=t0, e=[x[2] for x in s2], P=[x[1] for x in s2], sit0=m['sit']))
                st['retour_orbite'] += 1; continue
            suite(rem2, P2, s2, k, t0, depth + 1)
    for (rem1, r21, P1, cd1) in g1[:CAP * 3]:
        t0 = [t for t in ph1 if snap[t][0] is cd1[0]][0]
        if TESTCONF: found.append(dict(machine=m['nom'], na=m['na'], P0=P0, r=r, virages=[r21], k=1, voie=cd1[2], t0=t0, e=[0], P=[P1], sit0=m['sit'])); BUD = 0; break
        suite(rem1, P1, [(r21, P1, 0)], cd1[2], t0, 1)
    save()
# confirmation : système complet dès t = 0, hx.py et fourmi_r
conf = []
for f in found:
    if time.time() - T00 > BUD + 600: break
    m = [x for x in M if x['nom'] == f['machine']][0]; A0, C0 = parse_sit(m['sit']); P0 = m['P']; c0, R = centre(A0, C0)
    r = f['r']; d = ship_dir(r); e_ = rot((1, 0), r); n = R + 24; p1 = (c0[0] - d[0] * n, c0[1] - d[1] * n)
    Tb = 8 * (2 * n + 300) + 2 * P0; Tb += (-Tb) % 8
    A = [list(a) for a in A0]; C = dict(C0)
    for _ in range(f['t0']): step(A, C)
    C = {q: 1 for q, v in C.items() if v}; S = 0; Ts = []
    for e in f['e']:
        T_ = Tb + 8 * e; back = e + S // 8
        a, c = ship(r, (p1[0] + e_[0] * f['voie'] - d[0] * back, p1[1] + e_[1] * f['voie'] - d[1] * back)); A.append(list(a)); C[c] = 1
        S += T_
    s_full = to_sit(A, C); A1 = [list(a) for a in A]; C1 = dict(C)
    for _ in range(S): step(A1, C1)
    C1 = {q: 1 for q, v in C1.items() if v}
    (l, dm), = run([s_full], S, dump=True, ncpu=1)
    same = dm is not None and sorted(map(tuple, dm[0])) == sorted(map(tuple, A1)) and set(dm[1]) == set(C1)
    far = [j for j, a in enumerate(A1) if hd(a[0] - c0[0], a[1] - c0[1]) >= R + 40]
    rem = retire_vaisseaux(A1, C1, far, c0, R) if len(far) == f['k'] else None
    okO = rem is not None and key(*rem) in orbit(A0, C0, P0)
    Pc = cycle_P(run([to_sit(*rem)], max(60000, 40 * P0), ncpu=1)[0][0]) if rem else None
    if TESTCONF: print('TESTCONF', same, okO, Pc, f['P'], len(far), key(*rem) == key(*rem) if rem else None)
    f.update(confirme=bool(same and okO and Pc == P0), deux_moteurs=same, orbite=okO, P_reste=Pc, sit_complet=s_full, T_total=S)
    if f['confirme']: conf.append(f)
st['confirmes'] = len(conf); found[:] = conf; save(fin=True)
print(open(os.path.join(OUT, 'resume.txt')).read())
