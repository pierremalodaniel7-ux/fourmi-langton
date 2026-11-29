"""Objectif 3 (29/11) — vérification des portes X0/X1 de t2_sym2.py BIT=both (R-523), puis recherche de portes plus simples.
Entrée : JSON des CYCLE de t2_sym2.py (liste de hits {pose, bit obj|obj1, P, sit, P0, Pm, t, ...}).
Pour chaque pose où X0 et X1 sont CYCLE de périodes différentes :
  1. CYCLE exact refait avec fourmi_r (T plus grand) pour X0 et X1 ;
  2. tour complet hx.py (2e moteur) : après P pas, l'état complet (fourmis + cases) revient exactement = rien détruit, tout récupéré ;
  3. différence X0/X1 : périodes, cases / fourmis qui diffèrent au départ, cases visitées pendant un tour qui diffèrent.
Élargissement (jusqu'au budget) : autour des meilleurs, variantes 3-symétriques (décalage v des 3 copies, v tourné de 120° par copie ;
retard d de l'objet ou de l'horloge ; retrait d'une fourmi dans chaque copie) + retrait d'une seule fourmi (non symétrique).
Usage : python3 s2_horloge/porte_verif.py OUTDIR hits1.json [hits2.json ...]   (BUDGET en s par variable d'environnement)"""
import sys, os, json, time, collections, itertools
sys.path.insert(0, '.'); sys.path.insert(0, 's2_horloge')
from hx import step, rot
from fa_lib import parts_of
from demi_add_k import fmt
from outils_r import lot
from exp_osc import hd
T0 = time.time(); OUT = sys.argv[1]; BUD = float(os.environ.get('BUDGET', 18000)); PETIT = os.environ.get('PETIT') == '1'
def reste(): return BUD - (time.time() - T0)
CLK = {}
for w in json.load(open('s2_horloge/tri_cycles_rB5.json')): CLK.setdefault(w['P'], w)
etat = {'etape': 'lecture', 'cand': 0, 'fr_ok': 0, 'hx_ok': 0, 'variantes': 0, 'trouvees': 0, 'plus_simples': 0, 'doublons': 0}
ORB = set()        # orbites déjà vues (cases visitées sur un tour, à translation près : indépendant de la phase)
best = []          # portes vérifiées (dict)
def nb(s): a, c = parts_of(s); return len(a), len(c)
def cle(g): return (g['na'], g['nc'], max(g['P0b'], g['P1b']))
def ecrire(fin=False):
    ok = [g for g in best if g['hx']]
    v = 'OK' if ok else ('ÉCHEC' if fin else 'PARTIEL')
    if not fin and ok: v = 'PARTIEL'
    L = ['VERDICT : %s — portes X0/X1 distinctes vérifiées (fourmi_r CYCLE + tour hx exact, périodes ≠) : %d / %d candidats ; min fourmis %s ; %d min'
         % (v, len(ok), etat['cand'], min((g['na'] for g in ok), default='-'), (time.time() - T0) // 60)]
    L.append('étape : %s ; fourmi_r CYCLE confirmés %d ; tours hx exacts %d' % (etat['etape'], etat['fr_ok'], etat['hx_ok']))
    L.append('élargissement : variantes essayées %d, portes nouvelles (orbites distinctes) %d, dont plus simples (moins de fourmis) %d ; doublons d\'orbite %d'
             % (etat['variantes'], etat['trouvees'], etat['plus_simples'], etat['doublons']))
    pc = collections.Counter((g['P0b'], g['P1b']) for g in ok)
    L.append('paires de périodes (X0, X1) : ' + ', '.join('%d/%d×%d' % (a, b, n) for (a, b), n in pc.most_common(12)))
    na = collections.Counter(g['na'] for g in ok)
    L.append('fourmis par porte : ' + ', '.join('%d:%d' % kv for kv in sorted(na.items())))
    for g in sorted(ok, key=cle)[:15]:
        L.append('  %2d fourmis %3d cases  P %d / %d  diff départ %d cases %d fourmis  visitées ≠ %d  %s'
                 % (g['na'], g['nc'], g['P0b'], g['P1b'], g['dcells'], g['dants'], g['dvis'], g['orig']))
    open(os.path.join(OUT, 'resume.txt'), 'w').write('\n'.join(L[:30]) + '\n')
    top = sorted(ok, key=cle)[:20]
    par = collections.defaultdict(list)
    for g in top: par['%d/%d' % (g['P0b'], g['P1b'])].append(g)
    json.dump(dict(sorted(par.items())), open(os.path.join(OUT, 'portes_top20.json'), 'w'), indent=0)
def tour_hx(s, P):
    """True si l'état revient exactement après P pas ; + cases visitées par les fourmis"""
    a, c = parts_of(s); A = [list(t) for t in a]; G = {tuple(t): 1 for t in c}; vis = set()
    for _ in range(P):
        for q in A: vis.add((q[0], q[1]))
        step(A, G)
    return [tuple(q) for q in A] == [tuple(q) for q in a] and set(G) == set(map(tuple, c)), vis
def tester(paires, orig):
    """paires = [(s0, s1, meta)] ; renvoie les portes (X0, X1 CYCLE, périodes ≠) vérifiées aux 2 moteurs"""
    if not paires: return []
    Tm = 16 * max(m['Pm'] for _, _, m in paires) + 10
    res = lot([s for p in paires for s in p[:2]], Tm)
    out = []
    for k, (s0, s1, m) in enumerate(paires):
        f0, f1 = res[2 * k].split('|'), res[2 * k + 1].split('|')
        if f0[3] != 'CYCLE' or f1[3] != 'CYCLE' or f0[5] == f1[5]: continue
        P0, P1 = int(f0[5]), int(f1[5]); etat['fr_ok'] += 1
        h0, v0 = tour_hx(s0, P0); h1, v1 = tour_hx(s1, P1)
        a0, c0 = parts_of(s0); a1, c1 = parts_of(s1)
        mx, my = min(x for x, _ in v0 | v1), min(y for _, y in v0 | v1)
        ko = hash((P0, P1, frozenset((x - mx, y - my) for x, y in v0), frozenset((x - mx, y - my) for x, y in v1)))
        if ko in ORB: etat['doublons'] += 1; continue
        ORB.add(ko)
        g = {**m, 'P0b': P0, 'P1b': P1, 'hx': h0 and h1, 'na': len(a0), 'nc': len(set(c0)),
             'dcells': len(set(c0) ^ set(c1)), 'dants': len(set(a0) ^ set(a1)), 'dvis': len(v0 ^ v1),
             'cases_diff_depart': sorted(set(c0) ^ set(c1))[:40], 'orig': orig, 'sit0': s0, 'sit1': s1}
        if g['hx']: etat['hx_ok'] += 1
        out.append(g)
    return out
# ---------- 1. candidats
hits = []
for f in sys.argv[2:]:
    if os.path.exists(f): hits += [dict(h, src=os.path.basename(f)) for h in json.load(open(f))]
by = collections.defaultdict(dict)
for h in hits: by[(h['src'], h['pose'])][h['bit']] = h
cand = [(k, d) for k, d in by.items() if len(d) == 2 and d['obj']['P'] != d['obj1']['P']]
cand.sort(key=lambda kd: (nb(kd[1]['obj']['sit']), max(kd[1]['obj']['P'], kd[1]['obj1']['P'])))
if PETIT: cand = cand[:30]
etat['cand'] = len(cand); etat['etape'] = 'vérification de %d candidats' % len(cand)
last = time.time()
for i in range(0, len(cand), 200):
    ch = cand[i:i + 200]
    best += tester([(d['obj']['sit'], d['obj1']['sit'], {k: d['obj'][k] for k in ('clock', 'P0', 'Pm', 't', 'o', 'dt', 'pose', 'src')}) for _, d in ch], 'R-523')
    ecrire()
    if reste() < 300: break
print('vérifiés', len([g for g in best if g['hx']]), 'sur', len(cand), flush=True)
# ---------- 2. élargissement autour des meilleurs
def decoupe(g, s):
    """-> (copies d'objet [ (ants, cells) ×3 ], horloge (ants, cells)) ; l'horloge = les nclock dernières fourmis"""
    a, c = parts_of(s); w = CLK[g['P0']]; ca, cc = parts_of(w['sit']); A = [list(t) for t in ca]; G = {tuple(t): 1 for t in cc}
    for _ in range(g['t']): step(A, G)
    nck = len(ca); no = len(a) - nck
    if no <= 0 or no % 3: return None
    n = no // 3; cps = [(list(a[m * n:(m + 1) * n]), []) for m in range(3)]
    Gs = set(G); clk = (list(a[no:]), [q for q in c if q in Gs])
    for q in c:
        if q in Gs: continue
        m = min(range(3), key=lambda m: min(hd(q[0] - x, q[1] - y) for x, y, _ in cps[m][0]))
        cps[m][1].append(q)
    return cps, clk
def recompose(cps, clk):
    A = [t for cp in cps for t in cp[0]] + list(clk[0]); C = [q for cp in cps for q in cp[1]] + list(clk[1])
    if len(set(C)) < len(C) or len(set((x, y) for x, y, _ in A)) < len(A): return None
    return fmt(A, C)
def evol(parts, d):
    A = [list(t) for p in parts for t in p[0]]; G = {tuple(q): 1 for p in parts for q in p[1]}
    for _ in range(d): step(A, G)
    return A, list(G)
def variantes(g):
    D0, D1 = decoupe(g, g['sit0']), decoupe(g, g['sit1'])
    if not D0 or not D1: return []
    V = []
    def ajoute(f, nom):
        r0, r1 = f(D0), f(D1)
        if r0 and r1: V.append((r0, r1, {**{k: g[k] for k in ('clock', 'P0', 'Pm', 't', 'o', 'dt')}, 'var': nom}))
    for vx, vy in itertools.product(range(-3, 4), repeat=2):        # décalage 3-symétrique
        if (vx, vy) == (0, 0): continue
        def f(D, v=(vx, vy)):
            cps, clk = D; out = []
            for m, (A, C) in enumerate(cps):
                w = rot(v, 2 * m); out.append(([(x + w[0], y + w[1], h) for x, y, h in A], [(x + w[0], y + w[1]) for x, y in C]))
            return recompose(out, clk)
        ajoute(f, 'décalage %d,%d' % (vx, vy))
    for d in range(1, 13):                                            # retard de l'objet (+d) ou de l'horloge (−d)
        def fo(D, d=d):
            cps, clk = D; n = [len(cp[0]) for cp in cps]; A, C = evol(cps, d)
            k = 0; out = []
            for m in range(3): out.append((A[k:k + n[m]], C if m == 0 else [])); k += n[m]
            return recompose(out, clk)
        def fc(D, d=d):
            cps, clk = D; A, C = evol([clk], d); return recompose(cps, (A, C))
        ajoute(fo, 'retard objet +%d' % d); ajoute(fc, 'retard horloge +%d' % d)
    n = len(D0[0][0][0])
    if n > 1:
        for j in range(n):                                            # retrait symétrique de la fourmi j de chaque copie
            def fr(D, j=j):
                cps, clk = D; return recompose([(A[:j] + A[j + 1:], C) for A, C in cps], clk)
            ajoute(fr, 'retrait sym fourmi %d' % j)
    for j in range(3 * n):                                            # retrait d'une seule fourmi (non symétrique)
        def f1(D, j=j):
            cps, clk = D; m, jj = divmod(j, n); out = [cp if k != m else (cp[0][:jj] + cp[0][jj + 1:], cp[1]) for k, cp in enumerate(cps)]
            return recompose(out, clk)
        ajoute(f1, 'retrait fourmi %d' % j)
    return V
vus = set(g['sit0'] + g['sit1'] for g in best)
faits = set(); tour = 0
while reste() > 400:
    file = [g for g in sorted((g for g in best if g['hx']), key=cle) if g['sit0'] + g['sit1'] not in faits]
    if not file: break
    tour += 1; etat['etape'] = 'élargissement, tour %d (%d graines restantes)' % (tour, len(file))
    for g in file[:20]:
        if reste() < 400: break
        faits.add(g['sit0'] + g['sit1'])
        V = [v for v in variantes(g) if v[0] + v[1] not in vus]
        for v in V: vus.add(v[0] + v[1])
        etat['variantes'] += len(V)
        na_min = min(x['na'] for x in best if x['hx'])
        nouv = tester(V, g['orig'] + ' > ' + 'graine')
        for x in nouv:
            x['orig'] = (g['orig'] + ' > ' + x['var'])[-160:]
            if x['hx']:
                etat['trouvees'] += 1
                if x['na'] < na_min: etat['plus_simples'] += 1
        best += nouv
        if time.time() - last > 540: ecrire(); last = time.time()
    ecrire()
etat['etape'] = 'fin'; ecrire(fin=True)
print(open(os.path.join(OUT, 'resume.txt')).read())
sys.exit(0 if any(g['hx'] for g in best) else 3)
