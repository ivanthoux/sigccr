"""Manual de usuario como documento aparte: convierte manual.md (markdown restringido) en elementos con el formato del Trabajo Final."""
import copy
import os
import re
import struct
from lxml import etree
from contenido import q, texto_de, HERE, clonar_tabla
from j02b import parrafo

XML = '{http://www.w3.org/XML/1998/namespace}space'
WP = 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing'
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PIC = 'http://schemas.openxmlformats.org/drawingml/2006/picture'
IMG_DIR = os.environ.get('MANUAL_IMG', os.path.join(HERE, '..', 'manual', 'img'))
MD = os.environ.get('MANUAL_MD', os.path.join(HERE, '..', 'manual', 'manual.md'))
MAX_W, MAX_H = 5400000, 6120000        # EMU: 15 cm x 17 cm
ORDEN_PPR = ['pStyle', 'keepNext', 'keepLines', 'pageBreakBefore', 'widowControl', 'numPr', 'pBdr', 'shd', 'tabs',
             'spacing', 'ind', 'contextualSpacing', 'jc', 'rPr']
TITULOS_TABLAS = ['Perfiles de usuario', 'Requisitos de acceso', 'Resultados de la evaluación crediticia', 'Reportes de gestión',
                  'Parámetros del negocio', 'Procesos automáticos', 'Estados principales', 'Mensajes frecuentes', 'Glosario']


def desescapar(t):
    return re.sub(r'\\([<>$*_\[\]`])', r'\1', t)


def tokens(t):
    t = desescapar(t)
    out = []
    for m in re.finditer(r'\*\*(.+?)\*\*|\*(.+?)\*|([^*]+|\*)', t):
        if m.group(1) is not None:
            out.append((m.group(1), 'b'))
        elif m.group(2) is not None:
            out.append((m.group(2), 'i'))
        else:
            out.append((m.group(3), ''))
    return out


def _run(modelo_r, texto, fmt):
    r = copy.deepcopy(modelo_r)
    for x in list(r):
        if x.tag != q('rPr'):
            r.remove(x)
    rpr = r.find(q('rPr'))
    if rpr is None:
        rpr = etree.Element(q('rPr'))
        r.insert(0, rpr)
    for f, tag in (('b', 'b'), ('i', 'i')):
        if f in fmt and rpr.find(q(tag)) is None:
            e = etree.Element(q(tag))
            pos = 1 if (len(rpr) and rpr[0].tag == q('rFonts')) else 0
            if tag == 'i' and rpr.find(q('b')) is not None:
                pos = list(rpr).index(rpr.find(q('b'))) + 1
            rpr.insert(pos, e)
    t = etree.SubElement(r, q('t'))
    t.text = texto
    t.set(XML, 'preserve')
    return r


def texto_rico(modelo, texto, prefijo=None):
    """Párrafo con el formato del modelo y los énfasis **negrita** y *cursiva* del markdown."""
    p = copy.deepcopy(modelo)
    for b in list(p.iter(q('bookmarkStart'))) + list(p.iter(q('bookmarkEnd'))):
        b.getparent().remove(b)
    runs = p.findall(q('r'))
    r0 = runs[0]
    for x in runs:
        p.remove(x)
    if prefijo:
        r = _run(r0, prefijo, '')
        etree.SubElement(r, q('tab'))
        p.append(r)
    for tx, fmt in tokens(texto):
        p.append(_run(r0, tx, fmt))
    return p


def ordenar_ppr(ppr):
    hijos = list(ppr)
    for h in hijos:
        ppr.remove(h)
    hijos.sort(key=lambda e: ORDEN_PPR.index(etree.QName(e).localname) if etree.QName(e).localname in ORDEN_PPR else 99)
    for h in hijos:
        ppr.append(h)


def con_ppr(p, **kw):
    ppr = p.find(q('pPr'))
    for tag in ('ind', 'pBdr', 'shd', 'tabs', 'keepNext', 'spacing'):
        if tag in kw:
            for x in ppr.findall(q(tag)):
                ppr.remove(x)
    if 'ind' in kw:
        e = etree.SubElement(ppr, q('ind'))
        for k, v in kw['ind'].items():
            e.set(q(k), str(v))
    if 'tabs' in kw:
        e = etree.SubElement(ppr, q('tabs'))
        t = etree.SubElement(e, q('tab'))
        t.set(q('val'), 'left')
        t.set(q('pos'), str(kw['tabs']))
    if 'borde' in kw:
        b = etree.SubElement(ppr, q('pBdr'))
        l = etree.SubElement(b, q('left'))
        for k, v in (('val', 'single'), ('sz', '18'), ('space', '8'), ('color', '7F7F7F')):
            l.set(q(k), v)
        s = etree.SubElement(ppr, q('shd'))
        for k, v in (('val', 'clear'), ('color', 'auto'), ('fill', 'F2F2F2')):
            s.set(q(k), v)
    if 'spacing' in kw:
        e = etree.SubElement(ppr, q('spacing'))
        for k, v in kw['spacing'].items():
            e.set(q(k), str(v))
    if kw.get('keepNext'):
        etree.SubElement(ppr, q('keepNext'))
    ordenar_ppr(ppr)
    return p


def dim_png(ruta):
    with open(ruta, 'rb') as f:
        h = f.read(24)
    return struct.unpack('>II', h[16:24])


def preparar_png(ruta, destino):
    from PIL import Image
    im = Image.open(ruta)
    if im.width > 1400:
        im = im.resize((1400, round(im.height * 1400 / im.width)), Image.LANCZOS)
    if im.height > im.width * 1.3:            # capturas de página entera: se conserva la parte superior, legible
        im = im.crop((0, 0, im.width, round(im.width * 1.3)))
    im.save(destino, optimize=True)
    return im.size


def anchos(tabla, filas, total=9752):
    """Reparte el ancho según el largo del contenido de cada columna (con un mínimo)."""
    n = len(filas[0])
    pesos = []
    for c in range(n):
        mx = max(len(f[c]) for f in filas)
        med = sum(min(len(f[c]), 80) for f in filas) / len(filas)
        pesos.append(max(10, min(mx, 14) if mx <= 14 else (med + 14)))
    suma = sum(pesos)
    w = [round(total * p / suma) for p in pesos]
    w[-1] += total - sum(w)
    pr = tabla.find(q('tblPr'))
    tw = pr.find(q('tblW'))
    tw.set(q('w'), str(total)); tw.set(q('type'), 'dxa')
    if pr.find(q('tblLayout')) is None:
        lay = etree.Element(q('tblLayout')); lay.set(q('type'), 'fixed')
        tw.addnext(lay)
    for g, x in zip(tabla.find(q('tblGrid')).findall(q('gridCol')), w):
        g.set(q('w'), str(x))
    for tr in tabla.findall(q('tr')):
        for tc, x in zip(tr.findall(q('tc')), w):
            e = tc.find(q('tcPr') + '/' + q('tcW'))
            e.set(q('w'), str(x)); e.set(q('type'), 'dxa')


def contenido(ch, dst):
    h1, h2, h3, cuerpo = ch[326], ch[327], ch[225], ch[320]
    mod_dib, mod_cap = ch[1190], ch[1191]
    t2, t3 = ch[321], ch[311]
    rels_p = os.path.join(dst, 'word/_rels/document.xml.rels')
    rels = open(rels_p, encoding='utf8').read()
    os.makedirs(os.path.join(dst, 'word/media'), exist_ok=True)
    L = open(MD, encoding='utf-8').read().split('\n')
    elems, extra = [], {}
    state = {'img': 0, 'id': 9000, 'h2': '', 'h3': 0, 'tabla': 0}
    i = 0
    rid_n = 0

    def imagen(titulo, nombre):
        nonlocal rels, rid_n
        ruta = os.path.join(IMG_DIR, nombre + '.png')
        if not os.path.exists(ruta):
            raise SystemExit('Falta la captura: ' + ruta)
        rid_n += 1
        rid = 'rIdMn%03d' % rid_n
        fn = 'mn_%s.png' % nombre
        w, h = preparar_png(ruta, os.path.join(dst, 'word/media', fn))
        rels = rels.replace('</Relationships>', '<Relationship Id="%s" Type="%s/image" Target="media/%s"/></Relationships>' % (rid, R, fn))
        cx = MAX_W
        cy = round(cx * h / w)
        if cy > MAX_H:
            cy = MAX_H
            cx = round(cy * w / h)
        state['id'] += 1
        n = state['id']
        p = copy.deepcopy(mod_dib)
        for e in p.iter('{%s}blip' % A):
            e.set('{%s}embed' % R, rid)
        for e in p.iter('{%s}extent' % WP):
            e.set('cx', str(cx)); e.set('cy', str(cy))
        for e in p.iter('{%s}ext' % A):
            if e.get('cx'):
                e.set('cx', str(cx)); e.set('cy', str(cy))
        for e in p.iter('{%s}docPr' % WP):
            e.set('id', str(n)); e.set('name', 'Imagen %d' % n); e.set('descr', titulo)
        for e in p.iter('{%s}cNvPr' % PIC):
            e.set('name', fn)
        state['img'] += 1
        c = copy.deepcopy(mod_cap)
        runs = c.findall(q('r'))
        for k, r in enumerate(runs):
            fc = r.find(q('fldChar'))
            if fc is not None and fc.get(q('fldCharType')) == 'separate':
                runs[k + 1].find(q('t')).text = str(state['img'])
                break
        runs[-1].find(q('t')).text = ': ' + desescapar(titulo)
        runs[-1].find(q('t')).set(XML, 'preserve')
        return [p, c]

    while i < len(L):
        l = L[i]
        if not l.strip():
            i += 1
            continue
        m = re.match(r'^(#{1,3}) (.*)$', l)
        if m:
            nivel, tx = len(m.group(1)), m.group(2).strip()
            if nivel == 1:
                elems.append(parrafo(h1, tx))
            elif nivel == 2:
                state['h2'] = tx.split(' ')[0]
                state['h3'] = 0
                elems.append(parrafo(h2, tx))
            else:
                state['h3'] += 1
                elems.append(parrafo(h3, '%s.%d %s' % (state['h2'], state['h3'], tx)))
            i += 1
            continue
        m = re.match(r'^!\[(.*)\]\((.+)\)\s*$', l)
        if m:
            elems.extend(imagen(m.group(1), m.group(2)))
            i += 1
            continue
        if l.startswith('|'):
            filas = []
            while i < len(L) and L[i].startswith('|'):
                celdas = [desescapar(re.sub(r'\*+', '', c.strip())) for c in L[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?', c) for c in celdas):
                    filas.append(celdas)
                i += 1
            ncol = len(filas[0])
            tabla = clonar_tabla(t2 if ncol == 2 else t3, filas[0], filas[1:])
            anchos(tabla, filas)
            elems.append(tabla)
            titulo = TITULOS_TABLAS[state['tabla']]
            extra[1 + state['tabla'] / 100] = (tabla, titulo)
            state['tabla'] += 1
            continue
        if l.startswith('>'):
            tx = []
            while i < len(L) and L[i].startswith('>'):
                tx.append(L[i][1:].strip())
                i += 1
            p = texto_rico(cuerpo, ' '.join(tx))
            elems.append(con_ppr(p, borde=True, ind={'left': 227, 'right': 113}, spacing={'before': 120, 'after': 120, 'line': 240, 'lineRule': 'auto'}))
            continue
        m = re.match(r'^(\d+\.)\s+(.*)$', l)
        if m:
            p = texto_rico(cuerpo, m.group(2), prefijo=m.group(1))
            elems.append(con_ppr(p, ind={'left': 567, 'hanging': 340}, tabs=567, spacing={'before': 40, 'after': 60, 'line': 240, 'lineRule': 'auto'}))
            i += 1
            continue
        if l.startswith('- '):
            p = texto_rico(cuerpo, l[2:].strip(), prefijo='•')
            elems.append(con_ppr(p, ind={'left': 567, 'hanging': 340}, tabs=567, spacing={'before': 40, 'after': 60, 'line': 240, 'lineRule': 'auto'}))
            i += 1
            continue
        # párrafo común: las líneas siguientes sin marca se unen
        tx = [l.strip()]
        i += 1
        while i < len(L) and L[i].strip() and not re.match(r'^(#|!\[|\||>|\d+\.\s|- )', L[i]):
            tx.append(L[i].strip())
            i += 1
        elems.append(texto_rico(cuerpo, ' '.join(tx)))
    assert state['tabla'] == len(TITULOS_TABLAS), state['tabla']
    open(rels_p, 'w', encoding='utf8').write(rels)
    return elems, extra
