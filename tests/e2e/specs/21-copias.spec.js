// Iteración 4, bloque D. Copias de seguridad y restauración (CU-61 a CU-63): I-81 a I-91, I-98 e I-99 de
// docs/pruebas/prueba_funcional_iteracion_4.md. La pila de pruebas no tiene el contenedor scheduler: copias:procesar
// y copias:generar se ejecutan en app, que monta el volumen de copias con escritura (docker-compose.e2e.yml).
// Es el último archivo de la batería porque la restauración reemplaza la base.
const fs = require('node:fs');
const crypto = require('node:crypto');
const { test, expect, olvidarSesion } = require('../lib/fixtures');
const { consulta, valor, spark, enApp, comoRootEnApp, cerrarBase } = require('../lib/sistema');
const { usuarios } = require('../lib/datos');

const DIR = '/var/opt/sigccr/backups';
const exito = (page) => page.locator('.alert-success[role="status"]');
const copia = (id) => consulta('SELECT id, archivo, estado, origen, hash_verificacion, responsable, detalle FROM dbo.copias_seguridad WHERE id = @id', { id }).then((f) => f[0]);
const ultimaCopia = () => valor('SELECT MAX(id) FROM dbo.copias_seguridad');
const archivosDelVolumen = () => enApp('sh', '-c', `ls -1 ${DIR}`).split('\n').filter(Boolean);

/** Ejecuta la función con el volumen de copias sin permiso de escritura y lo deja después como estaba. */
async function conVolumenDeSoloLectura(fn) {
  const modo = comoRootEnApp('stat', '-c', '%a', DIR).trim();
  comoRootEnApp('chmod', '0550', DIR);
  try {
    return await fn();
  } finally {
    comoRootEnApp('chmod', modo, DIR);
  }
}

/** Pide la restauración de la copia desde su pantalla (CU-63 pasos 1 a 6) y espera el modo mantenimiento. */
async function pedirRestauracion(page, id) {
  await page.goto(`/admin/copias/${id}/restaurar`);
  await page.locator('#confirmacion').fill('RESTAURAR');
  await page.getByRole('button', { name: 'Restaurar la copia' }).click();
  await expect(page).toHaveURL(/\/mantenimiento$/);
}

/**
 * Copia con su cifrado y su código de verificación correctos, pero con un sigccr.bak que no es una copia de SQL
 * Server: pasa A1 y falla al restaurar (A4). Se cifra en el contenedor app con la clave de las copias de su .env.
 */
const PHP_COPIA_INVALIDA = String.raw`
require 'app/Libraries/Copias/CifradoCopia.php';
preg_match('/^\s*encryption\.key\s*=\s*[\x27"]?([^\x27"\s]+)/m', (string) file_get_contents('.env'), $m);
$zip = new ZipArchive();
$tmp = sys_get_temp_dir() . '/copia_invalida.zip';
$zip->open($tmp, ZipArchive::CREATE | ZipArchive::OVERWRITE);
$zip->addFromString('sigccr.bak', 'Este archivo no es una copia de SQL Server.');
$zip->close();
App\Libraries\Copias\CifradoCopia::cifrar($tmp, $argv[1], App\Libraries\Copias\CifradoCopia::clave($m[1]));
unlink($tmp);
echo hash_file('sha256', $argv[1]);
`;

/** CU-61 desde el panel: la copia queda Solicitada y la genera copias:procesar. Devuelve su id. */
async function solicitarCopia(page, descripcion) {
  await page.goto('/admin/copias');
  await page.locator('#descripcion').fill(descripcion);
  await page.getByRole('button', { name: 'Generar copia' }).click();
  await expect(exito(page)).toContainText('Copia solicitada');
  return Number(page.url().match(/copias\/(\d+)/)[1]);
}

/** CU-62: descarga la copia desde su pantalla y devuelve el SHA-256 del archivo recibido. */
async function descargar(page, id) {
  await page.goto(`/admin/copias/${id}`);
  const [descarga] = await Promise.all([page.waitForEvent('download'), page.getByRole('button', { name: 'Descargar copia' }).click()]);
  return crypto.createHash('sha256').update(fs.readFileSync(await descarga.path())).digest('hex');
}

test.describe.configure({ mode: 'serial' });
test.afterAll(cerrarBase);

test('I-81 Acceso y destino (CU-61 paso 2)', async ({ comoUsuario }) => {
  const page = await comoUsuario('admin');
  await page.goto('/admin/copias');
  await expect(page.locator('main')).toContainText(DIR);
  await expect(page.locator('main')).toContainText('libres');
  await expect(page.getByRole('button', { name: 'Generar copia' })).toBeEnabled();
  const gerente = await comoUsuario('gerente');
  expect((await gerente.goto('/admin/copias')).status()).toBe(403);
});

let manual;

test('I-82 Generar una copia manual (CU-61)', async ({ comoUsuario }) => {
  const page = await comoUsuario('admin');
  manual = await solicitarCopia(page, 'Prueba funcional del bloque D');
  expect((await copia(manual)).estado).toBe('Solicitada');
  const salida = spark('copias:procesar');
  console.log(salida);
  const c = await copia(manual);
  expect(c.estado, c.detalle || '').toBe('Verificada');
  expect(c.hash_verificacion).toMatch(/^[0-9a-f]{64}$/);
  expect(c.detalle).toMatch(/Incluye \d+ archivo\(s\) del legajo\./);
  const archivos = archivosDelVolumen();
  expect(archivos).toContain(c.archivo);
  expect(archivos).toContain(`${c.archivo}.json`);
  // No quedan copias sin cifrar en el volumen
  expect(archivos.filter((a) => /\.(bak|zip)$/.test(a))).toEqual([]);
  await page.goto(`/admin/copias/${manual}`);
  await expect(page.locator('main')).toContainText(c.hash_verificacion);
});

test('I-83 Otra copia en curso (A1)', async ({ comoUsuario }) => {
  const page = await comoUsuario('admin');
  const id = await solicitarCopia(page, 'Segunda copia');
  await page.goto('/admin/copias');
  await expect(page.getByRole('button', { name: 'Generar copia' })).toBeDisabled();
  await expect(page.locator('main')).toContainText('(A1)');
  spark('copias:procesar');
  expect((await copia(id)).estado).toBe('Verificada');
});

let automatica;

test('I-84 Copia automática (A5) y conservación de 30 días (RNF-13)', async () => {
  const salida = spark('copias:generar');
  console.log(salida);
  automatica = await ultimaCopia();
  const c = await copia(automatica);
  expect(c).toMatchObject({ estado: 'Verificada', origen: 'Automatica', responsable: 'Proceso copias:generar' });
  // La copia manual de I-82 pasa a tener 40 días: la siguiente ejecución la depura y borra su archivo
  await consulta('UPDATE dbo.copias_seguridad SET fecha_generacion = DATEADD(day, -40, fecha_generacion) WHERE id = @id', { id: manual });
  expect(spark('copias:generar')).toContain('Copias depuradas: 1.');
  expect((await copia(manual)).estado).toBe('Depurada');
  expect(archivosDelVolumen()).not.toContain((await copia(manual)).archivo);
  automatica = await ultimaCopia();
});

test('I-98 Copia fallida (CU-61 A3) con alerta al Administrador (A5)', async () => {
  const salida = await conVolumenDeSoloLectura(() => spark('copias:generar'));
  console.log(salida);
  const c = await copia(await ultimaCopia());
  expect(c).toMatchObject({ estado: 'Fallida', origen: 'Automatica' });
  expect(salida).toContain(`Copia ${c.id} fallida`);
  expect(c.detalle).toContain('no admite escritura (A2)');
  expect(archivosDelVolumen()).not.toContain(c.archivo);
  expect(await valor("SELECT COUNT(*) FROM dbo.registros_auditoria WHERE accion = 'copias.generar' AND resultado = 'Error' AND objeto_id = CAST(@id AS VARCHAR(40))", { id: c.id })).toBe(1);
  expect(await valor("SELECT COUNT(*) FROM dbo.alertas WHERE tipo = 'Proceso' AND rol_destino = 'Administrador' AND objeto_tipo = 'copias_seguridad' AND objeto_id = CAST(@id AS VARCHAR(40))", { id: c.id })).toBe(1);
  // Con el volumen disponible, la siguiente copia automática se genera bien
  expect(spark('copias:generar')).toMatch(/Copia \d+ generada y verificada\./);
  automatica = await ultimaCopia();
});

test('I-85 Descargar y verificar (CU-62)', async ({ comoUsuario }) => {
  const page = await comoUsuario('admin');
  const c = await copia(automatica);
  expect(await descargar(page, automatica)).toBe(c.hash_verificacion);
  expect(await valor("SELECT COUNT(*) FROM dbo.registros_auditoria WHERE accion = 'copias.descargar' AND resultado = 'Exitoso'")).toBeGreaterThan(0);
});

test('I-86 Copia corrupta (A1)', async ({ comoUsuario }) => {
  const page = await comoUsuario('admin');
  // La segunda copia de I-83 se altera; la automática queda para restaurar
  const id = (await consulta("SELECT id FROM dbo.copias_seguridad WHERE descripcion = N'Segunda copia'"))[0].id;
  const c = await copia(id);
  enApp('sh', '-c', 'printf x >> "$1"', 'sh', `${DIR}/${c.archivo}`);
  await page.goto(`/admin/copias/${id}`);
  await page.getByRole('button', { name: 'Descargar copia' }).click();
  await expect(page.locator('.alert-danger')).toContainText('La copia está corrupta');
  expect((await copia(id)).estado).toBe('Corrupta');
  await page.goto(`/admin/copias/${id}`);
  await expect(page.getByRole('button', { name: 'Descargar copia' })).toHaveCount(0);
});

test('I-87 Confirmación de la restauración (A2)', async ({ comoUsuario }) => {
  const page = await comoUsuario('admin');
  await page.goto(`/admin/copias/${automatica}/restaurar`);
  await expect(page.locator('main')).toContainText('Se reemplazará la información actual');
  await page.locator('#confirmacion').fill('si');
  await page.getByRole('button', { name: 'Restaurar la copia' }).click();
  await expect(page.locator('#error-confirmacion')).toContainText('Para confirmar, escriba RESTAURAR');
  await expect(page).not.toHaveURL(/mantenimiento/);
});

test('I-90 Sin copia previa (CU-63 A3)', async ({ comoUsuario }) => {
  test.setTimeout(5 * 60_000);
  const page = await comoUsuario('admin');
  await pedirRestauracion(page, automatica);
  await cerrarBase();
  const salida = await conVolumenDeSoloLectura(() => spark('copias:procesar'));
  console.log(salida);
  // No se restauró y el sistema salió del modo mantenimiento; las sesiones siguen abiertas
  await page.goto('/admin/copias');
  const aviso = page.locator('.alert-warning').filter({ hasText: 'Última restauración' });
  await expect(aviso).toContainText('No se pudo generar la copia del estado actual');
  await expect(aviso).toContainText('(A3)');
  const [previa] = await consulta("SELECT TOP 1 id, estado, detalle FROM dbo.copias_seguridad WHERE origen = 'PreviaRestauracion' ORDER BY id DESC");
  expect(previa.estado).toBe('Fallida');
  expect(previa.detalle).toContain('no admite escritura (A2)');
  expect(await valor("SELECT COUNT(*) FROM dbo.registros_auditoria WHERE accion = 'copias.restaurar' AND resultado = 'Rechazado'")).toBe(1);
  expect(await valor("SELECT COUNT(*) FROM dbo.alertas WHERE tipo = 'Proceso' AND objeto_tipo = 'copias_seguridad' AND objeto_id = CAST(@id AS VARCHAR(40))", { id: previa.id })).toBe(1);
  expect(await valor('SELECT COUNT(*) FROM dbo.restauraciones')).toBe(0);
});

test('I-88 e I-89 Restaurar la copia (CU-63)', async ({ comoUsuario, browser }) => {
  test.setTimeout(10 * 60_000);
  const page = await comoUsuario('admin');
  const restaurada = await copia(automatica);
  // Las descargas de I-85 e I-86 son posteriores a la copia: la restauración las descarta
  expect(await valor("SELECT COUNT(*) FROM dbo.registros_auditoria WHERE accion = 'copias.descargar'")).toBeGreaterThan(0);
  await page.goto(`/admin/copias/${automatica}/restaurar`);
  await page.locator('#confirmacion').fill('RESTAURAR');
  await page.getByRole('button', { name: 'Restaurar la copia' }).click();
  await expect(page).toHaveURL(/\/mantenimiento$/);
  await expect(page.locator('main h1')).toHaveText('Sistema en mantenimiento');
  // Paso 8: el panel y el portal responden el modo mantenimiento
  const otro = await browser.newPage();
  expect((await otro.goto('/admin/login')).status()).toBe(503);
  expect((await otro.goto('/portal/login')).status()).toBe(503);
  await otro.close();
  // La restauración pone la base fuera de línea: se cierra la conexión de las consultas de verificación
  await cerrarBase();
  const salida = spark('copias:procesar');
  console.log(salida);
  await page.goto('/mantenimiento');
  await expect(page.locator('main h1')).toHaveText('Restauración finalizada');
  await expect(page.locator('main')).toContainText(`desde ${restaurada.archivo}`);
  // Las sesiones se cerraron (también la del Administrador)
  await page.goto('/admin');
  await expect(page).toHaveURL(/\/admin\/login/);
  olvidarSesion(usuarios.admin);
  // La base volvió al estado de la copia: las descargas posteriores ya no están
  expect(await valor("SELECT COUNT(*) FROM dbo.registros_auditoria WHERE accion = 'copias.descargar'")).toBe(0);
  const [r] = await consulta('SELECT r.exitosa, r.responsable, c.archivo, p.origen AS origen_previa, p.estado AS estado_previa FROM dbo.restauraciones r JOIN dbo.copias_seguridad c ON c.id = r.copia_seguridad_id LEFT JOIN dbo.copias_seguridad p ON p.id = r.copia_previa_id');
  expect(r).toMatchObject({ exitosa: true, archivo: restaurada.archivo, origen_previa: 'PreviaRestauracion', estado_previa: 'Verificada' });
  // Catálogo rehecho: la copia restaurada figura verificada aunque en la base copiada estaba en curso
  expect(await valor('SELECT estado FROM dbo.copias_seguridad WHERE archivo = @a', { a: restaurada.archivo })).toBe('Verificada');
  expect(await valor("SELECT COUNT(*) FROM dbo.registros_auditoria WHERE accion = 'copias.restaurar' AND resultado = 'Exitoso'")).toBe(1);
  // Registro técnico fuera de la base (RN-45)
  expect(enApp('tail', '-n', '1', 'writable/logs/restauraciones.log')).toContain(restaurada.archivo);
});

test('I-89 Resultado para el Administrador', async ({ comoUsuario }) => {
  const page = await comoUsuario('admin');
  await page.goto('/admin/copias');
  await expect(page.locator('main')).toContainText('Última restauración');
  await expect(page.locator('main')).toContainText('Operaciones posteriores a la copia que deben reconstruirse');
  expect(await valor("SELECT COUNT(*) FROM dbo.alertas WHERE objeto_tipo = 'copias_seguridad' AND rol_destino = 'Administrador'")).toBeGreaterThan(0);
});

test('I-91 Descifrar una copia fuera del sistema', async () => {
  const c = await copia(automatica);
  const salida = enApp('php', 'spark', 'copias:descifrar', `${DIR}/${c.archivo}`, 'writable/copia_descifrada.zip');
  expect(salida).toContain(c.hash_verificacion);
  expect(salida).toContain('Copia descifrada');
  expect(enApp('sh', '-c', 'unzip -l writable/copia_descifrada.zip 2>/dev/null || php -r \'$z = new ZipArchive(); $z->open("writable/copia_descifrada.zip"); echo $z->getNameIndex(0);\'')).toContain('sigccr.bak');
  enApp('rm', '-f', 'writable/copia_descifrada.zip');
});

test('I-99 Falla de la restauración con recuperación del estado anterior (CU-63 A4)', async ({ comoUsuario }) => {
  test.setTimeout(10 * 60_000);
  // Copia que pasa la verificación de A1 pero cuyo .bak no es una copia de SQL Server
  const archivo = `sigccr_20261201_030000_manual_a4${Date.now().toString(16)}.sccr`;
  const hash = enApp('php', '-r', PHP_COPIA_INVALIDA, `${DIR}/${archivo}`).trim();
  expect(hash).toMatch(/^[0-9a-f]{64}$/);
  await consulta(
    "INSERT INTO dbo.copias_seguridad (archivo, fecha_generacion, origen, estado, responsable, descripcion, hash_verificacion, tamano_bytes, fecha_fin, incluye_adjuntos) VALUES (@a, SYSDATETIMEOFFSET(), 'Manual', 'Verificada', N'Prueba A4', N'Copia con la base dañada', @h, 1, SYSDATETIMEOFFSET(), 0)",
    { a: archivo, h: hash },
  );
  const id = await valor('SELECT id FROM dbo.copias_seguridad WHERE archivo = @a', { a: archivo });
  // Marca para comprobar que se recuperó el estado anterior: la registra la base de antes del pedido
  const clientes = await valor('SELECT COUNT(*) FROM dbo.clientes');
  let page = await comoUsuario('admin');
  await pedirRestauracion(page, id);
  await cerrarBase();
  const salida = spark('copias:procesar');
  console.log(salida);
  // Las sesiones se cerraron en el paso 8: se vuelve a iniciar sesión
  olvidarSesion(usuarios.admin);
  page = await comoUsuario('admin');
  await page.goto('/admin/copias');
  const aviso = page.locator('.alert-warning').filter({ hasText: 'Última restauración' });
  await expect(aviso).toContainText('La restauración falló');
  await expect(aviso).toContainText('Se recuperó el estado anterior con la copia previa.');
  expect(await valor('SELECT COUNT(*) FROM dbo.clientes')).toBe(clientes);
  const [r] = await consulta('SELECT r.exitosa, p.origen AS origen_previa, p.estado AS estado_previa FROM dbo.restauraciones r JOIN dbo.copias_seguridad p ON p.id = r.copia_previa_id WHERE r.copia_seguridad_id = @id', { id });
  expect(r).toMatchObject({ exitosa: false, origen_previa: 'PreviaRestauracion', estado_previa: 'Verificada' });
  expect(await valor("SELECT COUNT(*) FROM dbo.registros_auditoria WHERE accion = 'copias.restaurar' AND resultado = 'Error' AND objeto_id = CAST(@id AS VARCHAR(40))", { id })).toBe(1);
  // No quedan archivos sin cifrar en el volumen
  expect(archivosDelVolumen().filter((a) => /\.(bak|zip)$/.test(a))).toEqual([]);
});
