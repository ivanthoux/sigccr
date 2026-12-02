"""Resumen de cobertura por área y por conjunto de pruebas a partir de los Clover de unir.php."""
import collections, json, os, xml.etree.ElementTree as ET

def area(ruta):
    p = os.path.relpath(ruta).split('/')
    return '/'.join(p[1:3]) if p[1] in ('Libraries', 'Services') else p[1]

def lineas(clover):
    """{archivo: {línea: cubierta}} de las sentencias (stmt) del Clover."""
    r = ET.parse(clover).getroot(); d = {}
    for f in r.iter('file'):
        d[f.get('name')] = {int(l.get('num')): int(l.get('count')) > 0 for l in f.iter('line') if l.get('type') == 'stmt'}
    return d

conj = {'unitarias': lineas('build/clover-unitarias.xml'), 'phpunit': lineas('build/clover-phpunit.xml'), 'total': lineas('build/clover-total.xml')}
e2e = {}
if os.path.exists('build/e2e-lineas.json'):
    with open('build/e2e-lineas.json', encoding='utf-8') as fh:
        e2e = {f: set(ls) for f, ls in json.load(fh).items()}
base = conj['total']
agg = collections.defaultdict(lambda: collections.Counter())
for f, ls in base.items():
    k = area(f)
    for l in ls:
        agg[k]['stmt'] += 1
        for n, d in conj.items():
            agg[k][n] += d.get(f, {}).get(l, False)
        agg[k]['e2e'] += l in e2e.get(f, set())
tot = collections.Counter()
for k in agg: tot.update(agg[k])
print('COB|área|sentencias|unitarias %|+integración %|solo punta a punta %|total %')
for k in sorted(agg) + ['TOTAL']:
    c = tot if k == 'TOTAL' else agg[k]; s = c['stmt'] or 1
    print(f"COB|{k}|{c['stmt']}|{100*c['unitarias']/s:.1f}|{100*c['phpunit']/s:.1f}|{100*c['e2e']/s:.1f}|{100*c['total']/s:.1f}")

# Archivos con más sentencias sin cubrir (todos los niveles) y con menos cobertura de las pruebas rápidas, para elegir
# dónde agregar pruebas (bloque 2 de las mejoras: K09 a K11). Solo archivos con 20 sentencias o más.
filas = []
for f, ls in base.items():
    n = len(ls)
    if n < 20:
        continue
    sin = sum(1 for l, c in ls.items() if not c)
    uni = sum(1 for l in ls if conj['unitarias'].get(f, {}).get(l, False))
    filas.append((sin, n, 100 * (n - sin) / n, 100 * uni / n, os.path.relpath(f)))
print('ARCH|archivo|sentencias|sin cubrir|total %|unitarias %')
for sin, n, t, u, f in sorted(filas, reverse=True)[:25]:
    print(f'ARCH|{f}|{n}|{sin}|{t:.1f}|{u:.1f}')
