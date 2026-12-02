"""Documentos que se entregan aparte con el formato del Trabajo Final (portada, índices, encabezado y pie). Uso: DOC=dic|manual."""
from contenido import q


def preparar(doc, ch, body, dst, ns):
    import j12
    if doc == 'dic':
        elems, extra = j12.contenido_diccionario(ch)
        rotulo = 'DICCIONARIO DE DATOS'
    elif doc == 'manual':
        import manual
        elems, extra = manual.contenido(ch, dst)
        rotulo = 'MANUAL DE USUARIO'
    else:
        raise SystemExit('DOC desconocido: ' + doc)
    ini = next(i for i, e in enumerate(ch) if e.tag == q('p') and ''.join(e.itertext()).strip() == '1. Situación'
               and e.find('w:pPr/w:pStyle', ns) is not None)
    fin = len(ch) - 1
    assert ch[fin].tag == q('sectPr')
    for e in ch[ini:fin]:
        if e.getparent() is body:
            body.remove(e)
    for e in elems:
        ch[fin].addprevious(e)
    # rótulo de la portada
    for p in ch[:25]:
        if ''.join(p.itertext()).strip() == 'PROYECTO DE SOFTWARE':
            ts = list(p.iter(q('t')))
            ts[0].text = rotulo
            for t in ts[1:]:
                t.text = ''
    return extra
