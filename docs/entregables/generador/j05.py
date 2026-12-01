"""J05: capítulos 7 a 10: Transición y entrega, Conclusiones, Trabajos futuros y Bibliografía."""
from contenido import clonar_tabla
from j02b import parrafo


def cierre(ch, body, extra, ref):
    t311, h1, h2, intro = ch[311], ch[326], ch[327], ch[320]
    P = lambda t: parrafo(intro, t)
    e = [parrafo(h1, '7. Transición y entrega')]
    # ---------------------------------------------------------------- 7.1
    e += [parrafo(h2, '7.1 Despliegue de prueba'),
          P('La Transición se cerró con un despliegue de prueba en un servidor limpio (RNF-04). El 29/11/2026 una persona que solo tenía el '
            'repositorio y el manual técnico instaló, verificó y operó el sistema en una máquina virtual con Ubuntu Server 24.04 (4 vCPU, 8 GB y '
            '60 GB), sin usar conocimiento previo del proyecto. Se siguió el manual en orden y se anotó cada paso, su resultado y su tiempo '
            '(DP-01 a DP-17).'),
          P('De los 40 pasos, 39 dieron OK y uno fue un desvío aceptado de antemano: el certificado autofirmado, porque la máquina virtual no '
            'tiene dominio ni certificado de una autoridad pública. La instalación tomó unos 43 minutos; el servidor volvió a responder 58 segundos '
            'después de reiniciarse; la copia de seguridad se recuperó en otro equipo y se probaron la actualización y la vuelta atrás. No hubo '
            'defectos del sistema ni hallazgos sobre el manual. El acta, sin contraseñas ni claves, está en docs/pruebas/despliegue_prueba.md.'),
          P('Dos condiciones de la prueba se corrigen en la entrega: se instaló la rama develop (revisión 27eb249 del 18/11/2026) y no una versión '
            'etiquetada, porque v1.0.0 se etiqueta después; y la pasarela de pagos usó su simulador, porque la entidad todavía no tiene credenciales '
            'de una pasarela real. Por eso, antes de instalar v1.0.0 en el servidor de la entidad se repiten sobre esa versión la actualización (manual 5.2) '
            'y las comprobaciones V-01, V-02 y V-04, unos 15 minutos.')]
    # ---------------------------------------------------------------- 7.2
    e += [parrafo(h2, '7.2 Entrega de la versión 1.0.0'),
          P('La versión 1.0.0 se entregó el 30/11/2026, con el hito Fin de la Transición (Tabla 11), nueve días antes de la fecha límite. Desde el 27/11/2026 el código está congelado: solo '
            'se incorporan actualizaciones de seguridad dentro de los plazos de la política de dependencias, y las demás se reevalúan después de la '
            'entrega (9.1). La entrega se compone de:'),
          P('•  el código fuente de la aplicación, con las migraciones, los 74 scripts SQL de apoyo, las pruebas y los contenedores Docker;'),
          P('•  este documento, con el análisis, el diseño, la implementación y las pruebas;'),
          P('•  el Plan de pruebas v1.8, con las listas de comprobación de OWASP ASVS 5.0 nivel 1 y de la Ley 25.326, el acta del despliegue de prueba y la '
            'medición de cobertura;'),
          P('•  el manual técnico (instalación, operación y actualización) y el manual de usuario;'),
          P('•  el registro de decisiones (D-01 a D-65) y el registro de cambios (CHANGELOG) de cada versión, de la v0.1.0 a la v1.0.0.'),
          P('La verificación previa a la etiqueta incluye la integración continua en verde sobre la revisión final, la auditoría de dependencias '
            '(composer audit) y la repetición de las comprobaciones de 7.1. Los criterios de documentación (Tabla 11) se evalúan de nuevo en ese momento.')]
    # ---------------------------------------------------------------- 7.3
    e.append(parrafo(h2, '7.3 Desvíos respecto del análisis'))
    e.append(P('La construcción siguió el análisis, con las diferencias de la tabla. Todas están registradas como decisiones, con su contexto, su '
               'justificación y sus consecuencias en los demás artefactos; los casos de uso y las reglas afectados se corrigieron en este documento.'))
    t1 = clonar_tabla(t311, ['Tema', 'Qué preveía el análisis', 'Qué se construyó y por qué'], [
        ['Persistencia (D-15)', 'Modelos por tabla de CodeIgniter 4.', 'Los servicios acceden con el Query Builder, sin modelos por tabla: las operaciones abarcan varias tablas '
                                                                       'dentro de una transacción y las columnas se eligen en cada consulta (RNF-12).'],
        ['Claves foráneas (D-07)', 'Todas las asociaciones del dominio como clave foránea.', 'Siguen el sentido de las dependencias entre subsistemas; donde la asociación va '
                                                                                             'en sentido contrario se ubica en el subsistema dependiente o es una referencia validada por el servicio, para evitar ciclos.'],
        ['Consulta de CUIL y CUIT (D-60)', 'Padrón de ARCA (ws_sr_padron_a13).', 'Central de Deudores del BCRA, pública y ya usada en la evaluación: el padrón de ARCA requiere '
                                                                                'un certificado digital y una adhesión con la clave fiscal de la entidad. Se conservó el simulador.'],
        ['Pasarela de pagos (R6)', 'Integración con una pasarela real (OBJ-06).', 'Solo hay simulador, con el contrato de la interfaz y los parámetros reservados. La conciliación y los pagos '
                                                                                  'pendientes de confirmación se probaron con él (CU-90, CU-91).'],
        ['Cobros y desembolsos (D-27, D-30)', 'Cobros en efectivo en ventanilla.', 'Sin efectivo y desembolso solo por transferencia a una cuenta del cliente, por la Ley 25.345, art. 1 (RN-25, RN-77).'],
        ['Monitoreo de operaciones inusuales (D-61)', 'Perfil de riesgo del cliente con alertas, previsto para la iteración 4.', 'Fuera del alcance: depende de la matriz de riesgo y del '
                                                                                                                           'circuito de la entidad. El sistema aporta la identificación, la declaración de persona expuesta y la auditoría.'],
        ['Cancelación anticipada', 'Total y parcial.', 'Solo total (RN-67, CU-97); la parcial queda para una versión posterior (1.5.2).'],
        ['Requerimientos incorporados', '—', 'Ajustes de la presentación del 02/11 (D-23 a D-29, CU-100 y CU-101) y de la cátedra del 18/11 (D-55 a D-58, CU-106 a CU-108), '
                                             'incorporados sin recortar casos de uso.'],
    ])
    e.append(t1)
    extra['t1'] = (t1, 'Desvíos respecto del análisis')
    # ---------------------------------------------------------------- 8
    e.append(parrafo(h1, '8. Conclusiones'))
    e.append(parrafo(h2, '8.1 Cumplimiento de los objetivos'))
    e.append(P('La tabla contrasta cada objetivo de 3.1 con lo construido y con la prueba que lo verifica. Se considera cumplido el que opera de punta a punta '
               'con las dependencias reales; cumplido en parte, el que opera con un simulador por falta de acceso a un servicio externo.'))
    t2 = clonar_tabla(t311, ['Objetivo', 'Lo construido y su evidencia', 'Resultado'], [
        ['OBJ-01 Centralización de la gestión crediticia', 'Un panel único con 11 subsistemas y 108 casos de uso (clientes, legajo, líneas, solicitudes, créditos, cobranzas, mora, '
                                                          'refinanciaciones, fondos, reportes y mantenimiento) sobre 86 tablas. Pruebas funcionales de las cuatro iteraciones y prueba integral.', 'Cumplido'],
        ['OBJ-02 Automatización del cálculo de morosidad', 'Punitorios diarios simples con desglose por tramos y versión de parámetros (RN-34, RN-35), generados por un proceso programado. '
                                                           '30 casos de referencia con coincidencia al centavo; cálculo del período con el volumen de referencia en 132 s.', 'Cumplido'],
        ['OBJ-03 Agilización de caja y refinanciación', 'Cobro en ventanilla con varios medios y anulación (D-11, D-32); simulación, propuesta, aprobación y aplicación de la '
                                                         'refinanciación (D-36). Percentil 95 entre 82 y 204 ms (RNF-03).', 'Cumplido'],
        ['OBJ-04 Auditoría y trazabilidad', 'Auditoría de cada operación con el valor anterior y el nuevo de cada campo (RN-45, D-48), consultable por la gerencia (CU-57). OWASP ASVS 5.0 nivel 1 sin desvíos.', 'Cumplido'],
        ['OBJ-05 Soporte para la toma de decisiones', 'Tablero gerencial con indicadores de morosidad, saldo, cobros y disponible, y siete reportes con exportación e impresión formal (CU-55 a CU-57, D-44, D-57).', 'Cumplido'],
        ['OBJ-06 Interoperabilidad y omnicanalidad', 'Consulta a la Central de Deudores del BCRA con adaptador real, y correo real; la pasarela de pagos opera con el simulador (D-60, R6).', 'Cumplido en parte'],
        ['OBJ-07 Estructuración responsable', 'Evaluación automática, capital máximo financiable y alternativas compatibles con la capacidad de pago (D-01, D-17, D-19; CU-86, CU-87), con parámetros '
                                              'editables y versionados (D-13).', 'Cumplido'],
        ['OBJ-08 Rendimiento del capital ocioso', 'Proyección de la liquidez, y campañas con ofertas desde la capacidad de pago y aceptación en el portal (D-38, D-43).', 'Cumplido'],
        ['OBJ-09 Autogestión y transparencia', 'Portal con pre-registro, estado de cuenta, comprobantes, contrato, preferencias y órdenes de pago electrónico (D-42); 29 casos de usabilidad '
                                               'y accesibilidad aprobados. Los pagos usan el simulador de pasarela.', 'Cumplido en parte'],
    ])
    e.append(t2)
    extra['t2'] = (t2, 'Cumplimiento de los objetivos del sistema')
    e.append(parrafo(h2, '8.2 Conclusiones generales'))
    e += [P('El proyecto entregó un sistema que cubre todo el ciclo del crédito (alta del cliente, evaluación, otorgamiento, liquidación, cobranza, mora, '
            'refinanciación, campañas, reportes y mantenimiento) con 108 casos de uso y 86 reglas de negocio, probado en cuatro niveles automáticos y '
            'cuatro manuales (capítulo 6). Las cuatro iteraciones de Construcción cerraron 5, 7, 12 y 14 días antes de lo previsto y no fue necesario '
            'recortar el alcance (Tabla 10); el margen se destinó a la Transición, que pasó de un criterio de aceptación a una verificación completa: '
            'integración contra SQL Server, rendimiento, seguridad, protección de datos, usabilidad y despliegue en un servidor limpio.'),
          P('Tres decisiones de método explican buena parte del resultado. Primero, los cálculos financieros se verificaron contra valores calculados de '
            'forma independiente antes de implementar el motor, lo que mantuvo la coincidencia al centavo durante todo el desarrollo (R1, R3). '
            'Segundo, las pruebas de acceso a datos se ejecutaron siempre contra SQL Server real sobre una base aislada: los defectos propios del motor aparecieron '
            'ahí y no habrían aparecido con una base de reemplazo (D-51). Tercero, cada cambio de criterio quedó registrado como decisión con su '
            'justificación (D-01 a D-65), de modo que el análisis, el diseño y el código se mantuvieron coherentes.'),
          P('Quedan limitaciones que conviene decir con claridad. El sistema no estuvo en producción ni con usuarios de una entidad real, de modo que su '
            'aceptación por el negocio y la validación del encuadre legal con la asesoría de la entidad (1.8) son previas a una puesta en producción. La pasarela '
            'de pagos solo tiene simulador. Y el proyecto lo desarrolló una sola persona, por lo que la revisión por pares la reemplazaron las listas de comprobación, '
            'el análisis estático y la integración continua.')]
    # ---------------------------------------------------------------- 9
    e.append(parrafo(h1, '9. Trabajos futuros'))
    e.append(parrafo(h2, '9.1 Deuda técnica y mantenimiento'))
    e.append(P('Lo siguiente se conoce y se decidió no hacer antes de la entrega, para no modificar reglas de negocio ya probadas a pocos días del cierre.'))
    t3 = clonar_tabla(t311, ['Tema', 'Situación al 29/11/2026', 'Criterio para abordarlo'], [
        ['Complejidad de las reglas más complejas', 'ValidadorLinea (complejidad cognitiva 92), ValidadorCliente (51), ComparadorLineas (43) y ClienteService::registrar (42), contra un límite de 15 en SonarQube Cloud. '
                                                     'Se descartó refactorizarlas el 27/11 (G16).', 'Dividir cada validación en reglas pequeñas, con las pruebas de integración por campo como red de seguridad (D-51).'],
        ['Actualizaciones de versión mayor', 'PHP_CodeSniffer 3.13.6 a 4.0.4 (#222) y mssql 11.0.1 a 12.8.0 en tests/e2e (#221) se cerraron sin unir; ninguna corrige una vulnerabilidad del proyecto.',
         'Evaluarlas después de v1.0.0 en una rama propia, con la integración continua completa.'],
        ['Cobertura de áreas bajas', 'Commands 51,2 % y Adapters 77,3 %; ramas de error de copia y restauración sin ejecutar.', 'Pruebas de los comandos de mantenimiento y de los adaptadores contra servicios simulados.'],
        ['Prueba integral, parte 4', 'Aprobada por la batería de punta a punta; falta su ejecución manual desde una instalación limpia.', 'Ejecutarla con el manual de usuario final.'],
        ['Plan de pruebas', 'Menciona al padrón de ARCA y a adaptadores reales de pasarela que no existen.', 'Corregir en la próxima versión del plan.'],
    ])
    e.append(t3)
    extra['t3'] = (t3, 'Deuda técnica y mantenimiento')
    e.append(parrafo(h2, '9.2 Ampliaciones funcionales'))
    e.append(P('Las ampliaciones surgen de lo que 1.5.2 deja fuera del alcance y de las dependencias externas; ninguna cambia la arquitectura.'))
    t4 = clonar_tabla(t311, ['Ampliación', 'Qué falta', 'Base ya construida'], [
        ['Pasarela de pagos real', 'Un adaptador con las credenciales de la entidad.', 'Contrato de la interfaz, parámetros reservados, conciliación y pagos pendientes de confirmación (CU-90, CU-91).'],
        ['Cancelación anticipada parcial', 'Recalcular el plan de cuotas (Ley 24.240, art. 36).', 'Cancelación total (CU-97), motor de amortización y pago parcial de cuotas (RN-29).'],
        ['Monitoreo de operaciones inusuales (UIF)', 'Matriz de riesgo, reglas de detección y circuito de análisis con el Oficial de Cumplimiento.', 'Identificación completa, declaración de persona expuesta, auditoría y reportes (D-61).'],
        ['Firma digital y pagarés', 'Firma electrónica del contrato y su resguardo.', 'Contrato configurable y constancia firmada en el legajo (RN-78, D-56).'],
        ['Canales y organización', 'Aplicación móvil, varias sucursales y moneda extranjera.', 'Portal adaptable a 375 px (RNF-02).'],
        ['Padrón de ARCA y facturación', 'Certificado digital y adhesión de la entidad.', 'Interfaz de consulta con adaptador (D-58, D-60).'],
    ])
    e.append(t4)
    extra['t4'] = (t4, 'Ampliaciones funcionales posibles')
    # ---------------------------------------------------------------- 10
    e.append(parrafo(h1, '10. Bibliografía'))
    e.append(parrafo(h2, '10.1 Metodología y arquitectura'))
    for t in ['Jacobson, I., Booch, G. y Rumbaugh, J. (2000). El Proceso Unificado de Desarrollo de Software. Addison Wesley.',
              'Kruchten, P. (2004). The Rational Unified Process: An Introduction (3.ª ed.). Addison-Wesley.',
              'Kruchten, P. (1995). The 4+1 View Model of Architecture. IEEE Software, 12(6), 42–50.',
              'Larman, C. (2003). UML y patrones: una introducción al análisis y diseño orientado a objetos y al proceso unificado (2.ª ed.). Prentice Hall.',
              'Fowler, M. (2002). Patterns of Enterprise Application Architecture. Addison-Wesley.']:
        e.append(P(t))
    e.append(parrafo(h2, '10.2 Tecnologías, calidad y seguridad'))
    for t in ['CodeIgniter 4. Guía del usuario. https://codeigniter.com/user_guide/',
              'Microsoft. Documentación de SQL Server 2022. https://learn.microsoft.com/sql/',
              'Bootstrap 5.3. Documentación. https://getbootstrap.com/docs/5.3/',
              'OWASP. Application Security Verification Standard (ASVS) 5.0. https://owasp.org/www-project-application-security-verification-standard/',
              'W3C. Web Content Accessibility Guidelines (WCAG) 2.2 (2023). https://www.w3.org/TR/WCAG22/',
              'Preston-Werner, T. Semantic Versioning 2.0.0. https://semver.org/',
              'Olivier Lacan. Keep a Changelog 1.1.0. https://keepachangelog.com/',
              'Conventional Commits 1.0.0. https://www.conventionalcommits.org/']:
        e.append(P(t))
    e.append(parrafo(h2, '10.3 Normativa'))
    for t in ['Ley 24.240 de Defensa del Consumidor, art. 36 (crédito para consumo).',
              'Ley 25.246 de Encubrimiento y Lavado de Activos de origen delictivo, modificada por la Ley 27.739, y Resolución UIF 200/2024.',
              'Ley 25.326 de Protección de los Datos Personales.',
              'Ley 25.345 de Prevención de la Evasión Fiscal, art. 1.',
              'Código Civil y Comercial de la Nación, arts. 288, 771, 903, 1100, 1105 a 1112 y 1117 a 1119.',
              'Banco Central de la República Argentina. Comunicación «A» 7146 y textos ordenados de Tasas de interés en las operaciones de crédito, '
              'Protección de los usuarios de servicios financieros y Proveedores no financieros de crédito.']:
        e.append(P(t))
    # ---------------------------------------------------------------- Anexo A
    e.append(parrafo(h1, 'Anexo A. Documentos que se entregan'))
    e.append(P('Además de este documento, la entrega incluye los siguientes, que se mantienen aparte porque su detalle excede el del Trabajo Final; '
               'los capítulos de este documento los resumen y remiten a ellos.'))
    ta = clonar_tabla(t311, ['Documento', 'Contenido', 'Ubicación'], [
        ['Plan de pruebas v1.8', 'Casos de cada nivel con su dato, resultado esperado y obtenido, defectos y resumen de ejecución (capítulo 6).', 'Documento aparte; datos en docs/pruebas'],
        ['Manual técnico', 'Instalación, configuración, operación, copias, actualización y vuelta atrás (RNF-04).', 'docs/manual_tecnico.md'],
        ['Manual de usuario', 'Uso del panel administrativo y del portal de clientes, por caso de uso.', 'Documento aparte'],
        ['Registro de decisiones', 'D-01 a D-65, con contexto, decisión, consecuencias y justificación.', 'docs/decisiones.md'],
        ['Acta del despliegue de prueba', 'Los 40 pasos del despliegue en un servidor limpio (7.1), sin contraseñas.', 'docs/pruebas/despliegue_prueba.md'],
        ['Lista de OWASP ASVS 5.0 nivel 1', '70 requisitos con su estado, evidencia y prueba.', 'docs/seguridad/asvs_nivel1.md'],
        ['Lista de la Ley 25.326', '28 filas con su estado y evidencia.', 'docs/seguridad/ley_25326.md'],
        ['Política de dependencias', 'Plazos de corrección, versiones mayores y congelamiento (9.1).', 'docs/seguridad/politica_dependencias.md'],
        ['Inventario de artefactos de RUP', 'Artefactos previstos y su estado.', 'docs/inventario_artefactos_rup.md'],
        ['Diccionario de datos', 'Tablas y columnas del esquema por subsistema: tipo, nulos, claves y descripción (86 tablas, 812 columnas).', 'Documento aparte'],
        ['Modelo de datos y diagramas', 'Especificación del esquema y generadores de los diagramas entidad-relación.', 'docs/modelo-datos y docs/diseno'],
        ['Registro de cambios', 'Cambios de cada versión, de la v0.1.0 a la v1.0.0.', 'CHANGELOG.md'],
        ['Código fuente', 'Aplicación, migraciones, pruebas y contenedores, versión 1.0.0.', 'Repositorio ivanthoux/sigccr'],
    ])
    e.append(ta)
    extra['t5'] = (ta, 'Documentos que se entregan')
    for x in e:
        ref.addnext(x)
        ref = x
