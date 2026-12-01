#!/usr/bin/env python3
"""J09 + J10: v19 -> v20. Uso: j20.py <dir_desempaquetado_v19> <dir_salida> [pages.json]"""
import copy
import json
import os
import re
import shutil
import sys
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
XML = 'http://www.w3.org/XML/1998/namespace'
ns = {'w': W}


def q(t):
    return '{%s}%s' % (W, t)


def E(tag, **attrs):
    e = etree.Element(q(tag))
    for k, v in attrs.items():
        e.set(q(k), v)
    return e


def sub(parent, tag, **attrs):
    e = E(tag, **attrs)
    parent.append(e)
    return e


src, dst = sys.argv[1], sys.argv[2]
pages = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {}
if os.path.exists(dst):
    shutil.rmtree(dst)
shutil.copytree(src, dst)

doc = etree.parse(os.path.join(dst, 'word/document.xml'))
root = doc.getroot()
body = root.find('w:body', ns)
ch = list(body)
txt = lambda e: ''.join(e.itertext())


def style_of(p):
    s = p.find('w:pPr/w:pStyle', ns)
    return s.get(q('val')) if s is not None else ''


# ---------------------------------------------------------------- títulos de tabla (por posición en v19)
TABLAS = {
    260: 'Interesados y usuarios del sistema', 269: 'Marco normativo aplicable al sistema',
    292: 'Actividades del cronograma', 298: 'Contenido de cada iteración de Construcción',
    301: 'Hitos del proyecto', 303: 'Puntos de control', 306: 'Criterios de verificación del hito de Elaboración',
    311: 'Criterios de verificación de los puntos de control', 317: 'Riesgos identificados',
    321: 'Planes preventivos por riesgo', 323: 'Planes correctivos por riesgo',
    425: 'Glosario del negocio (parte 1 de 3)', 427: 'Glosario del negocio (parte 2 de 3)',
    429: 'Glosario del negocio (parte 3 de 3)', 435: 'Criterios de interpretación de las reglas',
    439: 'Parámetros de negocio y valores iniciales', 621: 'Dimensiones de la evaluación crediticia',
    651: 'Participación de los actores internos en los casos de uso',
    654: 'Participación de los actores externos', 659: 'Trazabilidad entre requisitos, objetivos y casos de uso',
    992: 'Valores de las enumeraciones del modelo', 1065: 'Criterios de transformación del modelo de dominio',
    1067: 'Conversión de tipos conceptuales a tipos de SQL Server',
    1165: 'Reglas de negocio garantizadas por la base de datos', 1186: 'Requisitos y decisiones arquitectónicas',
    1192: 'Capas de la arquitectura', 1195: 'Paquetes y rutas del código', 1201: 'Procesos programados',
    1209: 'Contenedores del despliegue', 1215: 'Mecanismos de seguridad por requisito',
    1218: 'Casos de uso arquitectónicamente significativos',
}
ESTADOS = {1000: 'Cuenta de acceso', 1005: 'Línea de crédito', 1011: 'Solicitud de crédito',
           1016: 'Revisión documental', 1023: 'Evaluación crediticia', 1029: 'Cuota', 1035: 'Crédito',
           1040: 'Propuesta de refinanciación', 1045: 'Orden de pago electrónico',
           1051: 'Autorización de devolución de saldo a favor', 1057: 'Campaña crediticia y oferta'}
for k, v in ESTADOS.items():
    TABLAS[k] = 'Transiciones de estado: ' + v
ITER = {1241: (1, 1246), 1281: (2, 1285), 1324: (3, 1328), 1377: (4, 1381)}
for k, (n, k2) in ITER.items():
    TABLAS[k] = 'Clases de diseño de la iteración %d' % n
    TABLAS[k2] = 'Casos de uso y diagramas de secuencia de la iteración %d' % n
# tablas que siguen a un epígrafe «Imagen» con el nombre del subsistema entre comillas
def nombre_ss(k):
    for j in range(k - 1, k - 8, -1):
        t = ''.join(x.text or '' for x in ch[j].iter(q('t')))
        m = re.search(r'[“"](SS-\d+[^”"]*)[”"]', t)
        if t.startswith('Imagen') and m:
            return m.group(1)
    raise SystemExit('sin subsistema para la tabla %d' % k)


for k in (964, 968, 971, 974, 977, 980, 986):
    TABLAS[k] = 'Clases de ' + nombre_ss(k)
for k in (1076, 1085, 1091, 1107, 1123, 1136, 1154):
    TABLAS[k] = 'Tablas de ' + nombre_ss(k)
tabla_elems = {k: ch[k] for k in TABLAS}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import contenido
DOC = os.environ.get('DOC', '')
if DOC:
    import docs_aparte
    _extra = docs_aparte.preparar(DOC, ch, body, dst, ns)
    TABLAS.clear()
    tabla_elems.clear()
else:
    _extra = contenido.aplicar(ch, body, dst, ns)
for _k, (_e, _t) in _extra.items():
    TABLAS[_k] = _t
    tabla_elems[_k] = _e
for k, e in tabla_elems.items():
    assert e.tag == q('tbl'), k

# ---------------------------------------------------------------- J09: niveles de título
MAPA = {'Ttulo1': 'Ttulo1', 'Ttulo2': 'Ttulo1', 'Ttulo3': 'Ttulo2', 'Ttulo4': 'Ttulo3', 'Ttulo5': 'Ttulo4'}
for ps in root.iter(q('pStyle')):
    v = ps.get(q('val'))
    if v in MAPA:
        ps.set(q('val'), MAPA[v])

# el párrafo que cierra el campo TOC y el que lo precede no son títulos
toc_ini = next(i for i, e in enumerate(ch) if e.tag == q('p') and style_of(e) == 'TDC1')
toc_fin = next(i for i, e in enumerate(ch) if i > toc_ini and e.tag == q('p') and style_of(e) not in ('TDC1', 'TDC2', 'TDC3', 'TDC4', 'TDC5'))
for e in ch[toc_ini:toc_fin]:
    body.remove(e)
cierre = ch[toc_fin]                      # lleva el fldChar end del TOC (v19: estilo Título 1 vacío)
ppr = cierre.find('w:pPr', ns)
for c in list(ppr):
    ppr.remove(c)
sub(ppr, 'spacing', before='0', after='0')

niveles = {'Ttulo1', 'Ttulo2', 'Ttulo3', 'Ttulo4'}
for p in list(root.iter(q('p'))):
    if style_of(p) in niveles and not txt(p).strip():
        ppr = p.find('w:pPr', ns)
        ps = ppr.find('w:pStyle', ns)
        ppr.remove(ps)                    # título vacío: queda como párrafo normal
# formato directo de los títulos del cuerpo: lo define el estilo
for p in body.findall('w:p', ns):
    if style_of(p) in niveles:
        ppr = p.find('w:pPr', ns)
        for t in ('spacing', 'jc', 'keepNext', 'rPr'):
            for x in ppr.findall('w:' + t, ns):
                ppr.remove(x)
        for r in p.findall('w:r', ns):
            rp = r.find('w:rPr', ns)
            if rp is not None:
                r.remove(rp)

# ---------------------------------------------------------------- estilos
sty = etree.parse(os.path.join(dst, 'word/styles.xml'))
sroot = sty.getroot()


def estilo(id_):
    return next(s for s in sroot.findall('w:style', ns) if s.get(q('styleId')) == id_)


def definir(id_, sz, antes, desp, keep=True, bold=True, szcs=None):
    s = estilo(id_)
    for t in ('pPr', 'rPr'):
        for x in s.findall('w:' + t, ns):
            s.remove(x)
    pp = sub(s, 'pPr')
    if keep:
        sub(pp, 'keepNext')
        sub(pp, 'keepLines')
    sub(pp, 'spacing', before=str(antes), after=str(desp), line='240', lineRule='auto')
    sub(pp, 'outlineLvl', val=str(int(id_[-1]) - 1))
    rp = sub(s, 'rPr')
    sub(rp, 'rFonts', eastAsia='Times New Roman', cs='Times New Roman')
    if bold:
        sub(rp, 'b')
        sub(rp, 'bCs')
    sub(rp, 'sz', val=str(sz))
    sub(rp, 'szCs', val=str(szcs or sz))
    sub(rp, 'lang', eastAsia='es-AR')


definir('Ttulo1', 32, 360, 240)
definir('Ttulo2', 26, 280, 120)
definir('Ttulo3', 22, 200, 100)
definir('Ttulo4', 18, 120, 0)


def estilo_nuevo(id_, nombre, base, ppr_xml, rpr_xml, sig=None):
    s = E('style', type='paragraph', styleId=id_)
    sub(s, 'name', val=nombre)
    sub(s, 'basedOn', val=base)
    if sig:
        sub(s, 'next', val=sig)
    sub(s, 'uiPriority', val='35')
    sub(s, 'unhideWhenUsed')
    sub(s, 'qFormat')
    s.append(etree.fromstring('<w:pPr xmlns:w="%s">%s</w:pPr>' % (W, ppr_xml)))
    s.append(etree.fromstring('<w:rPr xmlns:w="%s">%s</w:rPr>' % (W, rpr_xml)))
    sroot.append(s)


estilo_nuevo('Descripcin', 'caption', 'Normal',
             '<w:spacing w:before="0" w:after="200" w:line="240" w:lineRule="auto"/><w:jc w:val="center"/>',
             '<w:b/><w:bCs/><w:sz w:val="16"/><w:szCs w:val="16"/>', 'Normal')
estilo_nuevo('Tabladeilustraciones', 'table of figures', 'Normal',
             '<w:tabs><w:tab w:val="right" w:leader="dot" w:pos="9742"/></w:tabs><w:spacing w:after="40"/>',
             '<w:sz w:val="20"/><w:szCs w:val="20"/>')
estilo_nuevo('TtulondiceJ', 'Título de índice', 'Normal',
             '<w:keepNext/><w:spacing w:before="0" w:after="240"/>',
             '<w:b/><w:bCs/><w:sz w:val="32"/><w:szCs w:val="32"/>', 'Normal')
sty.write(os.path.join(dst, 'word/styles.xml'), xml_declaration=True, encoding='UTF-8', standalone=True)

# ---------------------------------------------------------------- J10: epígrafes
ids = [int(b.get(q('id'))) for b in root.iter(q('bookmarkStart'))]
sig_id = [max(ids) + 1]


def bookmark(p, nombre):
    """Rodea el contenido del párrafo con un marcador y lo devuelve."""
    i = sig_id[0]
    sig_id[0] += 1
    ini = E('bookmarkStart', id=str(i), name=nombre)
    fin = E('bookmarkEnd', id=str(i))
    pos = 1 if p.find('w:pPr', ns) is not None else 0
    p.insert(pos, ini)
    p.append(fin)
    return nombre


def campo_seq(nombre):
    """Párrafo de epígrafe: «<nombre> N: título» con el número como campo SEQ."""
    def run(texto=None, fld=None, instr=None):
        r = E('r')
        if texto is not None:
            t = sub(r, 't')
            t.text = texto
            t.set('{%s}space' % XML, 'preserve')
        if fld:
            sub(r, 'fldChar', fldCharType=fld)
        if instr:
            it = sub(r, 'instrText')
            it.text = instr
            it.set('{%s}space' % XML, 'preserve')
        return r
    return run


figuras = []                             # (n, título, párrafo)
for p in body.iter(q('p')):
    if any('SEQ Imagen' in (i.text or '') for i in p.iter(q('instrText'))):
        ppr = p.find('w:pPr', ns)
        for c in list(ppr):
            ppr.remove(c)
        sub(ppr, 'pStyle', val='Descripcin')
        for r in p.findall('w:r', ns):
            rp = r.find('w:rPr', ns)
            if rp is not None:
                r.remove(rp)
        t = ''.join(x.text or '' for x in p.iter(q('t')))
        m = re.match(r'\s*Imagen\s*(\d+)\s*:\s*(.*)', t, re.S)
        figuras.append((int(m.group(1)), m.group(2).strip(), p))
assert [f[0] for f in figuras] == list(range(1, len(figuras) + 1)), 'numeración de imágenes'
for n, _, p in figuras:
    bookmark(p, '_TocImg%03d' % n)

tablas = []
for n, k in enumerate(sorted(TABLAS), 1):
    tb = tabla_elems[k]
    cap = E('p')
    pp = sub(cap, 'pPr')
    sub(pp, 'pStyle', val='Descripcin')
    sub(pp, 'keepNext')
    sub(pp, 'spacing', before='120', after='80')
    mk = campo_seq('Tabla')
    cap.append(mk('Tabla '))
    cap.append(mk(fld='begin'))
    cap.append(mk(instr=' SEQ Tabla \\* ARABIC '))
    cap.append(mk(fld='separate'))
    cap.append(mk(str(n)))
    cap.append(mk(fld='end'))
    cap.append(mk(': ' + TABLAS[k]))
    tb.addprevious(cap)
    bookmark(cap, '_TocTab%03d' % n)
    tablas.append((n, TABLAS[k], cap))

# ---------------------------------------------------------------- tabla de contenido e índices
def pagina(clave):
    return str(pages.get(clave, '0'))


def entrada(estilo_id, texto, ancla, clave, primero=None, ultimo=None):
    p = E('p')
    pp = sub(p, 'pPr')
    sub(pp, 'pStyle', val=estilo_id)
    tabs = sub(pp, 'tabs')
    sub(tabs, 'tab', val='right', leader='dot', pos='9742')
    if primero:
        r = sub(p, 'r')
        sub(r, 'fldChar', fldCharType='begin')
        r = sub(p, 'r')
        it = sub(r, 'instrText')
        it.text = primero
        it.set('{%s}space' % XML, 'preserve')
        r = sub(p, 'r')
        sub(r, 'fldChar', fldCharType='separate')
    h = sub(p, 'hyperlink', anchor=ancla, history='1')
    r = sub(h, 'r')
    t = sub(r, 't')
    t.text = texto
    t.set('{%s}space' % XML, 'preserve')
    r = sub(h, 'r')
    sub(r, 'tab')
    r = sub(h, 'r')
    sub(r, 'fldChar', fldCharType='begin')
    r = sub(h, 'r')
    it = sub(r, 'instrText')
    it.text = ' PAGEREF %s \\h ' % ancla
    it.set('{%s}space' % XML, 'preserve')
    r = sub(h, 'r')
    sub(r, 'fldChar', fldCharType='separate')
    r = sub(h, 'r')
    t = sub(r, 't')
    t.text = pagina(clave)
    r = sub(h, 'r')
    sub(r, 'fldChar', fldCharType='end')
    if ultimo:
        r = sub(p, 'r')
        sub(r, 'fldChar', fldCharType='end')
    return p


def titulo(texto, salto=False):
    p = E('p')
    pp = sub(p, 'pPr')
    sub(pp, 'pStyle', val='TtulondiceJ')
    if salto:
        sub(pp, 'pageBreakBefore')
    r = sub(p, 'r')
    t = sub(r, 't')
    t.text = texto
    return p


def salto():
    p = E('p')
    r = sub(p, 'r')
    sub(r, 'br', type='page')
    return p


# títulos del documento, en orden, con sus marcadores
titulos = []
for p in root.iter(q('p')):
    s = style_of(p)
    if s in niveles and txt(p).strip():
        nivel = int(s[-1])
        ancla = None
        for b in p.findall('w:bookmarkStart', ns):
            if b.get(q('name')).startswith('_Toc'):
                ancla = b.get(q('name'))
                break
        if ancla is None:
            ancla = bookmark(p, '_TocH%04d' % (len(titulos) + 1))
        titulos.append((nivel, txt(p).strip(), ancla))

nuevos = []
toc = []
for i, (nivel, t, a) in enumerate(titulos):
    toc.append(entrada('TDC%d' % nivel, t, a, 'H|' + a,
                       primero=' TOC \\o "1-4" \\h \\z \\u ' if i == 0 else None))
nuevos.append(titulo('Índice general', salto=not DOC))
nuevos += toc
cierre.addprevious(nuevos[0])
for e in nuevos[1:]:
    cierre.addprevious(e)
# el campo del TOC se cierra en el párrafo «cierre» (ya trae su fldChar end)

post = [salto(), titulo('Índice de figuras')] if figuras else []
for i, (n, t, p) in enumerate(figuras):
    post.append(entrada('Tabladeilustraciones', 'Imagen %d: %s' % (n, t), '_TocImg%03d' % n, 'I|%d' % n,
                        primero=' TOC \\h \\z \\c "Imagen" ' if i == 0 else None, ultimo=(i == len(figuras) - 1)))
post += [titulo('Índice de tablas', salto=True)]
for i, (n, t, p) in enumerate(tablas):
    post.append(entrada('Tabladeilustraciones', 'Tabla %d: %s' % (n, t), '_TocTab%03d' % n, 'T|%d' % n,
                        primero=' TOC \\h \\z \\c "Tabla" ' if i == 0 else None, ultimo=(i == len(tablas) - 1)))
ref = cierre
for e in post:
    ref.addnext(e)
    ref = e


# ---------------------------------------------------------------- J11/J12: resumen y numeración de los preliminares
RESUMEN = [
    'El Sistema Integral de Gestión de Créditos, Cobranzas y Refinanciación (SIG-CCR) es una aplicación web que centraliza el ciclo de vida de los '
    'créditos de una prestadora no financiera: alta y legajo de clientes, líneas de crédito versionadas, solicitudes con evaluación automática y '
    'estructuración de alternativas de pago, otorgamiento y liquidación, caja y cobranzas, cálculo diario de punitorios, refinanciación, campañas, '
    'reportes y mantenimiento. Tiene un panel administrativo para el personal y un portal de autogestión para los clientes.',
    'El proyecto se desarrolló con el Proceso Unificado (UP/RUP) en cuatro iteraciones de Construcción y una Transición, con una arquitectura MVC en capas '
    'sobre CodeIgniter 4, SQL Server 2022 y Bootstrap 5, ejecutada en contenedores Docker. El análisis reúne 19 requisitos funcionales, 17 no funcionales, '
    '86 reglas de negocio y 108 casos de uso agrupados en 11 subsistemas; el modelo de datos tiene 86 tablas.',
    'La verificación combina 30 casos de referencia del motor financiero con coincidencia al centavo, 484 pruebas unitarias y de rutas, 3.382 pruebas de '
    'integración contra SQL Server, 254 casos de punta a punta, pruebas de rendimiento, usabilidad y seguridad (OWASP ASVS 5.0 nivel 1 y Ley 25.326) y un '
    'despliegue en un servidor limpio, con una cobertura de líneas del 89,1 %. La versión 1.0.0 se entregó el 30/11/2026.',
]
def parr(texto, negrita=False, centro=False):
    p = E('p')
    pp = sub(p, 'pPr')
    sub(pp, 'spacing', after='160', line='276', lineRule='auto')
    sub(pp, 'jc', val='center' if centro else 'both')
    r = sub(p, 'r')
    if negrita:
        rp = sub(r, 'rPr')
        sub(rp, 'b')
    t = sub(r, 't')
    t.text = texto
    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    return p
res = ([titulo('Resumen')] + [parr(x) for x in RESUMEN]) if not DOC else []
kw = E('p'); kpp = sub(kw, 'pPr'); sub(kpp, 'jc', val='both')
r1 = sub(kw, 'r'); sub(sub(r1, 'rPr'), 'b'); tk = sub(r1, 't'); tk.text = 'Palabras clave: '; tk.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
r2 = sub(kw, 'r'); t2 = sub(r2, 't')
t2.text = 'gestión de créditos, cobranzas, refinanciación, amortización francesa, Proceso Unificado, CodeIgniter 4, SQL Server.'
if not DOC:
    res.append(kw)
for e_ in res:
    nuevos[0].addprevious(e_)

# salto de sección: preliminares (números romanos) y cuerpo (arábigos desde el capítulo 1)
brk = ref.getnext()
assert brk is not None and brk.find('.//w:br', ns) is not None, 'no se encontró el salto previo al capítulo 1'
for hijo in list(brk):
    brk.remove(hijo)
pp = sub(brk, 'pPr')
sect = sub(pp, 'sectPr')
sub(sect, 'headerReference', type='default').set(q('id').replace('}w', '}r') if False else '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id', 'rId91')
h1 = sub(sect, 'headerReference', type='first'); h1.set('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id', 'rIdHdrPre')
f1 = sub(sect, 'footerReference', type='default'); f1.set('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id', 'rIdFtPre')
sub(sect, 'type', val='nextPage')
sub(sect, 'pgSz', w='11906', h='16838', code='9')
sub(sect, 'pgMar', top='1440', right='1077', bottom='1440', left='1077', header='0', footer='0', gutter='0')
sub(sect, 'pgNumType', fmt='lowerRoman', start='1')
sub(sect, 'titlePg')
# el primer salto de sección del cuerpo reinicia la numeración en 1
sig = [x for x in root.iter(q('sectPr')) if x is not sect]
pm = sig[0].find('w:pgMar', ns)
png = E('pgNumType', start='1', fmt='decimal')
pm.addnext(png)

doc.write(os.path.join(dst, 'word/document.xml'), xml_declaration=True, encoding='UTF-8', standalone=True)
json.dump({'titulos': titulos, 'figuras': [(n, t) for n, t, _ in figuras], 'tablas': [(n, t) for n, t, _ in tablas]},
          open(os.environ.get('ESTRUCTURA', os.path.join(dst, '..', 'estructura.json')), 'w'), ensure_ascii=False)
print('titulos', len(titulos), 'figuras', len(figuras), 'tablas', len(tablas))

# ---------------------------------------------------------------- pies y encabezados nuevos
W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
wd = os.path.join(dst, 'word')
f_main = etree.parse(os.path.join(wd, 'footer1.xml'))
rr = f_main.getroot()
runs = list(rr.iter('{%s}r' % W_NS))
def instr(r):
    i = r.find('{%s}instrText' % W_NS)
    return i.text if i is not None else None
k = next(i for i, r in enumerate(runs) if instr(r) == 'NUMPAGES')
# k-1 = begin, k = instrText, k+1 = separate, k+2 = resultado, k+3 = end
total = str(pages.get('TOTAL', 0))
runs[k + 2].find('{%s}t' % W_NS).text = total
for r in (runs[k - 1], runs[k], runs[k + 1], runs[k + 3]):
    r.getparent().remove(r)
f_main.write(os.path.join(wd, 'footer1.xml'), xml_declaration=True, encoding='UTF-8', standalone=True)
f_pre = etree.parse(os.path.join(wd, 'footer1.xml'))
rp = f_pre.getroot()
runs = list(rp.iter('{%s}r' % W_NS))
j = next(i for i, r in enumerate(runs) if (r.find('{%s}t' % W_NS) is not None and r.find('{%s}t' % W_NS).text == ' de '))
for r in runs[j:]:
    r.getparent().remove(r)
f_pre.write(os.path.join(wd, 'footer3.xml'), xml_declaration=True, encoding='UTF-8', standalone=True)
shutil.copy(os.path.join(wd, 'header1.xml'), os.path.join(wd, 'header3.xml'))
shutil.copy(os.path.join(wd, '_rels/header1.xml.rels'), os.path.join(wd, '_rels/header3.xml.rels'))
rels = os.path.join(wd, '_rels/document.xml.rels')
x = open(rels, encoding='utf-8').read()
x = x.replace('</Relationships>',
    '<Relationship Id="rIdFtPre" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer3.xml"/>'
    '<Relationship Id="rIdHdrPre" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header3.xml"/></Relationships>')
open(rels, 'w', encoding='utf-8').write(x)
ct = os.path.join(dst, '[Content_Types].xml')
x = open(ct, encoding='utf-8').read()
x = x.replace('</Types>',
    '<Override PartName="/word/footer3.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>'
    '<Override PartName="/word/header3.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/></Types>')
open(ct, 'w', encoding='utf-8').write(x)
