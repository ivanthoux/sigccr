"""J04: capítulo 6, Pruebas. Resume el Plan de pruebas v1.8 (29/11/2026), que se entrega aparte."""
from contenido import clonar_tabla, texto_de
from j02b import parrafo, ancho_cols


def pruebas(ch, body, extra, ref):
    t311, t321 = ch[311], ch[321]
    h1, h2, intro = ch[326], ch[327], ch[320]
    P = lambda t: parrafo(intro, t)
    e = [parrafo(h1, '6. Pruebas'),
         P('Este capítulo resume la verificación del SIG-CCR. El detalle de cada caso (dato ingresado, resultado esperado y resultado obtenido) '
           'está en el Plan de pruebas, versión 1.8 del 30/11/2026, que se entrega como documento aparte junto con las listas de '
           'comprobación de seguridad y de protección de datos (docs/seguridad) y el acta del despliegue de prueba (docs/pruebas).')]
    # ------------------------------------------------------------------ 6.1
    e.append(parrafo(h2, '6.1 Estrategia y niveles de prueba'))
    e.append(P('Las pruebas se organizan en niveles que se complementan. Los automáticos se ejecutan en la integración continua en cada '
               'cambio; las pruebas funcionales se ejecutan de forma manual al cierre de cada iteración y la batería de punta a punta, al cierre '
               'de la iteración (D-41).'))
    t1 = clonar_tabla(t311, ['Nivel', 'Qué verifica y con qué', 'Casos y cuándo'], [
        ['Motor financiero (CP-F)', 'Cálculos contra valores calculados de forma independiente (Python con 40 dígitos y planilla de cálculo), con coincidencia '
                                    'exacta al centavo. PHPUnit, suite Finanzas.', '30 casos; en cada cambio'],
        ['Unitarias y de rutas', 'Reglas de negocio, validaciones y servicios sin base de datos, y que cada ruta exija sesión y el permiso '
                                 'del rol. PHPUnit.', '484 pruebas con las del motor; en cada cambio'],
        ['Integración (IN)', 'Cada campo de cada formulario con cada clase de dato de su tipo y los controles comunes de cada operación '
                             '(sesión, permiso, token CSRF, versión de fila), con el resultado en SQL Server real (D-51).',
         '92 casos y 3.382 pruebas; en cada pull request'],
        ['Análisis estático', 'Estilo PSR-12, errores de tipos y vulnerabilidades. PHP_CodeSniffer, PHPStan y SonarQube Cloud.', 'En cada cambio'],
        ['Funcionales (F, G, H, I)', 'Cada caso de uso en el sistema completo: pantallas, mensajes, base de datos, comunicaciones y permisos. Manual.',
         '348 casos; al cierre de cada iteración'],
        ['Funcional integral (R)', 'Recorrido de las cuatro iteraciones con un juego de datos único (Anexo A del plan). Manual.',
         '182 casos; al cierre de la iteración 3 y en la Transición'],
        ['Punta a punta', 'Los casos funcionales automatizados en un navegador contra SQL Server, en contenedores. Playwright.',
         '254 casos; al cierre de cada iteración'],
        ['Rendimiento y carga (RP)', 'Tiempos de respuesta con el volumen de referencia, decisiones simultáneas y duración de los procesos '
                                     'automáticos (RNF-03, RNF-06, RNF-07, RNF-10). Apache JMeter 5.6.', '8 casos; a pedido'],
        ['Usabilidad y accesibilidad (U)', 'WCAG 2.2 AA, adaptación a 375 px, jerarquía de acciones, textos y búsqueda de cliente en todas '
                                           'las pantallas (RNF-02, RNF-07, D-47). Manual y herramientas de auditoría.', '29 casos; al cambiar la interfaz'],
        ['Seguridad (S)', 'Requisitos de OWASP ASVS 5.0 nivel 1 que se verifican en forma automática: cookie, caché, cierre de sesión, cifrado, '
                          'contraseñas comprometidas, métodos HTTP, límite de intentos y configuración del servidor web (D-63, D-64).',
         '16 casos; en cada cambio'],
        ['Despliegue de prueba (DP)', 'Instalación, operación, copia, actualización y vuelta atrás en un servidor limpio, siguiendo solo el '
                                      'manual técnico (RNF-04). Manual.', '17 casos; 29/11/2026'],
    ])
    e.append(t1)
    extra['t1'] = (t1, 'Niveles de prueba')
    # ------------------------------------------------------------------ 6.2
    e.append(parrafo(h2, '6.2 Entorno, datos y criterios de aprobación'))
    e.append(P('Entorno. Las pruebas funcionales se ejecutan en el entorno de desarrollo, que reproduce el de producción con contenedores Docker. '
               'Los servicios externos (correo, pasarela de pagos, padrón y Central de Deudores) se reemplazan por simuladores que responden según '
               'el dato ingresado, para probar también los casos de error. Las pruebas de integración usan su propia base, sigccr_pruebas, que se '
               'recrea desde cero en cada ejecución, con el usuario de la aplicación y los mismos permisos que en producción; ninguna conexión de '
               'prueba puede apuntar a otra base (H-08). El despliegue de prueba se hace en una máquina virtual aparte.'))
    e.append(P('Datos. Los casos citan sus datos por nombre y se detallan en el Anexo A del plan: todos los CUIL, CUIT y CBU tienen dígitos '
               'verificadores válidos y los correos usan dominios ficticios. Las contraseñas de los usuarios de prueba no figuran en ningún documento. '
               'Las pruebas de integración generan sus propios datos, para que ninguna dependa del orden de ejecución.'))
    e.append(P('Criterios. Un caso se aprueba cuando el resultado obtenido coincide con el esperado, incluidos los mensajes, los cambios de estado, '
               'las comunicaciones y la auditoría. Una falla se registra como incidencia del repositorio con la etiqueta bug, el caso, el dato '
               'ingresado y el resultado obtenido; se corrige en una rama propia y el caso se vuelve a ejecutar. Una iteración se aprueba cuando '
               'todos sus casos dan OK, o sus fallas están corregidas y verificadas, y la integración continua está aprobada. Los cálculos '
               'financieros se aprueban solo con coincidencia exacta al centavo.'))
    # ------------------------------------------------------------------ 6.3
    e.append(parrafo(h2, '6.3 Resultados de la ejecución'))
    e.append(P('La tabla resume lo ejecutado hasta el 29/11/2026. Los resultados de cada caso están en el plan de pruebas.'))
    t2 = clonar_tabla(t311, ['Conjunto de casos', 'Resultado', 'Fecha'], [
        ['Motor financiero (CP-F), 30 casos', 'Aprobados en cada cambio; verificación independiente en planilla: 70 de 70 valores coinciden.', 'Desde el 24/10/2026'],
        ['Iteración 1 (F), 60 casos', '55 de 60 en la primera ejecución; 60 de 60 después de corregir las 5 fallas (v0.2.0).', '29/10/2026'],
        ['Iteración 2 (G), 97 casos', '97 de 97 (v0.3.0).', '06/11/2026'],
        ['Iteración 3 (H), 98 casos, e integral de las iteraciones 1 a 3 (R)', 'Aprobadas (v0.4.0).', '11/11/2026'],
        ['Iteración 4 (I), 93 casos', 'Prueba funcional manual: 91 de 91 (v0.5.0). Batería de punta a punta: 208 de 208; con las observaciones de la '
                                     'cátedra del 18/11, 212 de 212.', '13 al 16/11/2026'],
        ['Integral, parte 4 (R-153 a R-182), 30 casos', 'Batería de punta a punta: 242 de 242, con 6 omitidos (capturas del manual). La ejecución manual '
                                                        'desde una instalación limpia está pendiente.', '19/11/2026'],
        ['Unitarias, de rutas y del motor financiero, 484 pruebas', 'Aprobadas, con 15.114 aserciones.', '23/11/2026'],
        ['Integración (IN), 92 casos y 3.382 pruebas', '3.378 aprobadas y 4 omitidas (rutas que todos los roles pueden usar, sin un rol para probar el '
                                                       '403); 78.297 aserciones.', '23/11/2026'],
        ['Punta a punta, iteraciones 1 a 4, 254 casos', 'Los 254 aprobados, incluidas las capturas del manual de usuario, con R-070 actualizado a la '
                                                       'decisión D-65.', '30/11/2026'],
        ['Rendimiento y concurrencia (RP), 8 casos', 'Percentil 95 entre 82 y 204 ms, con un límite de 2.000 ms (RNF-03), sin errores; RP-06 sin '
                                                     'duplicaciones (RNF-06); cálculo de punitorios en 132 s (RNF-10).', '17/11/2026'],
        ['Usabilidad y accesibilidad (U), 29 casos', '29 de 29, después de corregir 36 hallazgos (D-47).', '17/11/2026'],
        ['Seguridad (S), 16 casos, e IN-76 a IN-79', 'Aprobados. OWASP ASVS 5.0 nivel 1: 70 requisitos, 46 cumplidos, 10 corregidos, 14 que no aplican y '
                                                     'ningún desvío. Ley 25.326: 28 filas, 13 cumplidas, 9 corregidas, 5 organizativas y 1 que no aplica.', '23/11/2026'],
        ['Despliegue de prueba (DP), 17 casos', 'Aprobados: 40 pasos, 39 OK y 1 desvío aceptado de antemano (certificado autofirmado); sin fallas ni hallazgos. '
                                                'Instalación en unos 43 minutos y servidor operativo 58 segundos después de reiniciarse.', '29/11/2026'],
    ])
    e.append(t2)
    extra['t2'] = (t2, 'Resultados de la ejecución de las pruebas')
    # ------------------------------------------------------------------ 6.4
    e.append(parrafo(h2, '6.4 Cálculos financieros, rendimiento, seguridad y usabilidad'))
    e.append(P('Cálculos financieros. Los 30 casos de referencia cubren la amortización por sistema francés, las tasas y el costo financiero total, '
               'los punitorios, la imputación de pagos, la cancelación anticipada, la refinanciación, la capacidad de pago y el modelo de evaluación. '
               'Sus valores esperados se calcularon aparte, en Python con 40 dígitos y en una planilla, antes de implementar el motor (R3), y se '
               'aprueban solo con coincidencia exacta al centavo.'))
    e.append(P('Rendimiento. Con el volumen de referencia de RNF-03 (20.000 clientes y 30.000 créditos), las operaciones de la carga mixta '
               'respondieron con un percentil 95 de entre 82 y 204 ms, muy por debajo del límite de 2.000 ms, y sin errores. En la prueba de '
               'concurrencia no hubo duplicaciones cuando varios usuarios decidieron sobre lo mismo (RNF-06).'))
    e.append(P('Seguridad y protección de datos. Los 16 casos automáticos sostienen la lista de OWASP ASVS 5.0 nivel 1 (70 requisitos) y se '
               'completan con la lista de la Ley 25.326 (28 filas, que incluyen cinco de carácter organizativo). Ninguno de los requisitos queda '
               'como desvío: los que no se cumplían se corrigieron antes de la entrega.'))
    e.append(P('Usabilidad y accesibilidad. Se verificó WCAG 2.2 nivel AA, la adaptación a pantallas de 375 px, la jerarquía de acciones, los textos '
               'y la búsqueda de cliente en todas las pantallas. La auditoría encontró 36 hallazgos, corregidos antes de la reauditoría (D-47); el '
               'tema oscuro se verificó después con los casos U-26 a U-29.'))
    # ------------------------------------------------------------------ 6.5
    e.append(parrafo(h2, '6.5 Cobertura de código'))
    e.append(P('La medición del 23/11/2026 cubre Libraries, Services, Controllers, Filters, Adapters, Commands, Helpers y la capa de base de datos '
               'para SQL Server, con todos los niveles automáticos juntos. No cuenta las vistas, la configuración, las migraciones ni las semillas. '
               'El resultado global es de 89,1 % de las líneas (10.799 de 12.126), 67,7 % de los métodos y 38,2 % de las clases. Por nivel: '
               'finanzas, unitarias y rutas, 25,8 %; con integración, 74,0 %; la batería de punta a punta sola, 75,4 %.'))
    t3 = clonar_tabla(t321, ['Área', 'Cobertura de líneas'], [
        ['Libraries (incluye el motor financiero)', 'Entre 92,7 % y 100 %'],
        ['Services', 'Entre 80,2 % (Mantenimiento) y 96,4 % (Reportes)'],
        ['Controllers', '84,9 %'],
        ['Filters', '89,3 %'],
        ['Helpers', '96,8 %'],
        ['Adapters', '77,3 %'],
        ['Commands', '51,2 %'],
        ['Global de app', '89,1 %'],
    ])
    ancho_cols(t3, 0.40)
    e.append(t3)
    extra['t3'] = (t3, 'Cobertura de líneas por área al 23/11/2026')
    e.append(P('Las áreas más bajas tienen explicación. La batería no ejecuta algunos comandos de mantenimiento (geografía, descifrado de copias y envío '
               'de correos); los adaptadores reales no se ejecutan contra los servicios externos, que se reemplazan por simuladores; y en '
               'Mantenimiento quedan sin ejecutar las ramas de error de la copia y de la restauración (A3 y A4 de CU-61 y CU-63). El detalle está en '
               'el punto 6 del Plan de pruebas.'))
    # ------------------------------------------------------------------ 6.6
    e.append(parrafo(h2, '6.6 Defectos encontrados'))
    e.append(P('La tabla agrupa los defectos y hallazgos por el nivel que los encontró. Cada uno se corrigió y su caso se volvió a ejecutar; los '
               'detalles están en el plan de pruebas (7.9.4 para los de integración) y en el registro de cambios de cada versión.'))
    t4 = clonar_tabla(t311, ['Origen', 'Qué se encontró', 'Tratamiento'], [
        ['Iteración 1 (prueba funcional)', '5 fallas en la primera ejecución, de validación de datos y de estados de borde.',
         'Corregidas en la v0.2.0, con 8 correcciones en total; la validación de campos pasó a probarse por campo y clase de dato (D-51).'],
        ['Iteración 2', 'Una corrección tras la prueba funcional.', 'Versión v0.3.0.'],
        ['Iteración 3 (revisión previa y prueba integral)', '18 correcciones, entre ellas un error de cálculo en la cancelación anticipada con un pago '
                                                           'parcial previo (CU-97) y fechas en UTC que entre las 21:00 y las 24:00 proponían el día siguiente.',
         'Versión v0.4.0; la batería de punta a punta se automatizó (D-39) y se ejecuta al cierre de cada iteración (D-41).'],
        ['Iteración 4 (punta a punta)', '6 defectos, dos propios de SQL Server: un error 8124 en una consulta con agregados y una columna VARCHAR(10) '
                                        'demasiado corta.', 'Versión v0.5.0.'],
        ['Integral, parte 4', 'Una segunda restauración de copia quedaba bloqueada porque la base copiada tenía ejecuciones de procesos «en curso».',
         'Se cierran esas ejecuciones al restaurar (v0.7.0).'],
        ['Integración contra SQL Server (D-51)', '32 defectos (H-01 a H-32), por ejemplo campos enviados como lista que producían error 500, '
                                                  'textos con emoji que excedían el largo de NVARCHAR, comodines de búsqueda sin escapar y páginas de '
                                                  'error en inglés, y 7 observaciones (O-01 a O-07).',
         'Corregidos y cubiertos por clases de prueba; observaciones resueltas en D-52 a D-54.'],
        ['Usabilidad y accesibilidad', '36 hallazgos de la auditoría.', 'Corregidos (D-47) y reauditados: 29 de 29 casos.'],
        ['Seguridad y protección de datos', '10 requisitos de OWASP ASVS y 9 filas de la lista de la Ley 25.326 que no se cumplían.',
         'Corregidos (D-63, D-64) y verificados con las pruebas S e IN-76 a IN-79.'],
        ['Despliegue de prueba', 'Ninguno: sin fallas ni hallazgos.', 'No fueron necesarias correcciones del sistema ni del manual técnico.'],
    ])
    e.append(t4)
    extra['t4'] = (t4, 'Defectos y hallazgos por origen')
    e.append(P('Los defectos de acceso a datos solo aparecieron contra SQL Server y los de cálculo y de fechas, en la prueba integral; por eso la '
               'integración y la batería de punta a punta usan SQL Server real sobre una base aislada y se ejecutan en cada pull request y al '
               'cierre de cada iteración.'))
    # ------------------------------------------------------------------ 6.7
    e.append(parrafo(h2, '6.7 Estado y pendientes'))
    e.append(P('Con los resultados anteriores se cumplen los criterios técnicos de la Transición (Tabla 11). Quedan dos verificaciones previas a '
               'la entrega: la ejecución manual, desde una instalación limpia, de la parte 4 de la prueba integral (R-153 a R-182), que la batería de punta '
               'a punta ya recorre, y la repetición de la actualización y de las comprobaciones V-01, V-02 y V-04 del despliegue sobre la revisión que '
               'se etiquete como v1.0.0 (2.5).'))
    for x in e:
        ref.addnext(x)
        ref = x
    return ref
