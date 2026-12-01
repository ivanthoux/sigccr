#!/usr/bin/env python3
"""Calcula la página de cada título, imagen y tabla a partir del PDF. Uso: paginas.py <pdf> <estructura.json> <salida.json>"""
import json
import os
import re
import subprocess
import sys

pdf, est, salida = sys.argv[1:4]
E = json.load(open(est))
n = int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout).group(1))
txt = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True).stdout.split('\f')
norm = lambda s: re.sub(r'[\s_.]+', ' ', s).strip().lower()
pag = [norm(t) for t in txt[:n]]

# primera página del cuerpo: la que contiene el título del capítulo 1 sin los puntos guía del índice
ini = next(i for i, t in enumerate(txt[:n]) if re.search(r'^\s*' + re.escape(os.environ.get('PRIMER_TITULO', '1. Situación')) + r'\s*$', t, re.M))
print('cuerpo desde la página', ini + 1)
res = {}
cur = ini
for nivel, t, ancla in E['titulos']:
    k = norm(t)
    j = next((i for i in range(cur, n) if k in pag[i]), None)
    if j is None:
        print('NO ENCONTRADO', t)
        continue
    res['H|' + ancla] = j - ini + 1
    cur = j
for clave, lista, pref in (('I', E['figuras'], 'Imagen'), ('T', E['tablas'], 'Tabla')):
    cur = ini
    for num, t in lista:
        k = norm('%s %d: %s' % (pref, num, t))[:60]
        j = next((i for i in range(cur, n) if k in pag[i]), None)
        if j is None:
            k = norm('%s %d:' % (pref, num))
            j = next((i for i in range(cur, n) if k in pag[i]), None)
        if j is None:
            print('NO ENCONTRADO', pref, num, t)
            continue
        res['%s|%d' % (clave, num)] = j - ini + 1
        cur = j
res['TOTAL'] = n - ini
json.dump(res, open(salida, 'w'))
print('páginas totales', n, '· entradas', len(res))
