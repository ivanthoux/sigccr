#!/usr/bin/env bash
# Actualización de una versión instalada a otra con datos, siguiendo el manual técnico 5.2, y vuelta atrás (K03).
# Uso: bash tests/despliegue/actualizar.sh <versión de destino> <versión anterior>
# Requiere el sistema instalado con tests/despliegue/instalar.sh en la versión anterior.
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
cd "${SIGCCR_RAIZ:-$(dirname "$0")/../..}"   # SIGCCR_RAIZ: el repositorio, si el script se copió afuera
DESTINO="$1"; ANTERIOR="$2"
SA="$(grep -E '^MSSQL_SA_PASSWORD=' .env.docker | cut -d= -f2-)"
sql() { docker compose exec -T db /opt/mssql-tools18/bin/sqlcmd -C -S localhost -U sa -P "$SA" -d sigccr -h -1 -W -b -Q "SET NOCOUNT ON; $1"; }
CONTEO="SELECT CONCAT((SELECT COUNT(*) FROM clientes), '/', (SELECT COUNT(*) FROM creditos), '/', (SELECT COUNT(*) FROM cuotas), '/', (SELECT COUNT(*) FROM solicitudes_credito), '/', (SELECT COUNT(*) FROM registros_auditoria))"
recrear() {
    docker compose build
    docker compose up -d --force-recreate web app scheduler
    for i in $(seq 1 40); do curl -sk -o /dev/null https://localhost/estado && break; sleep 3; done
}

echo "== Datos en la versión anterior (DemostracionSeeder: clientes, créditos liquidados y punitorios)"
# Como www-data, igual que la aplicación: ejecutado como root deja writable/legajos sin permiso para las copias
docker compose exec -T -u www-data -e SIGCCR_DB_GRUPO=migraciones app php spark db:seed DemostracionSeeder
antes="$(sql "$CONTEO")"
echo "Clientes/créditos/cuotas/solicitudes/auditoría antes: $antes"
[[ "$antes" =~ ^[1-9] ]] || { echo "La versión anterior no tiene datos"; exit 1; }

echo "== Paso 1: copia previa"
docker compose exec -T -u www-data scheduler php spark copias:generar
docker compose exec -T scheduler sh -c 'ls -1 /var/opt/sigccr/backups | grep -q .' || { echo "No se generó la copia previa"; exit 1; }

echo "== Pasos 2 y 3: versión $DESTINO, contenedores recreados, dependencias y migraciones"
git checkout -q "$DESTINO"
recrear
docker compose exec -T app composer install --no-interaction --no-progress
docker compose exec -T app composer migrar
docker compose exec -T app php spark sigccr:verificar-entorno
despues="$(sql "$CONTEO")"
echo "Clientes/créditos/cuotas/solicitudes/auditoría después: $despues"
[[ "${antes%/*}" = "${despues%/*}" ]] || { echo "La actualización cambió los datos de negocio: $antes → $despues"; exit 1; }
bash "$AQUI/verificar.sh" "Después de actualizar de $ANTERIOR a $DESTINO"

echo "== Vuelta atrás a $ANTERIOR sin restaurar (las migraciones son aditivas)"
git checkout -q "$ANTERIOR"
recrear
docker compose exec -T app composer install --no-interaction --no-progress
bash "$AQUI/verificar.sh" "Vuelta atrás a $ANTERIOR"
