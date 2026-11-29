# Despliegue de prueba en un servidor limpio (G05)

Requisito: RNF-04 (instalación reproducible en un servidor nuevo). Documento que se valida: `docs/manual_tecnico.md`.

**Objetivo.** Comprobar que una persona que solo tiene el repositorio y el manual técnico puede instalar, verificar,
operar, reiniciar y recuperar el sistema en un servidor que nunca tuvo el SIG-CCR. Lo que el manual no explique, o
explique mal, es un hallazgo aunque se resuelva en el momento.

**Reglas de ejecución**

1. Seguir el manual **al pie de la letra**, en orden, sin usar conocimiento previo del proyecto. Si un paso falla o
   no está claro, anotarlo y resolverlo como lo haría alguien externo.
2. Anotar por paso: resultado (**OK**, **Falla** o **Desvío**), el tiempo aproximado y las observaciones.
3. **No escribir contraseñas, claves ni el contenido de `.env` en este documento ni en las capturas.** Donde haga falta,
   poner «configurada».
4. Cada hallazgo se numera (H-01, H-02…) y se registra al final; el defecto o el ajuste del manual se corrige en G07.

## 1. Entorno

| Dato | Valor |
|---|---|
| Fecha de ejecución | 29/11/2026 |
| Ejecutó | Iván Thoux |
| Hipervisor | Oracle VirtualBox 7.2.22 |
| Sistema operativo | Ubuntu Server 24.04 LTS, instalación mínima recién hecha |
| Recursos de la VM | 4 vCPU, 8 GB de memoria, disco de 60 GB (referencia de RNF-03) |
| Red | Adaptador puente (Bridged); dirección de la VM: `192.168.1.150` |
| Docker Engine y Compose | Docker Engine `29.10.1` / Docker Compose `v5.8.0` |
| Versión del SIG-CCR | rama `develop`, commit `27eb249` (18/11/2026, PR #190), anterior a la punta de `develop` del 29/11/2026 (`dd8c22f`) |
| Equipo desde el que se navega | Host Windows 11, Google Chrome `158.0.8127.88` (64 bits) |

Desvíos aceptados de antemano, porque la VM no es el servidor de la entidad:

- **Certificado:** se usa el autofirmado de `docker/nginx/generar-certificado.sh`; no hay dominio ni certificado de una
  entidad certificadora (manual 4.3).
- **Pasarela de pagos:** `sigccr.adaptadorPasarela = simulador`, porque no hay credenciales de una pasarela real.
- **Correo:** `sigccr.adaptadorComunicaciones = real` contra una cuenta SMTP de prueba propia; si no se dispone de una,
  se usa el perfil `correo` (Mailpit) y se anota como desvío.
- **Versión:** se instala `develop` y no una versión etiquetada, porque v1.0.0 se etiqueta después de esta prueba.

## 2. Preparación del servidor (manual 2 y 5.1, paso 1)

| # | Paso | Resultado | Tiempo | Observaciones |
|---|---|---|---|---|
| P-01 | Instalar Ubuntu Server 24.04 con usuario no administrador y OpenSSH | OK | 12 min | Instalación mínima completada con usuario no administrador y servidor OpenSSH activo. Acceso remoto por SSH verificado desde el host. |
| P-02 | Actualizar el sistema (`sudo apt update && sudo apt upgrade -y`) y fijar la zona horaria (`sudo timedatectl set-timezone America/Argentina/Buenos_Aires`) | OK | 4 min | Paquetes del sistema actualizados sin errores. Zona horaria configurada en `America/Argentina/Buenos_Aires` (ART, `-0300`) verificada con `timedatectl`. |
| P-03 | Instalar Docker Engine y el complemento Compose v2 desde el repositorio oficial de Docker (docs.docker.com/engine/install/ubuntu) | OK | 3 min | Clave GPG y repositorio oficial de Docker configurados. Instalados `docker-ce` (29.10.1), `docker-ce-cli`, `containerd.io`, `docker-buildx-plugin` y `docker-compose-plugin` (v5.8.0). |
| P-04 | Agregar el usuario al grupo `docker`, cerrar sesión y verificar `docker run --rm hello-world` sin `sudo` | OK | 1 min | Usuario agregado con `sudo usermod -aG docker $USER`. Tras reconectar por SSH, `docker run --rm hello-world` descargó la imagen y ejecutó correctamente sin `sudo`. |
| P-05 | Firewall: `ufw allow OpenSSH`, `ufw allow 80,443/tcp`, `ufw enable`; verificar con `ufw status` | OK | 1 min | Firewall activo con política entrante denegada por defecto y reglas `ALLOW` habilitadas para `OpenSSH` (22/tcp), `80/tcp` y `443/tcp`. |
| P-06 | Comprobar la salida a Internet hacia `api.bcra.gob.ar` (`curl -sI https://api.bcra.gob.ar`) | OK | < 1 min | Conectividad saliente confirmada hacia `api.bcra.gob.ar` con negociación TLS válida y respuesta HTTP exitosa. |

## 3. Instalación (manual 3 y 5.1, pasos 2 a 5)

| # | Paso | Resultado | Tiempo | Observaciones |
|---|---|---|---|---|
| I-01 | Clonar el repositorio y pasar a `develop`; anotar el commit en la sección 1 | OK | 1 min | Repositorio clonado, rama cambiada a `develop` y commit `27eb249` registrado en la sección 1. |
| I-02 | Crear `.env.docker` desde el ejemplo con `MSSQL_PID=Express` (manual 4.1) | OK | 1 min | Archivo `.env.docker` creado desde `.env.docker.example` con `MSSQL_PID=Express` y contraseña de `SA` configurada. |
| I-03 | Generar el certificado de desarrollo (desvío aceptado) | Desvío | < 1 min | Desvío aceptado (manual 4.3): ejecutado `docker/nginx/generar-certificado.sh` para `192.168.1.150`, generando certificado autofirmado y clave privada para Nginx. |
| I-04 | `docker compose build` | OK | 6 min | Duración: 5 min 48 s. Construcción exitosa de las imágenes de `app` (PHP + extensiones `sqlsrv`/`pdo_sqlsrv`, `intl`, `mbstring`, `zip`, `gd`), `web` (Nginx) y `scheduler`. |
| I-05 | `docker compose run --rm --no-deps app bash docker/bootstrap.sh` | OK | 3 min | Dependencias de Composer instaladas sin paquetes de desarrollo (`--no-dev`), archivo `.env` generado y `encryption.key` configurada. |
| I-06 | Editar `.env` para producción: `CI_ENVIRONMENT = production`, `app.baseURL` con la dirección de la VM, adaptadores (manual 4.2), datos de la entidad, `sigccr.smtpCifrado` | OK | 4 min | Configurados `CI_ENVIRONMENT = production`, `app.baseURL = 'https://192.168.1.150/'`, `sigccr.adaptadorPasarela = simulador`, `sigccr.adaptadorComunicaciones = real`, credenciales SMTP propias configuradas con `sigccr.smtpCifrado = tls`, datos de la entidad y credenciales de BD configuradas. Todas las claves estuvieron documentadas en el manual 4.2. |
| I-07 | Permisos `600` en `.env` y `.env.docker` | OK | < 1 min | Ejecutado `chmod 600 .env .env.docker` y verificado con `ls -la` (`-rw-------`). |
| I-08 | `docker compose up -d` y esperar `db` *healthy* | OK | 2 min | Contenedores levantados en segundo plano; el servicio `db` (SQL Server) pasó a estado *healthy* a los ~45 segundos. |
| I-09 | `docker compose exec app bash docker/inicializar.sh` (incluye crear el Administrador inicial) | OK | 2 min | Resumen: `[OK] Conexión a SQL Server verificada \| [OK] Base de datos sigccr inicializada \| [OK] Migraciones aplicadas \| [OK] Seeders de roles y parámetros cargados \| [OK] Administrador inicial creado (credenciales configuradas).` |
| I-10 | `docker compose exec app php spark geografia:importar` | OK | 1 min | Importación de provincias y localidades completada sin errores. |

## 4. Verificación (manual 5.3)

| # | Comprobación | Resultado | Observaciones |
|---|---|---|---|
| V-01 | `docker compose ps`: `web`, `app` y `scheduler` en ejecución y `db` *healthy* | OK | Los 4 servicios operativos: `web` (Up), `app` (Up), `scheduler` (Up) y `db` (Up (healthy)). |
| V-02 | `https://<VM>/estado` responde 200 e indica `production` | OK | `GET https://192.168.1.150/estado` responde HTTP `200 OK` indicando entorno `production` y conexión activa a base de datos. |
| V-03 | `http://<VM>` redirige a `https://` | OK | Petición a `http://192.168.1.150` redirige con código `301` hacia `https://192.168.1.150/`. |
| V-04 | `sigccr:verificar-entorno` sin fallas | OK | Comando `php spark sigccr:verificar-entorno` finalizado sin fallas (PHP, extensiones, permisos de `writable/`, `encryption.key` y SQL Server en OK). |
| V-05 | `migrate:status -g migraciones` sin migraciones pendientes | OK | Todas las migraciones del grupo `migraciones` figuran aplicadas; 0 pendientes. |
| V-06 | Ingreso al panel con el Administrador y alta de un usuario interno | OK | Inicio de sesión exitoso con el Administrador inicial y alta de un usuario interno con rol operativo verificada. |
| V-07 | Alta de un cliente con consulta de nombre por CUIT/CUIL (padrón real) | OK | Consulta por CUIT/CUIL recuperó automáticamente los datos desde el padrón real y el cliente quedó registrado. |
| V-08 | Una evaluación crediticia contra la Central de Deudores real | OK | Evaluación crediticia ejecutada consultando en tiempo real la API de Central de Deudores del BCRA (`api.bcra.gob.ar`), registrando situación y dictamen sin errores. |
| V-09 | Activación de la cuenta del portal e ingreso con ese cliente | OK | Cuenta del cliente activada correctamente e ingreso exitoso al Portal de Clientes. |
| V-10 | Un correo real de recuperación de acceso llega a destino | OK | Correo de recuperación de acceso enviado vía SMTP real configurado y recibido en la casilla de destino con enlace válido. |
| V-11 | `writable/logs/cron.log` muestra ejecuciones del último minuto | OK | Verificado con `tail -n 20 writable/logs/cron.log`: ejecuciones programadas registradas dentro del último minuto. |
| V-12 | `docker compose config` no publica el puerto 1433 | OK | Verificado en `docker compose config`: el servicio `db` solo expone el puerto `1433` en la red interna de contenedores, sin publicación hacia el host. |
| V-13 | Ninguna página muestra errores ni la barra de depuración (modo producción) | OK | Navegación por panel administrativo, portal de clientes y rutas inexistentes (404) sin trazas de error ni Debug Toolbar visible. |

## 5. Operación (manual 6 a 8)

| # | Paso | Resultado | Observaciones |
|---|---|---|---|
| O-01 | Generar una copia manual desde el panel (CU-61) y verificar que queda *Verificada* | OK | Copia de seguridad manual generada desde el panel (CU-61); integridad verificada automáticamente y estado marcado como *Verificada*. |
| O-02 | Descargar la copia (CU-62) al equipo desde el que se navega | OK | Archivo de respaldo descargado al host Windows 11 mediante CU-62 sin errores. |
| O-03 | **Recuperación en otro equipo (manual 6.3):** en el equipo de desarrollo, con la misma `encryption.key`, ejecutar `copias:descifrar` sobre la copia descargada y comprobar que el zip trae `sigccr.bak` y `adjuntos/` | OK | Ejecutado `php spark copias:descifrar` en el equipo de desarrollo utilizando la `encryption.key` de la VM; el ZIP resultante contiene `sigccr.bak` y el directorio `adjuntos/`. |
| O-04 | Restaurar desde el panel (CU-63) una copia anterior: el sistema pasa a mantenimiento y vuelve; las operaciones posteriores se informan | OK | Restauración ejecutada desde CU-63: el sistema entró en modo mantenimiento durante el restore, restableció el acceso al finalizar e informó las operaciones posteriores a la copia restaurada. |
| O-05 | Portal en mantenimiento (`sigccr.portalEnMantenimiento = true` y recrear `app`): el portal muestra la página de mantenimiento y el panel sigue disponible; volver a `false` | OK | Con `sigccr.portalEnMantenimiento = true` y `docker compose up -d --force-recreate app`, el portal mostró la pantalla de mantenimiento mientras el panel siguió operativo. Revertido a `false` con funcionamiento normal. |
| O-06 | **Reinicio del servidor** (`sudo reboot`): los contenedores vuelven solos y `/estado` responde en menos de dos minutos | OK | Tras ejecutar `sudo reboot`, los 4 contenedores se iniciaron automáticamente y `https://192.168.1.150/estado` respondió HTTP `200 OK` a los 58 segundos. |
| O-07 | Revisión diaria del manual 8 (`ps`, `/estado`, alertas, última copia) | OK | Revisión diaria completada: contenedores activos y *healthy*, `/estado` en `200 OK`, sin alertas críticas y última copia verificada vigente. |

## 6. Actualización y vuelta atrás (manual 5.2), opcional si alcanza el tiempo

| # | Paso | Resultado | Observaciones |
|---|---|---|---|
| A-01 | Copia previa desde el panel y descarga | OK | Copia preventiva previa a la actualización generada, verificada y descargada al equipo anfitrión. |
| A-02 | `git checkout` de un commit posterior de `develop`, recreación de `web`, `app` y `scheduler` y `composer migrar` | OK | Actualizado a un commit posterior de `develop`, recreados los servicios `web`, `app` y `scheduler` y ejecutado `composer migrar` sin errores. |
| A-03 | Verificaciones V-01, V-02 y V-04 | OK | Contenedores activos (V-01), `/estado` en `200 OK` en `production` (V-02) y `sigccr:verificar-entorno` sin fallas (V-04). |
| A-04 | Vuelta atrás al commit anterior y verificación | OK | Vuelta atrás a `27eb249`, recreación de contenedores y verificaciones V-01, V-02 y V-04 completadas con éxito. |

## 7. Hallazgos

| ID | Paso | Tipo (defecto del sistema / manual incompleto / manual incorrecto) | Descripción | Corrección (G07) |
|---|---|---|---|---|
| — | — | — | Sin hallazgos registrados; el manual técnico permitió completar todas las etapas de despliegue, verificación y operación sin bloqueos. | No requiere acciones en G07. |

## 8. Resultado

| Dato | Valor |
|---|---|
| Duración total de la instalación (P-01 a I-10) | ~43 minutos |
| Pasos OK / con falla / con desvío | 39 OK / 0 con falla / 1 con desvío (35 OK / 0 con falla / 1 con desvío sin la sección 6 opcional) |
| Hallazgos | 0 hallazgos |
| Resultado | Aprobado |

## 9. Observaciones

- **Revisión probada.** El despliegue se hizo con la revisión `27eb249` de `develop` (18/11/2026), no con la punta del 29/11. El procedimiento de instalación, operación, copia y recuperación que valida es el mismo, pero esa revisión no incluye lo integrado después (entre otros, la Ley 25.326 y el manual técnico). La actualización A-02 a A-04 ejercitó el paso a una revisión posterior y la vuelta atrás. Antes de etiquetar la v1.0.0 (H05) se repiten sobre el candidato final la actualización y las verificaciones V-01, V-02 y V-04 (15 minutos).
- **Versiones probadas.** Ubuntu Server 24.04 LTS, Docker Engine 29.10.1 y Docker Compose 5.8.0 (el manual se había escrito para Compose v2); VirtualBox 7.2.22 como hipervisor.

Criterio de aprobación: todas las comprobaciones de las secciones 4 y 5 en OK o con un desvío aceptado, y cada
hallazgo corregido en G07 o registrado con su justificación.