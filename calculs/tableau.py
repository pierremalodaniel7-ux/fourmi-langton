#!/usr/bin/env python3
"""Écrit TABLEAU.md : une ligne par calcul (nom, lancement, état, durée, 1re ligne de resume.txt)."""
import os, re, glob, datetime
def kv(p):
    try: return dict(re.findall(r'(\w+)=(\S+)', open(p).read()))
    except OSError: return {}
def date(s):
    try: return datetime.datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ')
    except (TypeError, ValueError): return None
L = []
for d in glob.glob('calculs/resultats/*/'):
    n = d.rstrip('/').split('/')[-1]
    la, fi = kv(d + 'LANCE'), kv(d + 'FINI')
    deb = date(la.get('debut'))
    if not deb and fi.get('fin') and fi.get('duree_s', '').isdigit():
        deb = date(fi['fin']) - datetime.timedelta(seconds=int(fi['duree_s']))
    if fi:
        etat = 'fini' if fi.get('code') == '0' else f"échec (code {fi.get('code')})"
        s = int(fi['duree_s']) if fi.get('duree_s', '').isdigit() else None
        duree = f'{s//3600} h {s%3600//60:02d}' if s is not None else '?'
    elif la:
        etat, duree = 'en cours', '—'
    else:
        etat, duree = '?', '?'
    try: r1 = open(d + 'resume.txt').readline().strip().replace('|', '/')[:140]
    except OSError: r1 = ''
    nt = la.get('tranches', '1')
    L.append((deb or datetime.datetime.min, n, deb.strftime('%d/%m %H:%M') if deb else '?', etat, duree, nt, r1))
L.sort(reverse=True)
with open('TABLEAU.md', 'w') as o:
    o.write('# Tableau des calculs GitHub (écrit automatiquement par calcul.yml, ne pas éditer)\n\n')
    o.write('Heures en UTC. Détails : `calculs/resultats/NOM/resume.txt`.\n\n')
    o.write('| calcul | lancé | état | durée | tranches | 1re ligne de resume.txt |\n|---|---|---|---|---|---|\n')
    for _, n, deb, etat, duree, nt, r1 in L:
        o.write(f'| {n} | {deb} | {etat} | {duree} | {nt} | {r1} |\n')
