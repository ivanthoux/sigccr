"""J03: capítulo 5, Implementación. Cifras tomadas del repositorio (rama develop) al 29/11/2026."""
from contenido import clonar_tabla, texto_de
from j02b import parrafo


def implementacion(ch, body, extra):
    t311 = ch[311]
    h1, h2, intro = ch[326], ch[327], ch[320]
    assert texto_de(h1).startswith('3. Requerimientos') and texto_de(h2).startswith('3.1 ')
    P = lambda t: parrafo(intro, t)
    H1 = lambda t: parrafo(h1, t)
    H2 = lambda t: parrafo(h2, t)
    e = []
    e.append(H1('5. Implementación'))
    e.append(P('Este capítulo resume cómo se construyó el SIG-CCR: las tecnologías y sus versiones, el tamaño y la organización del código, '
               'las guías de programación, la integración continua, la gestión de la configuración y las versiones construidas. La estructura '
               'del software está en 4.4, el diseño de cada iteración en 4.5 y la verificación en el capítulo de Pruebas. Las cifras '
               'corresponden a la rama develop al 29/11/2026.'))
    # ------------------------------------------------------------------ 5.1
    e.append(H2('5.1 Entorno y tecnologías'))
    e.append(P('El sistema se construye y se ejecuta en contenedores Docker, con las mismas versiones en desarrollo, en la integración '
               'continua y en producción (RNF-04). Las bibliotecas de la interfaz se sirven desde el propio servidor, sin CDN, para que el '
               'panel funcione en una red sin salida a Internet.'))
    t1 = clonar_tabla(t311, ['Componente', 'Uso', 'Versión'], [
        ['PHP', 'Lenguaje del servidor. Imagen php:8.3-fpm-bookworm con bcmath, intl, mbstring y los controladores sqlsrv y pdo_sqlsrv '
                '(ODBC 18 de Microsoft).', '8.3'],
        ['CodeIgniter', 'Framework MVC: rutas, filtros, vistas, comandos y migraciones.', '4.7.5'],
        ['SQL Server', 'Base de datos (RNF-06), con versión acumulativa fija (D-62). Developer en desarrollo y Express en producción.', '2022 CU28'],
        ['Nginx', 'Servidor web con HTTPS (TLS 1.2 y 1.3).', '1.27'],
        ['Bootstrap e íconos', 'Interfaz adaptable del panel y del portal (RNF-02, RNF-07).', '5.3.3; íconos 1.11.3'],
        ['DataTables y jQuery', 'Listados con búsqueda, filtros y paginación en el servidor.', '2.3.8; 3.7.1'],
        ['PHPUnit', 'Pruebas unitarias, de rutas y de integración.', '10.5'],
        ['PHPStan y PHP_CodeSniffer', 'Análisis estático (nivel 6) y convención PSR-12 (RNF-05).', '2.x; 3.x'],
        ['Playwright y JMeter', 'Pruebas de punta a punta con navegador y pruebas de rendimiento y concurrencia (RNF-03).', '1.49.1; 5.6'],
        ['Docker y Compose', 'Contenedores web, app, scheduler y db (manual técnico, sección 1).', 'Compose v2 o posterior'],
        ['GitHub Actions, SonarQube Cloud y Dependabot', 'Integración continua, análisis estático y de seguridad, y actualización de dependencias.', '—'],
    ])
    e.append(t1)
    extra['t1'] = (t1, 'Tecnologías y versiones utilizadas')
    # ------------------------------------------------------------------ 5.2
    e.append(H2('5.2 Organización y tamaño del código'))
    e.append(P('El código sigue la estructura de paquetes de 4.4.3. La tabla indica qué contiene cada parte y su tamaño: cantidad de archivos '
               'PHP y de líneas.'))
    t2 = clonar_tabla(t311, ['Parte', 'Contenido', 'Archivos y líneas'], [
        ['app/Controllers', 'Controladores del panel (Admin), del portal (Portal), de las notificaciones de la pasarela y del simulador.', '58 · 4.697'],
        ['app/Services', 'Trece paquetes de servicios: uno por subsistema y los comunes. Concentran las reglas de negocio y las transacciones.', '48 · 13.627'],
        ['app/Libraries', 'Dieciséis áreas de cálculo y utilidades, entre ellas el motor financiero (Decimal, amortización francesa, punitorios, '
                          'capacidad de pago, imputación de pagos) y el calendario hábil.', '74 · 8.507'],
        ['app/Filters', 'Autenticación, permisos por ruta, límite de intentos, mantenimiento del portal, restauración y búsqueda por POST.', '6 · 248'],
        ['app/Commands', 'Once procesos programados, cuatro comandos auxiliares y la clase base.', '16 · 930'],
        ['app/Adapters', 'Contratos de integración y sus implementaciones: BCRA, correo SMTP y simuladores.', '14 · 798'],
        ['app/Views', 'Vistas de Bootstrap del panel y del portal.', '177 · 11.145'],
        ['app/Config', 'Configuración, rutas y filtros.', '46 · 4.753'],
        ['app/Database', 'Treinta y siete migraciones, diez semillas y clases de apoyo.', '52 · 2.043'],
        ['Otros de app', 'Funciones auxiliares e idioma.', '11 · 561'],
        ['Total de app', 'Además, 74 scripts SQL de las migraciones en app/Database/Sql.', '502 · 47.309'],
        ['tests', 'Pruebas unitarias (56 archivos, 5.199 líneas), de integración (26, 6.746) y de rutas (10, 1.205), y 23 archivos de '
                  'especificación de punta a punta.', '92 · 13.150'],
    ])
    e.append(t2)
    extra['t2'] = (t2, 'Tamaño del código al 29/11/2026')
    e.append(P('Los servicios concentran la lógica de cada subsistema y las bibliotecas el cálculo; los controladores solo reciben la petición, '
               'invocan un servicio y devuelven la vista o el JSON (4.4.2). No hay modelos por tabla: los servicios usan el Query Builder '
               '(D-15).'))
    # ------------------------------------------------------------------ 5.3
    e.append(H2('5.3 Guías de programación'))
    e.append(P('Convención y análisis estático. El código de la aplicación y de las pruebas sigue PSR-12 (PHP_CodeSniffer, sin límite de largo '
               'de línea), salvo las vistas y la configuración. PHPStan, en nivel 6, revisa bibliotecas, servicios, adaptadores, comandos y '
               'filtros. Ambos se ejecutan en cada pull request (RNF-05).'))
    e.append(P('Estructura. El controlador es delgado, el servicio aplica la regla y la biblioteca calcula. Las bibliotecas del motor '
               'financiero no dependen del framework, de modo que se prueban sin base de datos.'))
    e.append(P('Datos. Todo acceso usa el Query Builder con consultas parametrizadas (RNF-12). BaseService concentra la transacción, el bloqueo '
               'de filas y la actualización condicionada por version_fila (RNF-06). Las fechas se registran como datetimeoffset en UTC.'))
    e.append(P('Importes. Se calculan con BCMath mediante la clase Decimal y las reglas de redondeo de la amortización (RN-50), nunca con '
               'números de punto flotante.'))
    e.append(P('Nombres y mensajes. Los nombres del dominio usan los términos del glosario (3.4) y los mensajes al usuario están en español. '
               'Los commits siguen Conventional Commits, en español, y citan los casos de uso y las reglas que implementan.'))
    e.append(P('Dependencias y secretos. Las contraseñas y claves están solo en .env y .env.docker, que no se versionan. composer audit se '
               'ejecuta en cada integración, Dependabot propone actualizaciones cada semana y de inmediato ante un aviso de seguridad, y los plazos '
               'de corrección están en docs/seguridad/politica_dependencias.md (D-63).'))
    # ------------------------------------------------------------------ 5.4
    e.append(H2('5.4 Integración continua y calidad'))
    e.append(P('GitHub Actions ejecuta tres flujos y SonarQube Cloud analiza cada pull request. La rama main solo recibe pull requests con la '
               'integración continua en verde.'))
    t3 = clonar_tabla(t311, ['Flujo', 'Qué verifica', 'Cuándo'], [
        ['CI: Motor financiero y calidad de código',
         'Sintaxis de PHP, pruebas unitarias, autorización de cada ruta con cada rol, motor financiero con cobertura mínima del 90 % (RNF-15), '
         'cálculo independiente de referencia (R3), modelo de datos alineado con las migraciones, PSR-12, PHPStan y auditoría de dependencias.',
         'Push a main y develop; cada pull request'],
        ['CI: Integración contra SQL Server',
         'SQL Server 2022 y ODBC 18 reales, con contraseñas aleatorias por ejecución y una base aislada; pruebas de integración por campo y por '
         'clase de dato (D-51).', 'Ídem'],
        ['E2E',
         'Batería de punta a punta con navegador (Playwright) sobre una pila aparte, ejecutada al cierre de cada iteración (D-41); también '
         'genera las capturas del manual de usuario.', 'Pull request a main y a pedido'],
        ['Rendimiento',
         'Carga mixta y concurrencia con JMeter sobre el volumen de referencia (RNF-03, RNF-06); publica sus resultados en una rama aparte.',
         'Cambios en tests/rendimiento y a pedido'],
        ['SonarQube Cloud',
         'Análisis estático y de seguridad con Quality Gate. Al 29/11/2026: Quality Gate aprobado y 0 puntos de seguridad (security hotspots) '
         'por revisar, con calificación A.', 'Cada pull request'],
    ])
    e.append(t3)
    extra['t3'] = (t3, 'Flujos de integración continua y calidad')
    # ------------------------------------------------------------------ 5.5
    e.append(H2('5.5 Gestión de la configuración'))
    e.append(P('Git y GitHub registran cada cambio. La rama main contiene las versiones entregables y develop integra la iteración en curso; '
               'cada cambio nace de develop en una rama feature, fix o docs y vuelve por pull request. Al cerrar una iteración, develop se integra '
               'en main y se etiqueta la versión (CONTRIBUTING.md).'))
    e.append(P('Cada pull request indica los casos de uso y las reglas que implementa, cómo se probó y si cambia el modelo de datos o la '
               'documentación. Hasta el 29/11/2026 la rama develop reúne 393 commits y 148 pull requests integrados. Las actividades se siguen '
               'como issues agrupados en un milestone por iteración, y las decisiones de diseño y sus cambios se registran en docs/decisiones.md '
               '(D-01 a D-65), con su justificación y la validación correspondiente.'))
    # ------------------------------------------------------------------ 5.6
    e.append(H2('5.6 Versiones construidas'))
    e.append(P('El versionado es semántico, con una etiqueta en main por cada hito o punto de control. Los cambios de cada versión están en '
               'CHANGELOG.md.'))
    t4 = clonar_tabla(t311, ['Versión', 'Contenido', 'Fecha'], [
        ['v0.1.0', 'Fin de Elaboración: arquitectura ejecutable verificada.', '24/10/2026'],
        ['v0.2.0', 'Control 1: iteración 1 (SS-01, SS-02, SS-03 y SS-10) y motor financiero aprobado por sus casos de referencia.', '29/10/2026'],
        ['v0.3.0', 'Control 2: iteración 2 (SS-04 y SS-05) con las observaciones de la presentación del 02/11.', '06/11/2026'],
        ['v0.4.0', 'Control 3: iteración 3 (SS-05 y SS-06): caja sin efectivo, cobranza, punitorios, pagos electrónicos, saldos a favor, '
                   'refinanciación, cancelación anticipada, contrato y revocación.', '11/11/2026'],
        ['v0.5.0', 'Fin de Construcción: iteración 4 (SS-07, SS-08, SS-09, SS-11 y el régimen informativo de SS-06).', '16/11/2026'],
        ['v0.6.0', 'Transición: auditoría de diseño y accesibilidad (D-47), auditoría campo a campo (D-48), tema oscuro (D-50), pruebas de '
                   'rendimiento (D-46) y de integración (D-51), observaciones de la cátedra (D-55 a D-58) y consulta al BCRA (D-60).', '19/11/2026'],
        ['v0.7.0', 'Seguridad y protección de datos: listas de OWASP ASVS 5.0 nivel 1 (D-63) y de la Ley 25.326 (D-64), CU-107 y CU-108; '
                   'cobertura global de las pruebas automáticas: 89,1 %.', '24/11/2026'],
        ['v1.0.0', 'Entrega final: simulaciones que superan la capacidad de pago (D-65), datos para la presentación, manual de usuario v1.0 y '
                   'documentación final.', '30/11/2026'],
    ])
    e.append(t4)
    extra['t4'] = (t4, 'Versiones construidas')
    e.append(P('Los cambios posteriores a la v0.7.0 (D-65, datos para la presentación y la documentación) se publicaron en la '
               'v1.0.0. La instalación y la actualización de una versión se describen en el plan de despliegue (2.5) y en el manual técnico.'))
    ref = ch[1422]
    for x in e:
        ref.addnext(x)
        ref = x
    return ref
