#!/usr/bin/env bash
# Lista de comprobación posterior al despliegue (manual técnico 5.3), automatizable en un servidor de prueba (K02, K03).
# Uso: bash tests/despliegue/verificar.sh [titulo]. Escribe la tabla en GITHUB_STEP_SUMMARY si existe.
# No incluye lo que necesita servicios reales (correo, padrón y Central de Deudores: V-07, V-08 y V-10).
set -uo pipefail
cd "${SIGCCR_RAIZ:-$(dirname "$0")/../..}"   # SIGCCR_RAIZ: el repositorio, si el script se copió afuera
TITULO="${1:-Verificación posterior al despliegue}"
declare -a FILAS=()
fallas=0
registrar() {   # id descripción comando...
    local id="$1" desc="$2"; shift 2
    local salida
    if salida="$("$@" 2>&1)"; then FILAS+=("| $id | $desc | OK |"); echo "OK     $id $desc"
    else FILAS+=("| $id | $desc | **FALLA** |"); echo "FALLA  $id $desc"; echo "$salida" | tail -n 15; fallas=$((fallas + 1)); fi
}
v01() {
    for s in web app scheduler; do [[ "$(docker inspect -f '{{.State.Status}}' "$(docker compose ps -q "$s")")" = running ]] || return 1; done
    [[ "$(docker inspect -f '{{.State.Health.Status}}' "$(docker compose ps -q db)")" = healthy ]]
}
v02() {
    local r; r="$(curl -sk -w '\nHTTP %{http_code}' https://localhost/estado)"; echo "$r"
    [[ "$r" == *'"production"'* && "$r" == *'"conectada"'* && "$r" == *'HTTP 200' ]]
}
v03() { local c; c="$(curl -s -o /dev/null -w '%{http_code} %{redirect_url}' http://localhost/)"; echo "$c"; [[ "$c" == 301\ https://* ]]; }
v04() { docker compose exec -T app php spark sigccr:verificar-entorno; }
v05() {
    local r; r="$(docker compose exec -T app php spark migrate:status -g migraciones)" || return 1; echo "$r" | tail -n 4
    echo "$r" | grep -qE '[0-9]{4}-[0-9]{2}-[0-9]{2}' && ! echo "$r" | grep -qE '\|[[:space:]]*---[[:space:]]*\|'
}
v11() {   # la imagen no trae pgrep: se busca el proceso cron en /proc
    docker compose exec -T scheduler sh -c 'test -s /etc/cron.d/sigccr && for c in /proc/[0-9]*/comm; do [ "$(cat "$c" 2>/dev/null)" = cron ] && exit 0; done; exit 1'
}
v12() { ! docker compose config | grep -qE 'published: "?1433"?'; }
v13() {
    local p c b
    for p in /admin/login /portal/login /no-existe-$$; do
        b="$(curl -sk -w '\nHTTP %{http_code}' "https://localhost$p")"; c="${b##*HTTP }"
        if [[ "$p" == /no-existe-* ]]; then [[ "$c" = 404 ]] || { echo "$p → $c"; return 1; }
        else [[ "$c" = 200 ]] || { echo "$p → $c"; return 1; }; fi
        if echo "$b" | grep -qiE 'debugbar|ci_debug|Whoops|Stack ?trace|ErrorException|\.php:[0-9]+'; then echo "$p muestra rastros de depuración"; return 1; fi
    done
}
registrar V-01 "web, app y scheduler en ejecución; db healthy" v01
registrar V-02 "/estado responde 200, production y base conectada" v02
registrar V-03 "http:// redirige a https://" v03
registrar V-04 "sigccr:verificar-entorno sin fallas" v04
registrar V-05 "migrate:status sin migraciones pendientes" v05
registrar V-11 "cron en ejecución en scheduler con la tabla del SIG-CCR" v11
registrar V-12 "docker compose config no publica el puerto 1433" v12
registrar V-13 "panel, portal y 404 sin errores ni barra de depuración" v13
if [[ -n "${GITHUB_STEP_SUMMARY:-}" ]]; then
    { echo "### $TITULO"; echo; echo "| ID | Comprobación (manual técnico 5.3) | Resultado |"; echo "|---|---|---|"; printf '%s\n' "${FILAS[@]}"; echo; } >> "$GITHUB_STEP_SUMMARY"
fi
exit $((fallas > 0))
