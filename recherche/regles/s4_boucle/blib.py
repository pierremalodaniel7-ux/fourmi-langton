"""S4 (30/11) — outils communs des calculs « déviateur » et « boucle à 1 bit ». Aucun nouveau moteur : fourmi_r (C) et hx.py (Python).
État = (ants [[x,y,h],...] dans l'ordre de jeu, cells {(x,y): 1}). Vaisseau R2L2 = hx.ship(r, pos), direction hx.ship_dir(r)."""
import os, sys, subprocess, threading, json
HERE = os.path.dirname(os.path.abspath(__file__)); RR = os.path.join(HERE, '..'); sys.path.insert(0, RR); sys.path.insert(0, os.path.join(RR, 's2_horloge'))
from hx import step, ship, ship_dir, rot, sit as hsit
EXE = os.path.join(RR, 'fourmi_r')
def hd(dx, dy): return (abs(dx) + abs(dy) + abs(dx + dy)) // 2
def parse_sit(s):
    f = s.split('|'); A = [list(map(int, x.split(','))) for x in f[1].split(';') if x]
    C = {tuple(map(int, x.split(',')[:2])): 1 for x in f[2].split(';') if x}
    return A, C
def to_sit(A, C): return hsit(A, sorted(C))
def run(lines, T, dump=False, ncpu=int(os.environ.get('NPROC', 2))):
    """fourmi_r en lot ; renvoie [(ligne, état dumpé ou None)]"""
    lines = list(lines); parts = [lines[i::ncpu] for i in range(ncpu)]; res = [None] * ncpu
    def w(k):
        if not parts[k]: res[k] = []; return
        o = subprocess.run([EXE, '-T', str(T), *(['-dump'] if dump else []), '-lot'], input='\n'.join(parts[k]) + '\n', capture_output=True, text=True).stdout
        L = []; 
        for l in o.splitlines():
            if l.startswith('DUMP'):
                f = l.split('|'); A = [list(map(int, x.split(','))) for x in f[-2].split(';') if x]
                C = {}
                for x in f[-1].split(';'):
                    if x:
                        a, b, c = map(int, x.split(','))
                        if c: C[(a, b)] = 1
                L[-1] = (L[-1][0], (A, C))
            elif l.startswith('H:'): L.append((l, None))
        res[k] = L
    th = [threading.Thread(target=w, args=(k,)) for k in range(ncpu)]; [t.start() for t in th]; [t.join() for t in th]
    out = [None] * len(lines)
    for k in range(ncpu):
        for j, l in enumerate(res[k]): out[k + j * ncpu] = l
    return out
def issue(l):
    f = l.split('|'); return f[3], f[4], int(f[5])
def cycle_P(l):
    """période si CYCLE exact, sinon None"""
    f = l.split('|')
    if f[3] != 'CYCLE': return None
    try: return int(f[4].lstrip('C'))
    except ValueError: return None
def key(A, C):
    """forme d'un état, ordre des fourmis ignoré"""
    return (tuple(sorted(tuple(a) for a in A)), frozenset(C))
def orbit(A, C, P):
    """ensemble des formes sur une période (hx.py)"""
    A = [list(a) for a in A]; C = dict(C); S = set()
    for _ in range(P): S.add(key(A, C)); step(A, C)
    return S
def hx_return(A, C, P):
    """2e moteur : hx.py revient-il EXACTEMENT (ordre compris) après P tours ?"""
    A0 = [list(a) for a in A]; C0 = {k: 1 for k in C}; A1 = [list(a) for a in A]; C1 = dict(C0)
    for _ in range(P): step(A1, C1)
    return A1 == A0 and {k for k, v in C1.items() if v} == set(C0)
def ship_dir_of(dx, dy, P):
    """direction r d'une fourmi qui s'échappe (période 8 propre, déplacement d'un cran)"""
    if P != 8: return None
    for r in range(6):
        if ship_dir(r) == (dx, dy): return r
    return None
def parse_ants(l):
    f = l.split('|'); det = f[6].split(' boite ')[0].split(); out = []
    for x in det:
        if x in ('CERT', 'NONCERT') or x.startswith('|V|'): continue
        if x == '-': out.append(None); continue
        try: P, dx, dy, deb = map(int, x.split(',')); out.append((P, dx, dy, deb))
        except ValueError: pass
    return out
def box(A, C):
    pts = [(a[0], a[1]) for a in A] + list(C)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return min(xs), max(xs), min(ys), max(ys)
def centre(A, C):
    x0, x1, y0, y1 = box(A, C); return ((x0 + x1) // 2, (y0 + y1) // 2), max(x1 - x0, y1 - y0) + 2
def retire_vaisseaux(A, C, idx, c0, R):
    """retire les fourmis idx (vaisseaux échappés, loin) et les cases noires à ≤ 4 d'elles ; refuse si une est à < R+40 du centre"""
    for i in idx:
        if hd(A[i][0] - c0[0], A[i][1] - c0[1]) < R + 40: return None
    near = {(x, y) for (x, y) in C for i in idx if hd(x - A[i][0], y - A[i][1]) <= 4}
    return [a for i, a in enumerate(A) if i not in idx], {k: 1 for k in C if k not in near}
def machines(maxP=6000):
    """machines de base périodiques : horloges R-500 (6 fourmis, j = 0..23), portes R-525 (12, X0 et X1), portes+pixel R-526 (14)"""
    from formule import horloge, periode
    M = [dict(nom=f'horloge_j{j}', sit=horloge(j), P=periode(j), na=6) for j in range(40)]
    G = os.path.join(RR, '..', '..', 'calculs', 'resultats')
    try:
        d = json.load(open(os.path.join(G, 't2_porte_verif', 'portes_top20.json')))
        for k, L in d.items():
            for i, x in enumerate(L):
                for b in ('0', '1'):
                    s = x.get('sit' + b); P = x.get('P%sb' % b)
                    if s and P and P <= maxP: M.append(dict(nom=f'porte_{k}_{i}_X{b}', sit=s, P=P, na=x.get('na', 12)))
    except OSError: pass
    try:
        d = json.load(open(os.path.join(G, 'porte_pixel', 'porte_pixel_top20.json')))
        seen = set()
        for i, x in enumerate(d):
            for b in ('0', '1'):
                s = x.get('sit' + b); P = x.get('P' + b)
                if s and P and P <= maxP and s not in seen: seen.add(s); M.append(dict(nom=f'pixel_{i}_X{b}', sit=s, P=P, na=x.get('na', 14)))
    except OSError: pass
    return M
