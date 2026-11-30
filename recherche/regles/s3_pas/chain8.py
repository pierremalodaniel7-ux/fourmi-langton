#!/usr/bin/env python3
"""Objectif 1 (30/11) — chain8 : copie + routage de chainN.py (R-623) étendus aux 8 bits. Le 8e module est h1' RÉUTILISABLE
(htree.h1_tree2, paramètres vérifiés h1R_param_OK.json, R-616) ; les 7 autres = resultats_modules.json (comme chainN). Aucun moteur réécrit :
on réutilise chainN.Design / score / greedy / mutate / descend / verif.
Départs : 'H' = modules aux 8 feuilles d'un arbre en H (2 niveaux), échelle SCALE (plus grand que chainN) ; 'alea' = chainN.random_design
puis recuit (température qui baisse) au lieu de la descente stricte.
Usage : python3 chain8.py H|alea graine secondes sortie.json   (écrit le meilleur placement + l'historique des conflits)"""
import sys, os, json, random, time, math
from htree import build, h1_tree2
from nor import Layout
import chainN as cn
H1 = json.load(open('h1R_param_OK.json'))
_ml = cn.mod_layout
def mod_layout(v):
    if v == 'h1': return Layout(build(h1_tree2()), a=H1.get('a', 0), Dmap=H1['D'], Gmap=H1['G'])
    return _ml(v)
cn.mod_layout = mod_layout
SUB8 = ['h0', 'x', 'y', 'c00', 'c10', 'c01', 'c11', 'h1']
cn.SUBS['8'] = SUB8
def h_design(rnd, SC):
    """arbre en H : feuilles (±A ± B/2·e1, ±B/2·e2) à deux niveaux ; h0 à l'origine du référentiel, les autres translatés"""
    A, B = int(rnd.uniform(500, 900) * SC), int(rnd.uniform(250, 450) * SC)
    pts = [(sx * A + sx2 * (B // 2), sy * B) for sx in (-1, 1) for sy in (-1, 1) for sx2 in (-1, 1)]
    rnd.shuffle(pts); x0, y0 = pts[0]
    D = cn.random_design(SUB8, rnd)            # V, Δ, diffusion, classes de phase comme chainN
    off = {v: ((pts[k][0] - x0, pts[k][1] - y0, D.off[v][2]) if k else (0, 0, 0)) for k, v in enumerate(SUB8)}
    V = (int(D.V[0] * SC), int(D.V[1] * SC))
    Dt = int(8 * (abs(V[0]) + abs(V[1]) + abs(V[0] + V[1])) / 2 * 1.6) + 3000; Dt += (4 - Dt) % 8
    return cn.Design(SUB8, off, V, Dt, D.fan, {})
def recuit(D, secs, rnd, N, hist, T0=None):
    s, C = cn.score(D, N); best = (s, D); t0 = time.time(); T0 = T0 or max(2.0, 0.05 * s); it = 0
    while time.time() - t0 < secs and best[0] > 0:
        it += 1; T = T0 * (1 - (time.time() - t0) / secs) + 0.01
        D2 = cn.mutate(D, rnd); s2, C2 = cn.score(D2, N)
        if s2 <= s or rnd.random() < math.exp(-(s2 - s) / T): D, s = D2, s2
        if s < best[0]: best = (s, D); hist.append((round(time.time() - t0), s))
    return best
if __name__ == '__main__':
    mode, seed, secs, outp = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    rnd = random.Random(seed); N = int(os.environ.get('NS', 4)); SC = float(os.environ.get('SCALE', 1.5)); t0 = time.time()
    tops = []; hist = []; log = open(os.devnull, 'w'); essai = 0
    def save():
        json.dump(dict(mode=mode, graine=seed, essais=essai, historique=hist[-200:],
                       meilleurs=[dict(conflits=s, design=D.to_json()) for s, D in sorted(tops, key=lambda x: x[0])[:3]]), open(outp, 'w'))
    while time.time() - t0 < secs:
        essai += 1; rest = secs - (time.time() - t0)
        D = h_design(rnd, SC) if mode == 'H' else cn.random_design(SUB8, rnd)
        s, C = cn.greedy(D, N, rnd); hist.append((round(time.time() - t0), s))
        if s > 0:
            part = min(rest, float(os.environ.get('DESC', 900)))
            if mode == 'H': s, C, D = cn.descend(D, part, rnd, N, log)
            else: s, D = recuit(D, part, rnd, N, hist)
        hist.append((round(time.time() - t0), s)); tops.append((s, D)); tops = sorted(tops, key=lambda x: x[0])[:3]; save()
        print(f'{mode} graine {seed} essai {essai} conflits {s} meilleur {tops[0][0]} {time.time()-t0:.0f}s', flush=True)
        if s == 0: break
    save()
