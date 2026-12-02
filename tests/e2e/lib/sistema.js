// Acceso a la pila de pruebas fuera del navegador: comandos de spark, correos simulados y consultas a la base.
const { execFileSync } = require('node:child_process');
const sql = require('mssql');

const proyecto = process.env.E2E_PROYECTO || 'sigccr_e2e';
const contenedorApp = `${proyecto}-app-1`;
// Ruta fija del cliente de Docker de la imagen de pruebas (tests/e2e/Dockerfile), sin depender del PATH
const DOCKER = process.env.E2E_DOCKER || '/usr/local/bin/docker';

/** Ejecuta un comando dentro del contenedor app como www-data (dueño de writable/). */
function enApp(...args) {
  return execFileSync(DOCKER, ['exec', '-u', 'www-data', '-w', '/var/www/html', contenedorApp, ...args], {
    encoding: 'utf8',
    maxBuffer: 20 * 1024 * 1024,
  });
}

/**
 * Ejecuta un comando dentro del contenedor app como root. Solo para preparar fallas que un usuario no puede provocar
 * (por ejemplo, quitar el permiso de escritura del volumen de copias en CU-61 A3 y CU-63 A3).
 */
function comoRootEnApp(...args) {
  return execFileSync(DOCKER, ['exec', '-u', 'root', contenedorApp, ...args], { encoding: 'utf8' });
}

/** php spark <comando> (por ejemplo, un proceso del Temporizador sin esperar a cron). */
function spark(...args) {
  return enApp('php', 'spark', ...args);
}

/** php spark db:seed <seeder> con la conexión del dueño del esquema, como se ejecuta en la instalación. */
function sembrar(seeder) {
  return execFileSync(DOCKER, ['exec', '-u', 'www-data', '-e', 'SIGCCR_DB_GRUPO=migraciones', '-w', '/var/www/html', contenedorApp, 'php', 'spark', 'db:seed', seeder], {
    encoding: 'utf8',
    maxBuffer: 20 * 1024 * 1024,
  });
}

/** Decodifica las entidades HTML con que esc(…, 'attr') escribe el enlace (&#x3A; por «:», &amp; por «&»). */
function decodificar(texto) {
  return texto
    .replace(/&#x([0-9a-f]+);/gi, (_, h) => String.fromCodePoint(Number.parseInt(h, 16)))
    .replace(/&#(\d+);/g, (_, d) => String.fromCodePoint(Number(d)))
    .replaceAll('&quot;', '"').replaceAll('&lt;', '<').replaceAll('&gt;', '>').replaceAll('&amp;', '&');
}

/**
 * Último correo simulado enviado a un destinatario. Antes procesa la cola (CU-95), como haría el Temporizador.
 * @returns {{ asunto: string, html: string, enlace: string|null }|null}
 */
function ultimoCorreo(destino, { enviar = true } = {}) {
  if (enviar) spark('comunicaciones:enviar');
  // El destinatario va como argumento ($1), no dentro del texto del comando
  const archivo = enApp('sh', '-c', 'ls -t writable/correos/*.html 2>/dev/null | xargs -r grep -l -i -F "Para: $1 |" | head -n 1', 'sh', destino).trim();
  if (!archivo) return null;
  const html = enApp('cat', archivo);
  const asunto = (html.match(/Asunto: (.*?) -->/) || [])[1] || '';
  const enlace = (html.match(/<a href="([^"]+)"/) || [])[1] || null;
  return { asunto, html, enlace: enlace && decodificar(enlace) };
}

/** Cantidad de correos simulados enviados a un destinatario. */
function cantidadCorreos(destino) {
  const salida = enApp('sh', '-c', 'grep -l -i -F "Para: $1 |" writable/correos/*.html 2>/dev/null | wc -l', 'sh', destino);
  return Number(salida.trim());
}

let pool;
async function base() {
  if (!pool) {
    pool = await sql.connect({
      server: 'db',
      user: 'sa',
      password: process.env.MSSQL_SA_PASSWORD,
      database: 'sigccr',
      options: { encrypt: false, trustServerCertificate: true },
      pool: { max: 2 },
    });
  }
  return pool;
}

/** Consulta con parámetros nombrados (@p). Devuelve las filas. */
async function consulta(texto, parametros = {}) {
  const req = (await base()).request();
  for (const [k, v] of Object.entries(parametros)) req.input(k, v);
  return (await req.query(texto)).recordset;
}

/** Primer valor de la primera fila. */
async function valor(texto, parametros = {}) {
  const filas = await consulta(texto, parametros);
  return filas.length ? Object.values(filas[0])[0] : null;
}

async function cerrarBase() {
  if (pool) await pool.close();
  pool = undefined;
}

/**
 * Simula la inactividad de una sesión (R-144): retrocede su última actividad en el archivo de sesión de CodeIgniter
 * (writable/session/__Host-sigccr_sesion<id>), sin esperar 30 minutos.
 */
async function vencerSesion(contexto, segundos) {
  const cookie = (await contexto.cookies()).find((c) => c.name === '__Host-sigccr_sesion');
  if (!cookie) throw new Error('El contexto no tiene la cookie de sesión.');
  const archivo = `writable/session/__Host-sigccr_sesion${cookie.value}`;
  const momento = Math.floor(Date.now() / 1000) - segundos;
  // El identificador de la sesión y el instante van como argumentos ($1 y $2), no dentro del texto del comando
  enApp('sh', '-c', String.raw`sed -i -E "s/(s:16:\"ultima_actividad\";i:)[0-9]+/\\1$2/" "$1"`, 'sh', archivo, String(momento));
}

module.exports = { spark, sembrar, enApp, comoRootEnApp, ultimoCorreo, cantidadCorreos, consulta, valor, cerrarBase, vencerSesion };
