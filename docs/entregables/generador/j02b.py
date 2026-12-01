"""J02 (riesgos ocurridos y plan de despliegue) y H03 (D-65 en CU-21 y CU-22)."""
import copy
from contenido import q, clonar_tabla, poner_texto, texto_de
from contenido import parrafo as _parrafo


def parrafo(modelo, texto):
    p = _parrafo(modelo, texto)
    for b in list(p.iter(q('bookmarkStart'))) + list(p.iter(q('bookmarkEnd'))):
        b.getparent().remove(b)
    return p


def ancho_cols(tbl, fraccion):
    grid = tbl.find(q('tblGrid')).findall(q('gridCol'))
    W = q('w')
    total = sum(int(g.get(W)) for g in grid)
    nuevos = [round(total * fraccion), total - round(total * fraccion)]
    for g, n in zip(grid, nuevos):
        g.set(W, str(n))
    for tr in tbl.findall(q('tr')):
        for tc, n in zip(tr.findall(q('tc')), nuevos):
            tcw = tc.find(q('tcPr') + '/' + q('tcW'))
            if tcw is not None:
                tcw.set(W, str(n))
                tcw.set(q('type'), 'dxa')


def riesgos_y_despliegue(ch, body, extra):
    t311, t321 = ch[311], ch[321]
    h3, h4, intro = ch[318], ch[322], ch[320]
    assert texto_de(h3).startswith('2.4 Planificación') and texto_de(h4).startswith('2.4.2')
    # ------------------------------------------------------------ 2.4.3 Riesgos ocurridos
    h243 = parrafo(h4, '2.4.3 Riesgos ocurridos y su tratamiento')
    i243 = parrafo(intro,
                   'La tabla compara los riesgos previstos con lo ocurrido hasta el 29/11/2026, con la evidencia del registro de '
                   'decisiones, de las pruebas y del registro de cambios. Ocurrió quiere decir que el riesgo se manifestó; '
                   'Ocurrió en parte, que se manifestó en un aspecto acotado; No ocurrió, que no se manifestó.')
    tR = clonar_tabla(t311, ['Riesgo', 'Qué ocurrió y cómo se trató', 'Resultado'], [
        ['R1 Cálculos financieros',
         'No hubo atraso: el motor se validó con los 27 casos de referencia de RNF-15 y se sumaron CP-F28 a CP-F30 (gasto '
         'porcentual y monotributo). La prueba integral de la iteración 3 encontró un error de cálculo en la cancelación '
         'anticipada con un pago parcial previo (CU-97) y fechas en UTC que entre las 21:00 y las 24:00 proponían el día siguiente; '
         'se corrigieron en v0.4.0 y la batería de punta a punta pasó a ejecutarse al cierre de cada iteración (D-39, D-41).',
         'Ocurrió en parte'],
        ['R2 Pérdida de información',
         'No hubo pérdidas. Las copias cifradas (CU-61 a CU-63) y su restauración se probaron: en el despliegue de prueba del '
         '29/11 la copia se recuperó en otro equipo (manual técnico 6.3).', 'No ocurrió'],
        ['R3 Reglas financieras',
         'Se ajustaron reglas durante la Construcción (D-01 capital máximo con el IVA del interés, D-04 prelación del concepto no '
         'capitalizable, D-08 redondeo, D-33 punitorios, D-65 simulaciones que exceden la capacidad de pago). Cada ajuste quedó en '
         'una decisión con su prueba y ninguno requirió rediseñar la base de datos.', 'Ocurrió en parte'],
        ['R4 Entorno Docker y WSL',
         'Hubo fallas de entorno: el contenedor web quedaba con una carpeta public/ anterior tras cambiar de rama, la contraseña de sa '
         'no se aplicaba después del primer arranque y las descargas de imágenes fallaban a veces en la integración continua. Se '
         'resolvieron con los archivos docker-compose, un script de inicialización repetible, la sección de problemas frecuentes del '
         'manual técnico y versiones fijas con reintentos de descarga (D-62). No atrasaron los controles.', 'Ocurrió'],
        ['R5 Un solo integrante',
         'Las iteraciones cerraron 5, 7, 12 y 14 días antes de lo previsto (Tabla 10) y no se activó el recorte de alcance de 2.4.2.',
         'No ocurrió'],
        ['R6 Servicios externos',
         'El padrón de ARCA requiere un certificado digital y una adhesión con la clave fiscal de la entidad, que el proyecto no tiene: '
         'la consulta por CUIT o CUIL pasó a la Central de Deudores del BCRA, pública y ya usada en la evaluación crediticia (D-60), y '
         'se conservó el simulador. En esta versión la pasarela de pagos solo tiene simulador; la conciliación y los pagos pendientes '
         'de confirmación se probaron con él (CU-90, CU-91).', 'Ocurrió'],
        ['R7 Portal de autogestión',
         'El sistema aún no estuvo en producción y no hubo incidentes, pero las verificaciones previas encontraron puntos para corregir: '
         '10 requisitos de OWASP ASVS (D-63), 9 filas de la lista de la Ley 25.326 (D-64) y 36 hallazgos de usabilidad y accesibilidad '
         '(D-47). Todos se corrigieron antes de la entrega; no fue necesario el modo de mantenimiento del portal.',
         'Ocurrió en parte'],
        ['R8 SQL Server en contenedores',
         'La imagen de PHP con los controladores funcionó y no hubo cambio de motor. Aparecieron defectos propios de SQL Server: un error '
         '8124 en una consulta con agregados y una columna VARCHAR(10) demasiado corta (iteración 4), y la longitud de textos medida en '
         'UTF-16 (v0.7.0). Por eso las pruebas de integración usan SQL Server real sobre una base aislada (D-51).',
         'Ocurrió en parte'],
        ['R9 Cambios de requisitos',
         'Las observaciones de la presentación del 02/11 (D-23 a D-29, CU-100 y CU-101) se incorporaron sin atrasar el Control 2; las de la '
         'cátedra del 18/11 (D-55 a D-58) y CU-106 a CU-108 se programaron en la Transición, como prevé el plan correctivo, sin recorte '
         'de alcance.', 'Ocurrió'],
        ['R10 Cambios normativos',
         'El monitoreo de operaciones inusuales de la UIF quedó fuera del alcance (D-61, 1.3). Las listas de la Ley 25.326 y de OWASP '
         'ASVS incorporaron CU-107 y CU-108 y la política pública de datos. Las reglas siguen parametrizadas y versionadas (RN-15).',
         'Ocurrió en parte'],
    ])
    # ------------------------------------------------------------ 2.5 Plan de despliegue
    h25 = parrafo(h3, '2.5 Plan de despliegue')
    i25 = parrafo(intro,
                  'El plan de despliegue define cómo se entrega el SIG-CCR, en qué entorno se instala, quién hace cada paso y cómo se '
                  'verifica o se deshace. El procedimiento detallado, con sus comandos, está en el manual técnico '
                  '(docs/manual_tecnico.md), que se validó con el despliegue de prueba del 29/11/2026 (Tabla 11); este plan fija la '
                  'estrategia, los responsables y los criterios de aceptación.')
    h251 = parrafo(h4, '2.5.1 Estrategia y entorno de destino')
    i251 = parrafo(intro,
                   'La entrega es única: la versión 1.0.0, etiquetada en el repositorio. El servidor construye las imágenes a partir de '
                   'ella y la instalación parte de una base vacía, con los datos semilla y el Administrador inicial. Las versiones '
                   'posteriores se aplican con el procedimiento de actualización del manual técnico (5.2).')
    tE = clonar_tabla(t321, ['Aspecto', 'Definición'], [
        ['Entregables', 'Versión 1.0.0 en el repositorio (etiqueta v1.0.0, rama main), este documento, el Plan de pruebas, el manual '
                        'técnico, el manual de usuario y el registro de decisiones.'],
        ['Servidor', 'Linux de 64 bits con 4 vCPU, 8 GB de memoria, Docker Engine y Compose v2 o posterior (referencia de RNF-03). Probado '
                     'con Ubuntu Server 24.04 LTS, Docker Engine 29.10.1 y Compose 5.8.0.'],
        ['Contenedores', 'web (Nginx 1.27 con HTTPS), app (PHP 8.3 con CodeIgniter 4), scheduler (cron con los procesos programados y las '
                         'copias de seguridad) y db (SQL Server 2022 con versión fija; Express en producción).'],
        ['Red y acceso', 'Solo los puertos 80 y 443 hacia afuera; el 1433 de la base no se publica. Requiere un dominio o una dirección fija y '
                         'un certificado TLS de una entidad reconocida.'],
        ['Integraciones', 'Central de Deudores del BCRA y servidor SMTP reales; la pasarela de pagos con su simulador (4.4.3).'],
        ['Datos y secretos', 'Volúmenes sqldata, storage y backups. Los archivos .env y .env.docker no se versionan y la clave de cifrado '
                             '(encryption.key) se resguarda fuera del servidor, aparte de las copias.'],
    ])
    ancho_cols(tE, 0.22)
    h252 = parrafo(h4, '2.5.2 Actividades del despliegue')
    i252 = parrafo(intro,
                   'Las actividades siguen el orden del manual técnico (secciones 3, 5 y 6). Las ejecuta el administrador de sistemas de la '
                   'entidad; en el proyecto, el alumno las ejecutó en el despliegue de prueba y acompaña la puesta en marcha.')
    tA = clonar_tabla(t311, ['Actividad', 'Qué se hace y cuándo está terminada', 'Responsable'], [
        ['1. Preparar el servidor',
         'Docker, usuario no administrador, firewall con 80 y 443, hora sincronizada, dominio y certificado. Terminada cuando '
         'docker compose version responde y el certificado está en su lugar.', 'Administrador de sistemas'],
        ['2. Obtener la versión', 'Clonar el repositorio y pasar a la etiqueta v1.0.0.', 'Administrador de sistemas'],
        ['3. Configurar', '.env.docker y .env de producción (adaptadores reales, SMTP y datos de la entidad que figuran en el contrato, RN-78).',
         'Administrador de sistemas'],
        ['4. Instalar e inicializar',
         'Construir la imagen, levantar los contenedores y ejecutar inicializar.sh: base, migraciones, datos semilla, Administrador inicial, '
         'verificación del entorno y pruebas. Terminada cuando el resumen no muestra ninguna FALLA.', 'Administrador de sistemas'],
        ['5. Carga inicial',
         'Importar las localidades; cargar las líneas de crédito, las tasas y los parámetros del negocio; crear los usuarios internos con '
         'sus roles.', 'Administrador del sistema (aplicación)'],
        ['6. Primera copia y resguardo',
         'Generar una copia desde el panel (CU-61), descargarla (CU-62), guardar encryption.key aparte y comprobar la restauración en otro '
         'entorno.', 'Administrador de sistemas'],
        ['7. Verificación', 'Lista de comprobación posterior al despliegue del manual técnico (5.3), de once puntos.',
         'Administrador de sistemas y alumno'],
        ['8. Entrega y aceptación',
         'Entrega de la versión 1.0.0 con la documentación el 30/11/2026 y validación por el director del proyecto.', 'Alumno y director'],
    ])
    i252b = parrafo(intro,
                    'La documentación y el código de la versión 1.0.0 se entregaron el 30/11/2026. La instalación en el servidor de la entidad '
                    'queda para después de la entrega: antes de hacerla se repiten sobre la versión 1.0.0 la actualización (manual técnico 5.2) '
                    'y las comprobaciones V-01, V-02 y V-04 del acta del despliegue de prueba, unos 15 minutos, porque la prueba del 29/11 se hizo '
                    'sobre una revisión anterior.')
    h253 = parrafo(h4, '2.5.3 Verificación, vuelta atrás y aceptación')
    i253 = parrafo(intro,
                   'Verificación. Se aplica la lista del manual técnico 5.3: los contenedores en ejecución, /estado con respuesta 200 en '
                   'producción, el certificado aceptado, verificar-entorno y las migraciones sin fallas, ingreso al panel y al portal, un correo '
                   'real recibido, una copia verificada y el puerto 1433 sin publicar.')
    i253b = parrafo(intro,
                    'Vuelta atrás. Antes de cada actualización se genera una copia. Si la nueva versión falla, se vuelve a la etiqueta anterior, '
                    'se recrean los contenedores y, si una migración ya cambió el esquema, se restaura la copia previa desde el panel (CU-63) o '
                    'con el procedimiento del manual técnico 6.3. El despliegue de prueba comprobó la actualización y la vuelta atrás. Mientras '
                    'se corrige, el modo de mantenimiento del portal (RNF-13) cierra el acceso de los clientes sin afectar al panel.')
    i253c = parrafo(intro,
                    'Aceptación. El despliegue se acepta cuando la lista de comprobación pasa sin fallas, hay una copia verificada y resguardada '
                    'con su clave, y se cumplen los criterios de la Tabla 11.')
    ref = ch[323]
    for e in (h243, i243, tR, h25, i25, h251, i251, tE, h252, i252, tA, i252b, h253, i253, i253b, i253c):
        ref.addnext(e)
        ref = e
    extra[323.1] = (tR, 'Riesgos previstos y lo ocurrido')
    extra[323.2] = (tE, 'Entorno de destino del despliegue')
    extra[323.3] = (tA, 'Actividades del despliegue')


def d65(ch):
    t21, t22 = ch[734], ch[736]
    assert texto_de(t21).startswith('CU-21') and texto_de(t22).startswith('CU-22')
    f21 = t21.findall(q('tr'))
    # paso 8: línea que informa el exceso (se agrega a la lista del paso)
    c8 = f21[13].findall(q('tc'))[1]
    ps = c8.findall(q('p'))
    nuevo = copy.deepcopy(ps[-1])
    nuevo = parrafo(ps[-1], 'Si la cuota total más alta, con IVA, supera la capacidad de pago del cliente: la capacidad, la cuota y el '
                            'importe máximo que puede financiar en esa cantidad de cuotas (RN-76, RN-83). No se ofrece registrar la '
                            'solicitud (alternativa A6; D-65).')
    ps[-1].addnext(nuevo)
    a5 = f21[21]
    a6 = copy.deepcopy(a5)
    c = a6.findall(q('tc'))
    poner_texto(c[0], 'A6')
    poner_texto(c[1], 'La cuota supera la capacidad de pago: en el paso 8, si la cuota total más alta con IVA supera la capacidad de pago '
                      'del cliente (ingresos declarados por el porcentaje de afectación, menos las obligaciones, como en CU-87), el '
                      'sistema conserva la simulación como referencia (RN-17) y la identifica como excedida, informa la capacidad, la '
                      'cuota y el importe máximo que el cliente puede financiar en esa cantidad de cuotas, limitado por la línea y por el '
                      'tope global por cliente, y no permite formalizarla como solicitud (RN-18, RN-23; D-65).')
    a5.addnext(a6)
    # CU-22
    f22 = t22.findall(q('tr'))
    poner_texto(f22[3].findall(q('tc'))[1],
                'El Analista de Crédito mantiene una sesión activa con su rol autorizado. El cliente existe en el padrón en estado activo. '
                'Para formalizar, la simulación vigente debe tener una cuota total que no supere la capacidad de pago del cliente (RN-18; D-65).')
    c3 = f22[8].findall(q('tc'))[1]
    poner_texto(c3,
                'El sistema muestra las simulaciones vigentes del cliente, individuales (CU-21) o generadas por una simulación comparativa '
                '(CU-99), con su línea, importe, cantidad de cuotas y fecha de generación. Las que exceden la capacidad de pago figuran como '
                '«Excede la capacidad de pago» y no se pueden formalizar (D-65).')
    c5 = f22[10].findall(q('tc'))[1]
    poner_texto(c5,
                'El sistema verifica que la simulación o alternativa seleccionada se encuentre vigente y corresponda al cliente y a la línea, '
                'que el importe continúe dentro de los límites de la versión de condiciones (RN-17, RN-48, RN-76) y que la cuota total más '
                'alta con IVA no supere la capacidad de pago con los ingresos y las obligaciones vigentes y comprometidas (RN-18; D-65).')
    a6b = f22[22]
    a7 = copy.deepcopy(a6b)
    c = a7.findall(q('tc'))
    poner_texto(c[0], 'A7')
    poner_texto(c[1], 'La cuota excede la capacidad de pago: en el paso 5, si los ingresos o las obligaciones cambiaron desde la simulación y '
                      'la cuota supera la capacidad de pago, el sistema informa la capacidad y el importe máximo que puede financiarse, no '
                      'registra la solicitud y regresa al paso 3 para elegir otra simulación o generar una nueva con un importe menor (CU-21; D-65).')
    a6b.addnext(a7)
