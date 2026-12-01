# SIG-CCR · Sistema Integral de Gestión de Créditos, Cobranzas y Refinanciación

[![CI](https://github.com/ivanthoux/sigccr/actions/workflows/ci.yml/badge.svg?branch=develop)](https://github.com/ivanthoux/sigccr/actions/workflows/ci.yml)
[![Calidad nocturna](https://github.com/ivanthoux/sigccr/actions/workflows/nocturna.yml/badge.svg)](https://github.com/ivanthoux/sigccr/actions/workflows/nocturna.yml)
[![Despliegue](https://github.com/ivanthoux/sigccr/actions/workflows/despliegue.yml/badge.svg)](https://github.com/ivanthoux/sigccr/actions/workflows/despliegue.yml)

Sistema web para una entidad financiera no bancaria: otorgamiento de créditos con evaluación crediticia, caja y cobranzas, morosidad, refinanciación, campañas, portal de autogestión de clientes, reportes de gestión, copias de seguridad y auditoría. Es el Trabajo Final de la carrera, desarrollado con el Proceso Unificado (UP/RUP) y una arquitectura MVC por servicios.

**Versión 1.0.1** (la 1.0.0 se entregó el 30/11/2026): los 108 casos de uso de los once subsistemas, 86 tablas en SQL Server y las pruebas automáticas de la tabla de [Pruebas](#pruebas).

Stack: PHP 8.3 · CodeIgniter 4.7 · SQL Server 2022 (CU28) · Bootstrap 5.3 · Docker (WSL 2 en desarrollo, Docker Engine en producción) · Playwright y Apache JMeter para las pruebas.

## Documentación

| Documento | Contenido |
|---|---|
| [docs/manual_tecnico.md](docs/manual_tecnico.md) | Instalación, configuración, despliegue y actualización en producción, copias de seguridad, procesos programados y operación. |
| [docs/decisiones.md](docs/decisiones.md) | Registro de decisiones de análisis y diseño (D-01 en adelante), con su contexto y justificación. |
| [docs/pruebas/](docs/pruebas/) | Pruebas funcionales de cada iteración y la integral, rendimiento, usabilidad y accesibilidad, y el acta del despliegue de prueba. |
| [docs/seguridad/](docs/seguridad/) | Listas de comprobación OWASP ASVS 5.0 nivel 1 y Ley 25.326, y política de dependencias. |
| [docs/modelo-datos/](docs/modelo-datos/) | Especificación del modelo de datos (`spec.py`), generador de las migraciones y diagramas entidad-relación. |
| [docs/diseno/](docs/diseno/) | Arquitectura, diagramas de secuencia y de estados, y la revisión de los diagramas. |
| [docs/inventario_artefactos_rup.md](docs/inventario_artefactos_rup.md) | Artefactos del proceso y dónde está cada uno. |
| [CHANGELOG.md](CHANGELOG.md) · [CONTRIBUTING.md](CONTRIBUTING.md) | Cambios por versión; ramas, commits y versiones. |

El documento del Trabajo Final, el manual de usuario, el diccionario de datos y el Plan de pruebas se entregan aparte, en formato Word y PDF.

## Contenido del repositorio

| Ruta | Contenido |
|---|---|
| `app/Controllers/` | Panel (`Admin/`), portal de clientes (`Portal/`), API de notificaciones de pago y estado del sistema. Sin reglas de negocio: un método de servicio por operación (RNF-05). |
| `app/Services/` | Casos de uso por subsistema, con transacciones, bloqueos y `version_fila` (RN-24), auditoría y alertas. |
| `app/Libraries/` | Reglas de negocio sin acceso a datos: motor financiero (`Finanzas/`: BCMath, sistema francés, TEA y CFTEA, punitorios, capacidad de pago, refinanciación), validación, evaluación, caja, cartera, campañas y reportes. |
| `app/Adapters/` | Servicios externos detrás de interfaces, con simulador: Central de Deudores y padrón del BCRA, correo SMTP y pasarela de pagos (solo simulador en esta versión). |
| `app/Commands/` | Procesos programados (evaluación, punitorios, vencimientos, campañas, conciliación, copias, régimen informativo) y `sigccr:verificar-entorno`. |
| `app/Filters/` | Sesión, permisos por ruta y rol, límite de intentos, mantenimiento del portal, HTTPS y CSRF. |
| `app/Database/` | 37 migraciones generadas desde `docs/modelo-datos/spec.py` y las semillas (roles, permisos, parámetros, Administrador inicial, demostración y rendimiento). |
| `app/Views/` | Vistas Bootstrap 5 del panel, del portal, de los correos y de los documentos imprimibles. |
| `docker/`, `docker-compose.yml` | Contenedores `web` (Nginx), `app` (PHP-FPM), `scheduler` (cron) y `db` (SQL Server); `mailpit` opcional para el correo de desarrollo. |
| `tests/` | Pruebas de todos los niveles (ver [Pruebas](#pruebas)) y el cálculo de referencia independiente en Python (`tests/referencia/`). |

## Instalación en desarrollo (Windows + WSL 2)

Requisitos: Docker Desktop con integración WSL 2, y el repositorio clonado **dentro del sistema de archivos de WSL** (por ejemplo `~/proyectos/sigccr`), no en `/mnt/c`, para que el montaje sea rápido. Para producción, seguir el [manual técnico](docs/manual_tecnico.md) (sección 5).

```bash
# 1. Variables de los contenedores y certificado de desarrollo
cp .env.docker.example .env.docker          # editar MSSQL_SA_PASSWORD (sin $, comillas ni espacios)
sh docker/nginx/generar-certificado.sh

# 2. Imagen de PHP (incluye msodbcsql18, sqlsrv, pdo_sqlsrv, bcmath y pcov)
docker compose build

# 3. Estructura de CodeIgniter 4, dependencias y .env
docker compose run --rm --no-deps app bash docker/bootstrap.sh
#    editar .env: database.default.password (sigccr_app) y database.migraciones.password (sigccr_owner);
#    database.copias.password (sigccr_copias, copias de seguridad) la genera inicializar.sh si queda vacía

# 4. Servicios
docker compose up -d
docker compose ps                           # esperar a que db figure como healthy

# 5. Inicializar y verificar en un paso: base e inicios de sesión, migraciones, semillas, Administrador inicial
#    (pide sus datos o los toma de SIGCCR_ADMIN_*), verificar-entorno, pruebas del motor financiero y /estado
docker compose exec app bash docker/inicializar.sh
```

`inicializar.sh` toma las contraseñas del `.env` y de `.env.docker`, se puede repetir sin efectos adversos y deja su salida en `inicializar.log`. Los pasos sueltos, por si hace falta repetir alguno:

```bash
docker compose exec app composer migrar      # SIGCCR_DB_GRUPO=migraciones php spark migrate --all
docker compose exec app composer semillas    # SIGCCR_DB_GRUPO=migraciones php spark db:seed SigccrSeeder
docker compose exec app bash -c 'SIGCCR_DB_GRUPO=migraciones php spark db:seed AdministradorInicialSeeder'
docker compose exec app php spark sigccr:verificar-entorno
docker compose exec app composer test:finanzas
docker compose exec app composer cobertura   # informe en build/cobertura/index.html
curl -k https://localhost/estado
```

Las migraciones y los seeders se ejecutan con el propietario del esquema (`SIGCCR_DB_GRUPO=migraciones`): CodeIgniter guarda el historial de migraciones con el grupo por defecto y `sigccr_app` no tiene permiso para crear tablas.

**Copias de seguridad (CU-61 a CU-63, D-45):** las genera y restaura el contenedor `scheduler` con el inicio de sesión `sigccr_copias` (BACKUP en la base y `dbcreator`), que crea `inicializar.sh`. El panel solo las solicita y las descarga, porque monta el volumen `backups` de solo lectura. La copia automática corre a las 02:00 (`copias:generar`) y las pedidas desde el panel, cada minuto (`copias:procesar`). Las copias se cifran con una clave derivada de `encryption.key`: **sin esa clave no se pueden descifrar**, así que hay que resguardarla en un lugar seguro, separada de las copias que se llevan fuera del servidor. Una copia descargada se descifra con `php spark copias:descifrar <copia.sccr> <destino.zip>`.

**Panel administrativo:** `https://localhost/admin/login`, con el correo y la contraseña del Administrador inicial. En desarrollo los correos (por ejemplo, el enlace de recuperación de acceso) no se envían: el simulador los guarda en `writable/correos/` dentro del contenedor. Para ver el último con su enlace: `docker compose exec app php spark sigccr:correos` (o `sigccr:correos 5` para los cinco últimos).

**Correo de desarrollo con Mailpit (D-49):** para ver los correos en el navegador, como los recibiría el destinatario:

1. Levantar Mailpit, una sola vez: `docker compose --profile correo up -d`. Queda activo aunque se reinicie Docker.
2. En el `.env`, cambiar el correo a SMTP:
   ```
   sigccr.adaptadorComunicaciones = real
   sigccr.smtpHost = mailpit
   sigccr.smtpPuerto = 1025
   sigccr.smtpCifrado =
   ```
3. Abrir `http://localhost:8025`. Llegan todos los correos del panel, del portal y de los procesos, con sus enlaces; ninguno sale del equipo.

Las direcciones que simulan errores de envío (`falla.transitoria@…`, `falla.definitiva@…`, `incierto@…`) solo funcionan con el simulador: para probarlas se vuelve a `sigccr.adaptadorComunicaciones = simulador`. La batería de punta a punta usa siempre el simulador. Si el `.env` está en SMTP, `tests/e2e/ejecutar.sh` lo cambia mientras corre y lo restaura al terminar.

**Portal de clientes:** un cliente registrado activa su acceso en `https://localhost/portal/activar` con su documento (o CUIT) y su correo verificado (CU-04), y después ingresa en `https://localhost/portal/login` con ese correo y su contraseña (CU-01 a CU-03). La cuenta de un cliente no sirve para el panel ni la de un usuario interno para el portal (RN-08). **Cola de comunicaciones:** el contenedor scheduler ejecuta `comunicaciones:enviar` cada minuto para los reintentos (CU-95); a mano: `docker compose exec app php spark comunicaciones:enviar`. Con `sigccr.adaptadorComunicaciones = real` y los datos `sigccr.smtp*` del `.env`, los correos salen por SMTP.

**Problemas frecuentes**

- *db unhealthy* y en `docker compose logs db` aparece `Login failed for user 'sa'`: la contraseña de `.env.docker` cambió después del primer arranque y el volumen conserva la original. Con la base vacía: `docker compose down -v && docker compose up -d`.
- *No tests executed!* con `Configuration: phpunit.dist.xml`: es el archivo del appstarter; borrarlo (`rm phpunit.dist.xml`). Los scripts de Composer ya indican `-c phpunit.xml.dist`.
- *404 de Nginx en todas las páginas* (incluso `/estado`) después de `git pull` o de cambiar de rama: el contenedor web quedó apuntando a la carpeta `public/` anterior. Recrear los contenedores de la aplicación (la base no se toca): `docker compose up -d --force-recreate web app scheduler`. Conviene hacerlo siempre después de un `git pull`.
- *Cache unable to write to writable/cache*: el volumen de `writable/` se recreó vacío. Desde esta versión el contenedor lo prepara al arrancar: `docker compose up -d --force-recreate app scheduler`.

## Pruebas

| Nivel | Cantidad | Cómo se ejecuta | Dónde corre |
|---|---|---|---|
| Unitarias: reglas, validación y seguridad, sin base de datos | 358 | `composer test:unitarias` | CI, en cada *pull request* |
| … de ellas, motor financiero (casos de referencia de RNF-15) | 79 | `composer test:finanzas`; `composer cobertura` exige 90 % de líneas | CI |
| Rutas (autorización de cada ruta con cada rol) | 48 | `vendor/bin/phpunit --testsuite Rutas` | CI |
| Integración contra SQL Server (D-51) | 3.383 | `docker compose exec app composer test:integracion` | CI |
| Punta a punta con Playwright | 254 | `bash tests/e2e/ejecutar.sh` (opciones abajo) | PR a `main`, todas las noches y a pedido |
| Cobertura global de líneas de `app/` | 89,3 % (01/12) | Flujo *Calidad nocturna*: los tres niveles unidos, mínimo 88 % | Todas las noches |
| Instalación, actualización y vuelta atrás | Manual técnico 3, 5.1 a 5.3 | `tests/despliegue/` (instalar, actualizar, verificar) | Flujo *Despliegue* |
| Rendimiento (RNF-03, RNF-06, RNF-07, RNF-10) | Apache JMeter | `tests/rendimiento/ejecutar.sh` | Flujo *Rendimiento*, a pedido |
| Análisis estático | PSR-12 y PHPStan nivel 6, sin hallazgos | `composer cs` y `composer stan` | CI (obligatorio) |

Los valores esperados del motor financiero se recalculan de forma independiente con `python3 tests/referencia/casos_referencia.py`. `tests/_local/` es un ejecutor mínimo para correr esas pruebas sin Composer ni BCMath; en el proyecto se usa PHPUnit.

**Integración (D-51).** Verifica cada campo de cada formulario con cada clase de dato de su tipo y los controles comunes de cada operación (sesión, permiso, token CSRF, versión de fila, identificadores) contra SQL Server. `tests/feature/preparar_base.sh` recrea la base `sigccr_pruebas` en cada ejecución: la base de desarrollo no se toca. Un caso suelto: `vendor/bin/phpunit -c phpunit.xml.dist --testsuite Integracion --filter IN-09`.

**Punta a punta.**

```bash
bash tests/e2e/ejecutar.sh                 # todas, con la base vacía
bash tests/e2e/ejecutar.sh --grep R-01     # solo los casos que coinciden
E2E_CONSERVAR=1 bash tests/e2e/ejecutar.sh # deja la pila levantada al terminar
E2E_CAPTURAS=1 bash tests/e2e/ejecutar.sh  # además genera las capturas del manual de usuario
```

Levanta una pila aparte (proyecto `sigccr_e2e`, puertos 18080 y 18443) con SQL Server vacío y recorre el circuito de la prueba funcional integral (`docs/pruebas/prueba_funcional_integral_1_a_4.md`); cada prueba lleva el identificador de su caso (R-xxx o I-xx). El informe con las capturas queda en `tests/e2e/informe/index.html`.

## Integración continua

| Flujo | Cuándo | Qué hace |
|---|---|---|
| `ci.yml` | Cada *push* a `main` o `develop` y cada *pull request* | Auditoría de dependencias, PSR-12, PHPStan, motor financiero con cobertura, unitarias, rutas e integración contra SQL Server. |
| `e2e.yml` | *Pull request* a `main` y a pedido (D-41) | Batería de punta a punta; a pedido, publica las capturas del manual en la rama `capturas-manual`. |
| `nocturna.yml` | Todas las noches sobre `develop` y a pedido (D-66) | Batería de punta a punta y cobertura global con su mínimo; si existe el secreto `SONAR_TOKEN`, envía la cobertura a SonarCloud. |
| `despliegue.yml` | Cambios en lo que interviene en la instalación, todos los lunes y a pedido (D-66) | Instalación limpia en modo producción, actualización desde la última versión publicada con datos y copia previa, y vuelta atrás. |
| `rendimiento.yml` | A pedido y cuando cambian sus pruebas | Pruebas de carga y concurrencia; publica los resultados en la rama `rendimiento-resultados`. |

SonarCloud analiza cada *pull request*. Con el secreto `SONAR_TOKEN` el análisis pasa al CI: `ci.yml` analiza los *pull request* y `main`, y la Calidad nocturna analiza `develop` con la cobertura global. Para activarlo: crear un token en SonarCloud, guardarlo como secreto `SONAR_TOKEN` del repositorio y desactivar el análisis automático del proyecto (*Administration → Analysis Method*). La configuración está en `sonar-project.properties`.

## Actualizar la versión de SQL Server (D-62)

La imagen está fija en una actualización acumulativa (hoy `2022-CU28-ubuntu-22.04`) para que el entorno no cambie solo. Para actualizarla: elegir la etiqueta nueva en <https://mcr.microsoft.com/v2/mssql/server/tags/list>, cambiarla en `docker-compose.yml` y en `.github/workflows/ci.yml`, abrir el *pull request* y esperar que pasen la integración, la prueba de punta a punta y, antes de publicar, la de rendimiento. En el equipo de desarrollo: `docker compose pull db && docker compose up -d db`.

La conexión cifrada con SQL Server y el certificado TLS de producción están en el [manual técnico](docs/manual_tecnico.md) (4.3 y 4.4).

## Seguimiento del proyecto

- Tareas: [issues](https://github.com/ivanthoux/sigccr/issues), agrupadas en un [hito por fase](https://github.com/ivanthoux/sigccr/milestones) del cronograma (2.2).
- Flujo de trabajo, ramas y versiones: [CONTRIBUTING.md](CONTRIBUTING.md).
- Decisiones de diseño: [docs/decisiones.md](docs/decisiones.md).
- Cambios por versión: [CHANGELOG.md](CHANGELOG.md).

## Convenciones

- PSR-12 (`composer cs`) y PHPStan nivel 6 (`composer stan`), obligatorios en el CI (RNF-05).
- Importes siempre como cadenas o `Decimal`, nunca `float` (RNF-15). El controlador `sqlsrv` devuelve los decimales como texto y puede omitir el cero inicial (`.5`); `Decimal::of()` lo admite.
- Instantes en UTC (`DATETIMEOFFSET`), fechas de negocio en America/Argentina/Buenos_Aires (3.5.1).
- Los controladores no contienen reglas de negocio: llaman a un método de servicio por operación (RNF-05).
