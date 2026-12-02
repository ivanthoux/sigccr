"""J12: diccionario de datos 4.3.6 generado desde la especificación del esquema (dic.json) y migraciones de 4.3.5."""
import copy
import json
import os
from lxml import etree
from contenido import q, poner_texto, texto_de, HERE, clonar_tabla
from j02b import parrafo

NOMBRES = {'SS-01': 'Acceso y administración de usuarios', 'SS-02': 'Gestión de clientes', 'SS-03': 'Gestión de líneas de crédito',
           'SS-04': 'Solicitudes, evaluación y otorgamiento de créditos', 'SS-05': 'Caja, cobranzas, pagos y fondos',
           'SS-06': 'Cartera, morosidad y refinanciaciones', 'SS-08': 'Campañas crediticias',
           'SS-10': 'Servicios comunes', 'SS-11': 'Mantenimiento y procesos programados'}
ANCHOS = [2000, 2150, 1250, 4352]
W = q('w')


def tabla_base(t311):
    t = copy.deepcopy(t311)
    g = t.find(q('tblGrid'))
    g.append(copy.deepcopy(g.findall(q('gridCol'))[-1]))
    for tr in t.findall(q('tr')):
        tr.append(copy.deepcopy(tr.findall(q('tc'))[-1]))
    for gc, n in zip(g.findall(q('gridCol')), ANCHOS):
        gc.set(W, str(n))
    for tr in t.findall(q('tr')):
        for tc, n in zip(tr.findall(q('tc')), ANCHOS):
            tc.find(q('tcPr') + '/' + q('tcW')).set(W, str(n))
    cab = t.findall(q('tr'))[0]
    trpr = cab.find(q('trPr'))
    if trpr is None:
        trpr = etree.Element(q('trPr'))
        cab.insert(0, trpr)
    if trpr.find(q('tblHeader')) is None:
        etree.SubElement(trpr, q('tblHeader'))
    return t


def fusionar(tr, texto, ncol=4):
    """Deja la fila con una sola celda que ocupa todas las columnas."""
    tcs = tr.findall(q('tc'))
    for x in tcs[1:]:
        tr.remove(x)
    tc = tcs[0]
    tcpr = tc.find(q('tcPr'))
    tcpr.find(q('tcW')).set(W, str(sum(ANCHOS)))
    gs = tcpr.find(q('gridSpan'))
    if gs is None:
        gs = etree.Element(q('gridSpan'))
        tcpr.insert(1, gs)
    gs.set(q('val'), str(ncol))
    poner_texto(tc, texto)


def ajustes_diccionario(ch, body):
    """El diccionario sale del Trabajo Final y se entrega aparte: se corrigen las referencias y la cuenta de migraciones de 4.3.5."""
    for t in ch[1178].iter(q('t')):
        if '29 en app/Database' in (t.text or ''):
            t.text = t.text.replace('29 en app/Database', '37 en app/Database')
    cambios = {'(4.3.6)': '(documento aparte)',
               'figuran en el diccionario de datos.': 'figuran en el diccionario de datos, que se entrega como documento aparte.'}
    hechos = set()
    for t in body.iter(q('t')):
        for a, b in cambios.items():
            if a in (t.text or ''):
                t.text = t.text.replace(a, b)
                hechos.add(a)
    return hechos


def contenido_diccionario(ch):
    """Elementos del documento aparte: (lista de elementos, dict de tablas {clave: (tabla, título)})."""
    t311 = ch[311]
    dic = json.load(open(os.path.join(HERE, 'dic.json'), encoding='utf-8'))['tables']
    assert len(dic) == 86 and sum(len(t['cols']) for t in dic) == 812
    h1, h2, intro = ch[326], ch[327], ch[320]
    P = lambda t: parrafo(intro, t)
    extra = {}
    e = [parrafo(h1, '1. Introducción'),
         P('Este documento es el diccionario de datos del SIG-CCR: lista, por subsistema, las tablas y las columnas del esquema vigente de la versión 1.0.0, con '
           'el tipo de datos de SQL Server, si la columna admite nulos, sus claves y una descripción. Acompaña al Trabajo Final, que describe el modelo de datos '
           'en 4.3 (criterios de transformación, diagramas entidad-relación por subsistema, reglas garantizadas por la base, índices y migraciones).'),
         P('El esquema comprende 86 tablas, 812 columnas, 148 claves foráneas, 194 restricciones CHECK, 77 restricciones o índices de unicidad y 131 índices de '
           'búsqueda. Se genera de una especificación única (docs/modelo-datos/spec.py), de la que también salen el script de creación sigccr_esquema.sql y los '
           'diagramas, por lo que los tres coinciden.'),
         P('Convenciones. Cada tabla encabeza su bloque con su nombre, su clase (por ejemplo, maestra, de movimiento o de auditoría) y su propósito. En «Nulo y clave» se indica '
           'si la columna admite nulos y si es clave primaria (PK), foránea (FK) o de unicidad (UQ); la tabla de destino de una clave foránea figura en la descripción. '
           'Un guion indica que el nombre de la columna se explica por sí mismo. Las restricciones CHECK y de unicidad compuestas se detallan al final de cada tabla. '
           'Los índices de búsqueda están en 4.3.4 del Trabajo Final y en el script. Los subsistemas SS-07 (portal de autogestión) y SS-09 (reportes y auditoría) no tienen '
           'tablas propias: usan las de los demás.')]
    n_t = {k: sum(1 for x in dic if x['ss'] == k) for k in NOMBRES}
    n_c = {k: sum(len(x['cols']) for x in dic if x['ss'] == k) for k in NOMBRES}
    filas = [[k, NOMBRES[k], '%d tablas y %d columnas' % (n_t[k], n_c[k])] for k in NOMBRES]
    filas.append(['Total', '', '86 tablas y 812 columnas'])
    ts = clonar_tabla(t311, ['Subsistema', 'Nombre', 'Contenido'], filas)
    e.append(ts)
    extra[1.0] = (ts, 'Subsistemas y tablas')
    e.append(parrafo(h1, '2. Diccionario de datos'))
    n = 0
    for ss in NOMBRES:
        t = tabla_base(t311)
        filas_ = t.findall(q('tr'))
        cab, dato = filas_[0], filas_[1]
        for x in filas_[1:]:
            t.remove(x)
        for tc, txt in zip(cab.findall(q('tc')), ['Columna', 'Tipo', 'Nulo y clave', 'Descripción']):
            poner_texto(tc, txt)
        for tb in [x for x in dic if x['ss'] == ss]:
            fila = copy.deepcopy(cab)
            fila.find(q('trPr')).remove(fila.find(q('trPr')).find(q('tblHeader')))
            fusionar(fila, '%s (%s). %s' % (tb['name'], tb['clase'], tb['desc']))
            t.append(fila)
            for nombre, tipo, nulo, clave, desc in tb['cols']:
                r = copy.deepcopy(dato)
                c = r.findall(q('tc'))
                poner_texto(c[0], nombre)
                poner_texto(c[1], tipo)
                poner_texto(c[2], ('Nulo' if nulo.startswith('S') else 'No nulo') + (', ' + clave if clave else ''))
                poner_texto(c[3], desc.strip() or '—')
                for kn in list(r.iter(q('keepNext'))):
                    kn.getparent().remove(kn)
                t.append(r)
            if tb['extra']:
                r = copy.deepcopy(dato)
                fusionar(r, 'Restricciones: ' + '; '.join(tb['extra']) + '.')
                for kn in list(r.iter(q('keepNext'))):
                    kn.getparent().remove(kn)
                t.append(r)
        n += 1
        e.append(parrafo(h2, '2.%d %s %s' % (n, ss, NOMBRES[ss])))
        e.append(t)
        extra[2 + n / 100] = (t, 'Diccionario de datos de %s %s' % (ss, NOMBRES[ss]))
    return e, extra
