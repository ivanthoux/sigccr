#!/usr/bin/env bash
# Instalación desde cero siguiendo el manual técnico (secciones 3 y 5.1), sin pasos interactivos (K02).
# Uso, desde la carpeta del repositorio, con Docker: bash tests/despliegue/instalar.sh
# Las contraseñas se generan en cada ejecución y no se muestran. Deja el sistema en modo producción.
set -euo pipefail
cd "${SIGCCR_RAIZ:-$(dirname "$0")/../..}"   # SIGCCR_RAIZ: el repositorio, si el script se copió afuera

clave() { echo "Dp$(openssl rand -hex 12)!7"; }
SA="${MSSQL_SA_PASSWORD:-$(clave)}"; APP="$(clave)"; OWNER="$(clave)"; ADMIN="Admin.$(openssl rand -hex 10)"
if [[ -n "${GITHUB_ENV:-}" ]]; then
    for v in "$SA" "$APP" "$OWNER" "$ADMIN"; do echo "::add-mask::$v"; done
fi

echo "== 1. Variables de los contenedores y certificado"
cp .env.docker.example .env.docker
sed -i -E "s|^MSSQL_SA_PASSWORD=.*|MSSQL_SA_PASSWORD=${SA}|; s|^MSSQL_PID=.*|MSSQL_PID=Express|" .env.docker
mkdir -p docker/nginx/certs   # las versiones hasta la 1.0.0 no la crean
sh docker/nginx/generar-certificado.sh

echo "== 2. Imagen de PHP"
docker compose build

echo "== 3. Estructura de CodeIgniter, dependencias y .env"
rm -f .env
docker compose run --rm --no-deps app bash docker/bootstrap.sh
sed -i -E "s|^CI_ENVIRONMENT = .*|CI_ENVIRONMENT = production|; \
           s|^database\.default\.password = .*|database.default.password = ${APP}|; \
           s|^database\.migraciones\.password = .*|database.migraciones.password = ${OWNER}|" .env

echo "== 4. Servicios"
docker compose up -d
for i in $(seq 1 60); do
    [[ "$(docker inspect -f '{{.State.Health.Status}}' "$(docker compose ps -q db)")" = healthy ]] && break
    sleep 3
done
docker compose ps

echo "== 5. Inicialización y verificación (docker/inicializar.sh), con el Administrador inicial por variables"
docker compose exec -T \
    -e SIGCCR_ADMIN_CORREO=admin@entidad.test -e SIGCCR_ADMIN_NOMBRE=Administrador -e SIGCCR_ADMIN_APELLIDO=Inicial \
    -e SIGCCR_ADMIN_DNI=30111222 -e SIGCCR_ADMIN_CLAVE="$ADMIN" \
    app bash docker/inicializar.sh
