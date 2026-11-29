"""Objectif 3 (30/11) — PIXEL PILOTÉ PAR UNE PORTE : sortie des portes X0/X1 de R-525 (portes_top20.json, 12 fourmis) branchée sur
le pixel qui clignote (bascule R-341 de R-502, posée « relative au vaisseau » comme t2_pixel_aval.py, LEAD pas avant l'allumage).
Pour chaque porte, chaque instant t, chaque vaisseau libre et chaque orientation (6) : pixel posé dans l'état de X0 à l'instant t ET dans
l'état de X1 au même instant (même pixel, même place) ; placements trouvés sur X0 et sur X1. Décalage ±D du pixel le long de la pose.
Gardé : X0+pixel et X1+pixel tous deux CYCLE (fourmi_r) + tour hx exact (rien perdu, tout revient), et état du pixel DIFFÉRENT :
signature = (nombre de bascules du pixel par période, fraction du temps éteint) ; « fort » = pixel immobile dans un bit, qui clignote dans l'autre.
Élargissement jusqu'au budget : LEAD = 48, 30, 80, 120, 160, 20, 60, 100, 140, puis décalages D = 1, 2.
Usage : python3 s2_horloge/porte_pixel.py OUTDIR portes_top20.json   (BUDGET en s)"""
import sys, os, json, time, collections, threading
sys.path.insert(0, '.'); sys.path.insert(0, 's2_horloge')
from hx import rot, step
from fa_lib import parts_of
from demi_add_k import fmt
from outils_r import lot
from exp_osc import hd
import anti_pixel as ap
class tpa: DS, DP = 6, 5
T0 = time.time(); OUT = sys.argv[1]; BUD = float(os.environ.get('BUDGET', 18000)); PETIT = os.environ.get('PETIT') == '1'
def reference(lead=48):
    # comme compteur4.reference, mais LEAD pas avant l'allumage (machines plus serrées que les horloges seules)
    a, c = parts_of(ap.W['sit']); A = [list(t) for t in a]; G = {tuple(t): 1 for t in c}
    O_M = ap.orbit(*ap.local(A, G, (0, 1)))
    hist = []
    for t in range(600):
        hist.append(([tuple(q) for q in A], dict(G)))
        if t > 10 and ap.norm(*ap.local(A, G, (0, 1))) not in O_M: break
        step(A, G)
    ton = t; As, Gs = hist[ton]
    i_s = min(range(2, len(As)), key=lambda i: hd(As[i][0] - As[0][0], As[i][1] - As[0][1]))
    As, Gs = hist[ton - lead]
    sx, sy, sh = As[i_s]
    ship = (sh, frozenset((q[0] - sx, q[1] - sy) for q in Gs if hd(q[0] - sx, q[1] - sy) <= 2))
    pa, pc = ap.local([list(q) for q in As], dict(Gs), (0, 1))
    return ship, ([(x - sx, y - sy, h) for x, y, h in pa], [(x - sx, y - sy) for x, y in pc])
tpa.reference = staticmethod(reference)
def reste(): return BUD - (time.time() - T0)
PO = [g for v in json.load(open(sys.argv[2])).values() for g in v]
PO.sort(key=lambda g: (g['na'], g['nc'], max(g['P0b'], g['P1b'])))
if PETIT: PO = PO[:2]
etat = {'etape': '', 'poses': 0, 'cyc2': 0, 'hx': 0, 'diff': 0, 'fort': 0, 'passes': 0}
best = []; vus = set()
def ecrire(fin=False):
    ok = sorted(best, key=lambda m: (not m['fort'], m['na'], m['nc']))
    v = ('OK' if any(m['fort'] for m in ok) else 'PARTIEL') if ok else ('ÉCHEC' if fin else 'PARTIEL')
    L = ['VERDICT : %s — machines porte + pixel, CYCLE exact aux 2 moteurs, pixel ≠ selon le bit : %d (dont %d « fortes » : pixel immobile pour un bit) ; %d min'
         % (v, len(ok), etat['fort'], (time.time() - T0) // 60)]
    L.append('étape : %s ; passes %d ; poses (paires X0/X1) %d ; deux CYCLE %d ; tours hx exacts %d' % (etat['etape'], etat['passes'], etat['poses'], etat['cyc2'], etat['hx']))
    L.append('fourmis : ' + ', '.join('%d:%d' % kv for kv in sorted(collections.Counter(m['na'] for m in ok).items())))
    for m in ok[:20]:
        L.append('  %s %2d fourmis P %d/%d  pixel X0 %s  X1 %s  porte %s LEAD %d D %d' % ('FORT' if m['fort'] else '    ', m['na'], m['P0'], m['P1'],
                 m['sig0'], m['sig1'], m['porte'], m['lead'], m['D']))
    open(os.path.join(OUT, 'resume.txt'), 'w').write('\n'.join(L[:30]) + '\n')
    json.dump(ok[:20], open(os.path.join(OUT, 'porte_pixel_top20.json'), 'w'), indent=0)
def tic():
    while True:
        time.sleep(600); ecrire()
threading.Thread(target=tic, daemon=True).start()
def tour_hx(s, P):
    a, c = parts_of(s); A = [list(t) for t in a]; G = {tuple(t): 1 for t in c}
    for _ in range(P): step(A, G)
    return [tuple(q) for q in A] == [tuple(q) for q in a] and set(G) == set(map(tuple, c))
def sig(s, P, O_M):
    tl = ap.timeline(s, (0, 1), O_M, set(), P)
    off = ''.join('0' if ch == '0' else '1' for ch in tl)
    nb = sum(1 for i in range(P) if off[i] != off[i - 1])
    return (nb, round(off.count('0') / P, 2))
def etats(sit, n):
    a, c = parts_of(sit); A = [list(t) for t in a]; G = {tuple(t): 1 for t in c}; H = []
    for _ in range(n): H.append(([tuple(q) for q in A], dict(G))); step(A, G)
    return H
def poses(H, ship, pix, D):
    """(t, Pa, Pc) : pixel posé devant chaque vaisseau libre de l'histoire H (comme t2_pixel_aval.place), décalé de D le long du cap"""
    refs = [((ship[0] + k) % 6, frozenset(rot(q, k) for q in ship[1]), k) for k in range(6)]; out = []
    for t, (A, G) in enumerate(H):
        for i, (x, y, h) in enumerate(A):
            if min(hd(x - b[0], y - b[1]) for j, b in enumerate(A) if j != i) < tpa.DS: continue
            loc = frozenset((q[0] - x, q[1] - y) for q in G if hd(q[0] - x, q[1] - y) <= 2)
            for hh, cc, k in refs:
                if h != hh or loc != cc: continue
                dv = rot((1, -1), h); ox, oy = x + D * dv[0], y + D * dv[1]
                Pa = [(*(lambda v: (v[0] + ox, v[1] + oy))(rot((px, py), k)), (ph + k) % 6) for px, py, ph in pix[0]]
                Pc = [(lambda v: (v[0] + ox, v[1] + oy))(rot(q, k)) for q in pix[1]]
                out.append((t, Pa, Pc))
    return out
def libre(A, G, Pa, Pc):
    if min(hd(p[0] - b[0], p[1] - b[1]) for p in Pa for b in A) < tpa.DP - 1: return False
    return not any(q in G or hd(q[0] - b[0], q[1] - b[1]) <= 1 for q in Pc for b in G)
def passe(lead, D):
    ship, pix = tpa.reference(lead)
    a, c = parts_of(ap.W['sit']); O_M = ap.orbit(*ap.local([list(t) for t in a], {tuple(t): 1 for t in c}, (0, 1)))
    for pi, g in enumerate(PO):
        if reste() < 300: return
        etat['etape'] = 'LEAD %d D %d porte %d/%d' % (lead, D, pi + 1, len(PO))
        n = max(g['P0b'], g['P1b']); H0, H1 = etats(g['sit0'], n), etats(g['sit1'], n)
        jobs = []; meta = []
        for src in (H0, H1):
            for t, Pa, Pc in poses(src, ship, pix, D):
                A0, G0 = H0[t]; A1, G1 = H1[t]
                if not (libre(A0, G0, Pa, Pc) and libre(A1, G1, Pa, Pc)): continue
                s0 = fmt(Pa + list(A0), list(G0) + Pc); s1 = fmt(Pa + list(A1), list(G1) + Pc)
                if s0 + s1 in vus: continue
                vus.add(s0 + s1); jobs += [s0, s1]; meta.append(t)
        if PETIT: jobs, meta = jobs[:400], meta[:200]
        etat['poses'] += len(meta)
        for s in range(0, len(jobs), 4000):
            res = lot(jobs[s:s + 4000], 16 * n + 10)
            for k in range(0, len(res), 2):
                f0, f1 = res[k].split('|'), res[k + 1].split('|')
                if f0[3] != 'CYCLE' or f1[3] != 'CYCLE': continue
                etat['cyc2'] += 1; s0, s1 = jobs[s + k], jobs[s + k + 1]; P0, P1 = int(f0[5]), int(f1[5])
                if not (tour_hx(s0, P0) and tour_hx(s1, P1)): continue
                etat['hx'] += 1
                g0, g1 = sig(s0, P0, O_M), sig(s1, P1, O_M)
                if g0[0] == 0 and g1[0] == 0: continue        # pixel jamais écrit
                r0, r1 = g0[0] / P0, g1[0] / P1
                if abs(r0 - r1) <= 0.1 * max(r0, r1) and abs(g0[1] - g1[1]) < 0.05: continue   # même cadence (±10 %) et même fraction éteinte
                fort = (g0[0] == 0) != (g1[0] == 0)
                etat['diff'] += 1; etat['fort'] += fort
                best.append({'na': len(parts_of(s0)[0]), 'nc': len(parts_of(s0)[1]), 'P0': P0, 'P1': P1, 'sig0': g0, 'sig1': g1, 'fort': fort,
                             'porte': '%d/%d' % (g['P0b'], g['P1b']), 'lead': lead, 'D': D, 't': meta[(s + k) // 2], 'sit0': s0, 'sit1': s1})
        ecrire()
LEADS = [48, 30, 80, 120, 160, 20, 60, 100, 140]
plan = [(l, 0) for l in LEADS] + [(l, d) for d in (1, 2, -1) for l in LEADS]
if PETIT: plan = plan[:1]
for lead, D in plan:
    if reste() < 300: break
    try: passe(lead, D)
    except Exception as e: print('passe', lead, D, 'erreur', e, flush=True)
    etat['passes'] += 1
etat['etape'] = 'fin'; ecrire(fin=True)
print(open(os.path.join(OUT, 'resume.txt')).read())
sys.exit(0 if best else 3)
