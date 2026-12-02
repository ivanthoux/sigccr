"""Cierre de la Construcción (J08) y evaluación de las iteraciones (J02): ediciones sobre la v19 original.
aplicar(ch, body, dst, ns) -> {clave: (tabla, título)} para los epígrafes de las tablas nuevas."""
import copy
import os
import re
import shutil
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
q = lambda t: '{%s}%s' % (W, t)
HERE = os.path.dirname(os.path.abspath(__file__))


def poner_texto(tc, texto):
    """Deja en la celda un único párrafo con el formato de su primer run y el texto dado."""
    ps = tc.findall(q('p'))
    for p in ps[1:]:
        tc.remove(p)
    p = ps[0]
    runs = p.findall(q('r'))
    r = runs[0]
    for x in runs[1:]:
        p.remove(x)
    for x in list(r):
        if x.tag != q('rPr'):
            r.remove(x)
    t = etree.SubElement(r, q('t'))
    t.text = texto
    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    for k in p.findall(q('pPr') + '/' + q('keepNext')):
        pass


def texto_de(e):
    return ''.join(x.text or '' for x in e.iter(q('t')))


def clonar_tabla(tbl, encabezado, filas):
    t = copy.deepcopy(tbl)
    rows = t.findall(q('tr'))
    cab, plantilla = rows[0], rows[1]
    for r in rows[1:]:
        t.remove(r)
    for tc, txt in zip(cab.findall(q('tc')), encabezado):
        poner_texto(tc, txt)
    for fila in filas:
        r = copy.deepcopy(plantilla)
        for tc, txt in zip(r.findall(q('tc')), fila):
            poner_texto(tc, txt)
        t.append(r)
    # sin keepNext en las celdas de datos: las filas largas no deben arrastrar la tabla entera a otra página
    for tc in t.iter(q('tc')):
        pass
    for kn in [k for r in t.findall(q('tr'))[1:] for k in r.iter(q('keepNext'))]:
        kn.getparent().remove(kn)
    return t


def parrafo(modelo, texto):
    p = copy.deepcopy(modelo)
    runs = p.findall(q('r'))
    for x in runs[1:]:
        p.remove(x)
    r = runs[0]
    for x in list(r):
        if x.tag != q('rPr'):
            r.remove(x)
    t = etree.SubElement(r, q('t'))
    t.text = texto
    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    return p


def fila_tabla(tbl, n):
    return tbl.findall(q('tr'))[n]


def celda(tbl, fila, col):
    return fila_tabla(tbl, fila).findall(q('tc'))[col]


def _ppr_img_id(body):
    ids = [int(x) for x in re.findall(r'docPr id="(\d+)"', etree.tostring(body).decode())]
    return max(ids) + 1


def j07(ch, body, dst, ns):
    """J07: figuras de las vistas de implementación y de procesos, y ajustes de la tabla de paquetes (4.4.3)."""
    ARQ = {'wp': 'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing',
           'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
           'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
    assert texto_de(ch[1191]).startswith('Imagen 57'), 'epígrafe de la vista lógica'
    assert texto_de(ch[1194]).startswith('El código sigue la estructura'), '4.4.3'
    assert texto_de(ch[1202]).startswith('Todos los comandos heredan'), '4.4.4'
    t55 = ch[1195]
    assert texto_de(celda(t55, 0, 0)).startswith('Ruta'), 'tabla 55'
    mod_dib, mod_cap = ch[1190], ch[1191]

    # relaciones y archivos
    rels_p = os.path.join(dst, 'word/_rels/document.xml.rels')
    rels = open(rels_p, encoding='utf8').read()
    for rid, f in (('rIdJ07a', 'j07_impl.png'), ('rIdJ07b', 'j07_proc.png')):
        shutil.copy(os.path.join(HERE, f), os.path.join(dst, 'word/media', f))
        rels = rels.replace('</Relationships>', '<Relationship Id="%s" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/%s"/></Relationships>' % (rid, f))
    open(rels_p, 'w', encoding='utf8').write(rels)

    def dibujo(rid, ancho_px, alto_px, nombre, descr):
        p = copy.deepcopy(mod_dib)
        cx = 6126480
        cy = round(cx * alto_px / ancho_px)
        n = _ppr_img_id(body)
        for blip in p.iter('{%s}blip' % ARQ['a']):
            blip.set('{%s}embed' % ARQ['r'], rid)
        for e in p.iter('{%s}extent' % ARQ['wp']):
            e.set('cx', str(cx)); e.set('cy', str(cy))
        for e in p.iter('{%s}ext' % ARQ['a']):
            if e.get('cx'):
                e.set('cx', str(cx)); e.set('cy', str(cy))
        for e in p.iter('{%s}docPr' % ARQ['wp']):
            e.set('id', str(n)); e.set('name', nombre); e.set('descr', descr)
        for e in p.iter('{http://schemas.openxmlformats.org/drawingml/2006/picture}cNvPr'):
            e.set('id', str(n)); e.set('name', nombre)
        return p

    def epigrafe(titulo):
        p = copy.deepcopy(mod_cap)
        runs = p.findall(q('r'))
        t = runs[-1].find(q('t'))
        t.text = ': ' + titulo
        return p

    # 4.4.3: texto, figura y epígrafe antes de la tabla de paquetes
    txt_a = parrafo(ch[1194],
                    'El diagrama siguiente muestra los paquetes del código y sus dependencias. Los controladores y los comandos solo '
                    'invocan servicios; los servicios usan las bibliotecas de reglas puras, los adaptadores de integración y el '
                    'Query Builder de CodeIgniter; y las bibliotecas no dependen del framework, de la base de datos ni de los '
                    'servicios (D-15). Cada paquete corresponde a una carpeta de app/ y la tabla siguiente detalla su contenido.')
    d1 = dibujo('rIdJ07a', 2948, 3432, 'Vista de implementación', 'Paquetes del código y sus dependencias')
    c1 = epigrafe('Vista de implementación: paquetes del código y sus dependencias')
    ref = ch[1194]
    for e in (txt_a, d1, c1):
        ref.addnext(e)
        ref = e

    # 4.4.4: texto, figura y epígrafe después de la explicación de la clase base
    txt_b = parrafo(ch[1202],
                    'El diagrama siguiente resume cómo se reparte el trabajo entre las peticiones web y los procesos programados. Las '
                    'operaciones que dependen de un servicio externo lento dejan su pedido en una bandeja de la base de datos y un '
                    'comando lo toma a los pocos minutos; los demás procesos corren por calendario y leen el estado de la base.')
    d2 = dibujo('rIdJ07b', 2948, 3652, 'Vista de procesos', 'Bandejas y procesos programados')
    c2 = epigrafe('Vista de procesos: bandejas y comandos programados')
    ref = ch[1202]
    for e in (txt_b, d2, c2):
        ref.addnext(e)
        ref = e

    # tabla 55: contenido real del código
    def fila_de(prefijo):
        for tr in t55.findall(q('tr')):
            if texto_de(tr.findall(q('tc'))[0]).startswith(prefijo):
                return tr
        raise AssertionError(prefijo)
    poner_texto(fila_de('app/Filters').findall(q('tc'))[1],
                'AuthFilter, PermisoFilter, LimiteIntentosFilter, MantenimientoPortalFilter, RestauracionFilter (modo mantenimiento '
                'mientras se restaura una copia) y BusquedaPostFilter (búsquedas con DNI, CUIT o CUIL por POST), además de los '
                'filtros nativos csrf, secureheaders y forcehttps.')
    poner_texto(fila_de('app/Services').findall(q('tc'))[1],
                'Servicios de negocio, un paquete por subsistema: Acceso, Usuarios, Clientes, Lineas, Solicitudes, Fondos, Caja, '
                'Cartera, Portal, Campanas, Reportes, Mantenimiento y Comunes.')
    c = fila_de('app/Libraries').findall(q('tc'))[1]
    poner_texto(c, 'Dieciséis áreas de reglas puras. Finanzas: motor financiero (Decimal, AmortizacionFrancesa, Punitorios, '
                   'CapacidadPago, Tasas, Refinanciacion, CalendarioHabil, Imputador…). Alertas, Auditoria, Caja, Campanas, Cartera, '
                   'Clientes, Comunicaciones, Copias, Evaluacion, Lineas, Portal, Reportes, Seguridad, Solicitudes y Validacion: '
                   'reglas de cada área. Ninguna depende del framework ni de la base (D-15).')
    poner_texto(fila_de('app/Adapters').findall(q('tc'))[1],
                'Interfaces de integración con su simulador (InformacionCrediticia, Padron, Pasarela y Comunicaciones) y adaptadores '
                'reales para la Central de Deudores y el padrón (Bcra) y el correo (Smtp). La pasarela de pagos solo tiene '
                'simulador. Fabrica elige la implementación según la configuración.')


MAPA_IMG = {54: 66, 55: 67, 56: 69, 57: 71, 58: 74, 59: 76, 60: 77, 61: 78, 62: 79, 63: 80, 64: 82, 65: 84, 66: 85, 67: 88,
            68: 91, 69: 93, 70: 95, 71: 96, 72: 99, 73: 100, 74: 102, 75: 103, 76: 106, 77: 108, 78: 110, 79: 112, 80: 115,
            81: 117, 82: 120, 83: 124, 84: 127, 85: 129, 86: 132, 87: 134}


def j13(ch, body, dst, ns):
    """Figuras 57 (vista lógica) y CU-52 corregidas, 4.4.6 sin PertenenciaClienteFilter y referencias «Imagen N» de las tablas 4.5."""
    for viejo, nuevo in (('v19_056.png', 'logica_nueva.png'), ('v19_121.png', 'cu52_1_nueva.png')):
        shutil.copy(os.path.join(HERE, nuevo), os.path.join(dst, 'word/media', viejo))
    # el CU-52 nuevo tiene otra proporción: se ajusta la altura del dibujo (ancho fijo)
    ARQ_WP = '{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent'
    ARQ_A = '{http://schemas.openxmlformats.org/drawingml/2006/main}ext'
    n = 0
    for e in ch:
        if e.tag == q('p') and any('SEQ Imagen' in (x.text or '') for x in e.iter(q('instrText'))):
            n += 1
        if e.tag == q('p') and any(b.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed') == 'rIdV19_121'
                                   for b in e.iter('{http://schemas.openxmlformats.org/drawingml/2006/main}blip')):
            for x in list(e.iter(ARQ_WP)) + [y for y in e.iter(ARQ_A) if y.get('cx')]:
                x.set('cy', str(round(int(x.get('cx')) * 2937 / 3528)))
    # 4.4.6
    hecho = False
    for tc in body.iter(q('tc')):
        if 'PertenenciaClienteFilter' in texto_de(tc):
            poner_texto(tc, 'Cada ruta declara el permiso que exige y PermisoFilter lo verifica contra los permisos del rol, cargados en la '
                            'sesión. En el portal, el cliente es siempre el de la sesión (filtro auth:portal) y los servicios comprueban '
                            'que cada identificador recibido pertenezca a ese cliente; los intentos rechazados se auditan.')
            hecho = True
    assert hecho, '4.4.6'
    # referencias de las tablas 4.5 (columna «Diagrama»)
    cuenta = 0
    for tbl in body.iter(q('tbl')):
        for tr in tbl.findall(q('tr')):
            tcs = tr.findall(q('tc'))
            if len(tcs) == 3 and re.fullmatch(r'Imagen \d+', texto_de(tcs[1]).strip()):
                viejo = int(texto_de(tcs[1]).split()[1])
                poner_texto(tcs[1], 'Imagen %d' % MAPA_IMG[viejo])
                cuenta += 1
    assert cuenta == 66, cuenta


def _texto_epigrafe(t):
    """Versión corta del título de un epígrafe de imagen: tipo, sujeto y «diagrama x de y»."""
    t = t.strip()
    m = re.match(r'^Diagrama entidad-relación del subsistema "([^"]+)"(?: \((?!diagrama)[^)]*\))?( \(diagrama \d+ de \d+\))?\. Tablas: .*$', t)
    if m:
        return 'Diagrama entidad-relación de %s%s' % (m.group(1), m.group(2) or '')
    m = re.match(r'^(Diagrama de casos de uso|Modelo de dominio) del subsistema [“"]([^”"]+)[”"]$', t)
    if m:
        return '%s de %s' % (m.group(1), m.group(2))
    if t.startswith('Diagrama de secuencia de CU-'):
        t = re.sub(r'\((?:patrón de [^,;)]*)(?:, (diagrama \d+ de \d+))?(?:; los demás diagramas, en [\d.]+)?\)',
                   lambda x: '(%s)' % x.group(1) if x.group(1) else '', t)
        t = re.sub(r'; los demás diagramas, en [\d.]+\)', ')', t)
        t = re.sub(r'^(Diagrama de secuencia de CU-\d+ [^:(]+?): [^(]+?( \(diagrama)', r'\1\2', t)
        t = re.sub(r'^(Diagrama de secuencia de CU-\d+ [^:(]+?): [^(]+$', r'\1', t)
        t = re.sub(r'\s+', ' ', t).replace(' )', ')').strip()
    return t


def acortar_epigrafes(body):
    """Acorta los epígrafes de las imágenes: son los que alimentan la tabla de ilustraciones."""
    for p in body.iter(q('p')):
        if not any('SEQ Imagen' in (i.text or '') for i in p.iter(q('instrText'))):
            continue
        runs = p.findall(q('r'))
        fin = next(i for i, r in enumerate(runs) if (r.find(q('fldChar')) is not None
                                                      and r.find(q('fldChar')).get(q('fldCharType')) == 'end'))
        resto = runs[fin + 1:]
        txt = ''.join(texto_de(r) for r in resto)
        m = re.match(r'^\s*:\s*(.*)$', txt, re.S)
        assert m, txt[:40]
        nuevo = ': ' + _texto_epigrafe(m.group(1))
        primero = next(r for r in resto if r.find(q('t')) is not None)
        primero.find(q('t')).text = nuevo
        primero.find(q('t')).set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        for r in resto:
            if r is not primero:
                p.remove(r)


def renumerar_imagenes(body):
    """Pone en cada epígrafe «Imagen N» el número que le corresponde por su posición (los campos SEQ lo recalculan en Word)."""
    n = 0
    for p in body.iter(q('p')):
        if any('SEQ Imagen' in (i.text or '') for i in p.iter(q('instrText'))):
            n += 1
            runs = p.findall(q('r'))
            for i, r in enumerate(runs):
                fc = r.find(q('fldChar'))
                if fc is not None and fc.get(q('fldCharType')) == 'separate':
                    t = runs[i + 1].find(q('t'))
                    t.text = str(n)
                    break


def aplicar(ch, body, dst, ns):
    # ----- verificación de que las posiciones de la v19 son las esperadas
    assert texto_de(ch[295]).startswith('La tercera replanificación'), 'párrafo 295'
    assert texto_de(ch[309]).startswith('Cumplimiento de los controles'), 'párrafo 309'
    assert texto_de(ch[312]).startswith('2.2.3'), 'título 2.2.3'
    t292, t298, t301, t311 = ch[292], ch[298], ch[301], ch[311]
    assert texto_de(celda(t292, 10, 1)).startswith('Construcción, iteración 4')
    assert texto_de(celda(t298, 4, 0)).startswith('Iteración 4')

    # ----- tabla de actividades (2.2): fechas reales y estado
    def fijar(fila, ini=None, fin=None, dias=None, estado=None):
        for col, v in ((2, ini), (3, fin), (4, dias), (6, estado)):
            if v is not None:
                poner_texto(celda(t292, fila, col), v)
    fijar(7, '28/10/2026', '29/10/2026', '2', 'Finalizada')
    fijar(10, '12/11/2026', '16/11/2026', '5', 'Finalizada')
    fijar(11, '17/11/2026', '29/11/2026', '13', 'Finalizada')
    fijar(12, '30/11/2026', '30/11/2026', '1', 'Finalizada')
    # ----- contenido de cada iteración: fechas reales
    poner_texto(celda(t298, 1, 0), 'Iteración 1 (28/10 – 29/10)')
    poner_texto(celda(t298, 4, 0), 'Iteración 4 (12/11 – 16/11)')
    # ----- hitos: Fin de Construcción
    c = celda(t301, 3, 2)
    assert 'Capacidad operativa inicial' in texto_de(c)
    poner_texto(c, texto_de(c).rstrip() + ' Cumplido el 16/11/2026 (v0.5.0).')
    c = celda(t301, 4, 2)
    assert 'Versión del producto' in texto_de(c)
    poner_texto(c, texto_de(c).rstrip() + ' Cumplido el 30/11/2026 (v1.0.0), sin el despliegue en el servidor de la entidad (2.5.2).')

    # ----- cierre anticipado de la iteración 4
    nuevo = parrafo(ch[295],
                    'La iteración 4 finalizó el 16/11/2026, con su prueba funcional y la batería de punta a punta aprobadas '
                    '(v0.5.0), catorce días antes del 30/11 previsto para el hito Fin de Construcción (2.2.2). Desde el 17/11 el '
                    'proyecto está en la fase de Transición, que incorpora además las observaciones de la cátedra del 18/11 '
                    '(D-55 a D-58), la verificación de seguridad y de protección de datos (D-63 y D-64) y los casos de uso '
                    'CU-106 a CU-108, asignados a la iteración 4 y construidos en esa fase. Se mantuvo el alcance completo: la '
                    'Transición terminó el 29/11/2026 y la entrega se adelantó al 30/11/2026, nueve días antes de la fecha límite.')
    ch[295].addnext(nuevo)

    # ----- evaluación del hito Fin de Construcción y de las iteraciones (después de la tabla de los controles 1 a 3)
    extra = {}
    ref = t311
    cab = parrafo(ch[309], 'Cumplimiento del hito Fin de Construcción')
    txt1 = parrafo(ch[310],
                   'La iteración 4 se cerró el 16/11/2026 con la prueba funcional manual de los cuatro bloques y la batería de '
                   'punta a punta, ejecutada sobre SQL Server al cierre de la iteración (D-41). El hito estaba previsto para el '
                   '30/11/2026.')
    tA = clonar_tabla(t311, ['Criterio', 'Evidencia', 'Resultado'], [
        ['Subsistemas implementados',
         'SS-01 a SS-11 construidos en las iteraciones 1 a 4. Al 16/11 estaban implementados 105 de los 108 casos de uso; '
         'CU-106 a CU-108 se construyeron en la Transición (v0.6.0 y v0.7.0).', 'Cumplido'],
        ['Prueba funcional de la iteración 4',
         'Verificación manual de los bloques A a D (portal de autogestión, campañas, reportes y régimen informativo, copias de '
         'seguridad) el 16/11/2026: 91 de 91 casos, sin fallas.', 'Cumplido'],
        ['Batería de punta a punta',
         '208 casos aprobados sobre SQL Server. La ejecución encontró seis defectos, corregidos antes de la etiqueta v0.5.0.',
         'Cumplido'],
        ['Decisiones de diseño',
         'D-41 a D-45: batería al cierre de la iteración, portal de autogestión, campañas crediticias, reportes y régimen '
         'informativo, y copias de seguridad.', 'Cumplido'],
    ])
    cab2 = parrafo(ch[309], 'Planificado y real por iteración')
    txt2 = parrafo(ch[310],
                   'Se compara el cierre previsto de cada iteración (los puntos de control fijados en la replanificación del '
                   '21/10 y el hito Fin de Construcción) con el cierre real. Los defectos corresponden a las correcciones '
                   'registradas en el registro de cambios de cada versión.')
    tB = clonar_tabla(t298, ['Iteración', 'Previsto y real', 'Resultado, defectos y lecciones aprendidas'], [
        ['Iteración 1',
         'Previsto: Control 1, 03/11. Real: 28/10 al 29/10; cierre 5 días antes.',
         '25 casos de uso (SS-01, SS-02, SS-03 y SS-10). Prueba funcional del 29/10: 55 de 60 casos en la primera ejecución '
         'y 60 de 60 después de corregir cinco fallas; ocho correcciones en la versión (v0.2.0). Lección: los defectos fueron '
         'de validación de datos y de estados de borde; la validación de campos pasó a probarse con pruebas unitarias '
         'propias y más tarde con pruebas de integración por campo y clase de dato (D-51).'],
        ['Iteración 2',
         'Previsto: Control 2, 13/11. Real: 30/10 al 06/11; cierre 7 días antes.',
         '27 casos de uso (SS-04 y las partes de SS-05 y SS-06 que necesita). Prueba funcional del 06/11: 97 de 97 casos; una '
         'corrección en la versión (v0.3.0). Se incorporaron las observaciones de la presentación del 02/11 (D-23 a D-29, '
         'CU-100 y CU-101) sin atrasar el control. Lección: el orden por subsistemas y los componentes base permitieron '
         'absorber el cambio de alcance.'],
        ['Iteración 3',
         'Previsto: Control 3, 23/11. Real: 07/11 al 11/11; cierre 12 días antes.',
         '26 casos de uso (SS-05 y SS-06 restantes, contrato, revocación e identificación para la UIF). Prueba funcional '
         'integral de las iteraciones 1 a 3 aprobada el 11/11, con 597 pruebas unitarias y su batería de punta a punta en la '
         'integración continua; 18 correcciones en la versión (v0.4.0), entre ellas un error de cálculo en la cancelación '
         'anticipada con un pago parcial previo (CU-97) y fechas calculadas en UTC que, entre las 21:00 y las 24:00, '
         'proponían el día siguiente. Lección: la revisión previa al control y la prueba integral encontraron defectos que '
         'las pruebas unitarias no detectaban; por eso la batería de punta a punta se automatizó (D-39) y se ejecuta al '
         'cierre de cada iteración (D-41).'],
        ['Iteración 4',
         'Previsto: Fin de Construcción, 30/11. Real: 12/11 al 16/11; cierre 14 días antes.',
         '30 casos de uso (SS-07, SS-08, SS-09, SS-11 y el régimen informativo de SS-06); 27 al cierre, y CU-106 a CU-108 en '
         'la Transición. Prueba funcional del 16/11: 91 de 91 casos; batería de punta a punta de 208 casos, que encontró seis '
         'defectos (v0.5.0), dos de ellos propios de SQL Server (un error 8124 en una consulta con agregados y una columna '
         'VARCHAR(10) demasiado corta). Lección: los defectos de acceso a datos solo se manifiestan contra SQL Server; por '
         'eso las pruebas de integración y la batería usan SQL Server real sobre una base aislada (D-51).'],
    ])
    txt3 = parrafo(ch[310],
                   'No fue necesario activar el plan de recorte de alcance (2.4.2): ningún caso de uso se excluyó. El margen '
                   'ganado en las iteraciones se destinó a la Transición: pruebas de integración y de rendimiento, verificación '
                   'de seguridad y de protección de datos, observaciones de la cátedra y despliegue de prueba.')
    # ----- cumplimiento de la Transición (estado al 29/11/2026)
    cab3 = parrafo(ch[309], 'Cumplimiento de la Transición')
    txt4 = parrafo(ch[310],
                   'El hito Fin de la Transición coincide con la entrega de la versión 1.0.0, que se adelantó al 30/11/2026 (la fecha '
                   'límite era el 09/12/2026). A esa fecha estaban cumplidos todos los criterios, incluido el despliegue de prueba en un '
                   'servidor limpio.')
    tC = clonar_tabla(t311, ['Criterio', 'Evidencia', 'Resultado'], [
        ['Pruebas automáticas',
         'Al 23/11/2026: 484 pruebas unitarias, de rutas y del motor financiero aprobadas; 3.382 de integración contra SQL Server '
         '(3.378 aprobadas y 4 omitidas, rutas que todos los roles pueden usar); y, al 30/11/2026, batería de punta a punta '
         'de 254 casos, todos aprobados, incluidas las capturas del manual.', 'Cumplido'],
        ['Cobertura de código',
         '89,1 % de las líneas de la aplicación con todos los niveles automáticos (10.799 de 12.126), medido el 23/11/2026.',
         'Cumplido'],
        ['Rendimiento, carga y concurrencia',
         'Percentil 95 entre 82 y 204 ms, con un límite de 2.000 ms (RNF-03), sin errores; sin duplicaciones en las operaciones '
         'concurrentes (RNF-06). Prueba del 17/11/2026 (D-46).', 'Cumplido'],
        ['Seguridad y protección de datos',
         'Lista de comprobación de OWASP ASVS 5.0 nivel 1: 70 requisitos, 46 cumplidos, 10 corregidos, 14 que no aplican y ningún '
         'desvío (D-63). Ley 25.326: 28 filas, 13 cumplidas, 9 corregidas, 5 organizativas y 1 que no aplica (D-64).', 'Cumplido'],
        ['Usabilidad y accesibilidad',
         'U-01 a U-29: 29 de 29 casos aprobados, después de corregir 36 hallazgos (D-47).', 'Cumplido'],
        ['Despliegue en un servidor limpio (RNF-04)',
         'Prueba del 29/11/2026 en una máquina virtual con Ubuntu Server 24.04 (4 vCPU, 8 GB y 60 GB), siguiendo solo el manual '
         'técnico: 40 pasos, 39 aprobados y 1 desvío aceptado de antemano (certificado autofirmado). La instalación tomó '
         'aproximadamente 43 minutos; el servidor volvió a responder 58 segundos después de reiniciarse; la copia de seguridad se '
         'recuperó en otro equipo y se probaron la actualización y la vuelta atrás. Sin defectos ni hallazgos.', 'Cumplido'],
        ['Manual técnico',
         'Validado por el despliegue de prueba: una persona que solo tenía el repositorio y el manual instaló, verificó y operó el '
         'sistema sin bloqueos.', 'Cumplido'],
        ['Manual de usuario',
         'Versión 1.0 del 30/11/2026, documento aparte de 67 páginas: actualizada con CU-106 a CU-108, la declaración de persona '
         'expuesta políticamente, la consulta del CUIL, el tema oscuro, la impresión formal y el selector de fechas, con 62 capturas '
         'que genera la batería de punta a punta.', 'Cumplido'],
        ['Documentación final y entrega',
         'Este documento, el Plan de pruebas, los manuales, el diccionario de datos y el registro de decisiones, con el código de la versión 1.0.0, el '
         '30/11/2026.', 'Cumplido'],
    ])
    txt5 = parrafo(ch[310],
                   'El despliegue de prueba no encontró defectos del sistema ni correcciones para el manual técnico (el acta está en '
                   'docs/pruebas/despliegue_prueba.md). Queda para antes de la puesta en producción '
                   'repetir la actualización sobre la versión 1.0.0 en el servidor de la entidad (2.5.2).')
    for e in (cab, txt1, tA, cab2, txt2, tB, txt3, cab3, txt4, tC, txt5):
        ref.addnext(e)
        ref = e
    extra[311.1] = (tA, 'Cumplimiento del hito Fin de Construcción')
    extra[311.2] = (tB, 'Planificado y real por iteración')
    extra[311.3] = (tC, 'Cumplimiento del hito Fin de la Transición al 30/11/2026')

    # ----- imagen del Gantt con las fechas reales
    shutil.copy(os.path.join(HERE, 'gantt_p.png'), os.path.join(dst, 'word/media/image2.png'))
    # el cuadro del dibujo conserva el ancho y toma la proporción de la imagen nueva (2976 x 1470)
    A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
    R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
    for blip in body.iter('{%s}blip' % A):
        if blip.get('{%s}embed' % R) == 'rId9':
            inline = blip
            while inline.tag != '{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}inline':
                inline = inline.getparent()
            ext = inline.find('{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent')
            cy = str(round(int(ext.get('cx')) * 2530 / 2992))
            ext.set('cy', cy)
            for e in inline.iter('{%s}ext' % A):
                if e.get('cy'):
                    e.set('cy', cy)
    j07(ch, body, dst, ns)
    j13(ch, body, dst, ns)
    import j02b
    j02b.riesgos_y_despliegue(ch, body, extra)
    j02b.d65(ch)
    import j12
    h_ = j12.ajustes_diccionario(ch, body)
    assert len(h_) == 2, h_
    import j03
    ex3 = {}
    ref5 = j03.implementacion(ch, body, ex3)
    for i, k in enumerate(('t1', 't2', 't3', 't4')):
        extra[1422 + (i + 1) / 10] = ex3[k]
    import j04
    ex4 = {}
    ref6 = j04.pruebas(ch, body, ex4, ref5)
    for i, k in enumerate(('t1', 't2', 't3', 't4')):
        extra[1422 + (i + 5) / 10] = ex4[k]
    import j05
    ex5 = {}
    j05.cierre(ch, body, ex5, ref6)
    for i, k in enumerate(('t1', 't2', 't3', 't4', 't5')):
        extra[1422.9 + i / 100] = ex5[k]
    acortar_epigrafes(body)
    renumerar_imagenes(body)
    return extra
