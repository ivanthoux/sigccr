<?php

declare(strict_types=1);

namespace Tests\Unit\Comandos;

use App\Libraries\Copias\CifradoCopia;
use CodeIgniter\Test\CIUnitTestCase;
use CodeIgniter\Test\StreamFilterTrait;

/**
 * Comandos auxiliares sin base de datos (K10): copias:descifrar (CU-62, I-91) y sigccr:correos (simulador de
 * comunicaciones). Se ejecutan por el mismo camino que spark (servicio commands) para controlar también el código
 * de salida.
 *
 * @internal
 */
final class ComandosAuxiliaresTest extends CIUnitTestCase
{
    use StreamFilterTrait;

    private const CLAVE = 'hex2bin:00112233445566778899aabbccddeeff00112233445566778899aabbccddeeff';

    private string $dir = '';
    private string $claveOriginal = '';
    private string $adaptadorOriginal = '';
    /** @var array<string, string> correos del entorno apartados durante la prueba: original => apartado */
    private array $apartados = [];

    protected function setUp(): void
    {
        parent::setUp();
        $this->dir = rtrim(WRITEPATH, '/') . '/pruebas_comandos_' . bin2hex(random_bytes(4));
        mkdir($this->dir, 0770, true);
        $this->claveOriginal = (string) config('Encryption')->key;
        config('Encryption')->key = self::CLAVE;
        $this->adaptadorOriginal = (string) config('Sigccr')->adaptadorComunicaciones;
        // Los correos que ya hubiera en writable/correos se apartan para que la prueba vea solo los suyos
        foreach (glob($this->correos() . '/*.html') ?: [] as $f) {
            $this->apartados[$f] = $this->dir . '/apartado_' . basename($f);
            rename($f, $this->apartados[$f]);
        }
    }

    protected function tearDown(): void
    {
        config('Encryption')->key = $this->claveOriginal;
        config('Sigccr')->adaptadorComunicaciones = $this->adaptadorOriginal;
        foreach (glob($this->correos() . '/prueba_comandos_*.html') ?: [] as $f) {
            unlink($f);
        }
        foreach ($this->apartados as $original => $apartado) {
            rename($apartado, $original);
        }
        foreach (glob($this->dir . '/*') ?: [] as $f) {
            unlink($f);
        }
        rmdir($this->dir);
        parent::tearDown();
    }

    /** @param list<string> $params */
    private function ejecutar(string $comando, array $params = []): int
    {
        $this->resetStreamFilterBuffer();

        return (int) service('commands')->run($comando, $params);
    }

    private function correos(): string
    {
        return rtrim(WRITEPATH, '/') . '/correos';
    }

    /** Copia cifrada con la clave de la prueba, como la deja CU-61. @return string ruta de la copia */
    private function copia(string $contenido = 'contenido del paquete'): string
    {
        file_put_contents("{$this->dir}/paquete.zip", $contenido);
        CifradoCopia::cifrar("{$this->dir}/paquete.zip", "{$this->dir}/copia.sccr", CifradoCopia::clave(self::CLAVE));
        unlink("{$this->dir}/paquete.zip");

        return "{$this->dir}/copia.sccr";
    }

    // ── copias:descifrar (CU-62, I-91) ──────────────────────────────────────────────────────────────────────────

    public function testDescifraLaCopiaYMuestraSuCodigoDeVerificacion(): void
    {
        $copia = $this->copia();
        $this->assertSame(EXIT_SUCCESS, $this->ejecutar('copias:descifrar', [$copia, "{$this->dir}/salida.zip"]));
        $salida = $this->getStreamFilterBuffer();
        $this->assertStringContainsString('SHA-256 de la copia: ' . hash_file('sha256', $copia), $salida);
        $this->assertStringContainsString("Copia descifrada en {$this->dir}/salida.zip.", $salida);
        $this->assertSame('contenido del paquete', file_get_contents("{$this->dir}/salida.zip"));
    }

    /** spark trabaja en public/: una ruta relativa se toma desde la raíz del proyecto. */
    public function testLasRutasRelativasSonDesdeLaRaizDelProyecto(): void
    {
        if (!str_starts_with($this->dir, ROOTPATH)) {
            $this->markTestSkipped('writable/ no está dentro de la raíz del proyecto.');
        }
        $relativa = substr($this->dir, strlen(ROOTPATH));
        $this->copia();
        $this->assertSame(EXIT_SUCCESS, $this->ejecutar('copias:descifrar', ["{$relativa}/copia.sccr", "{$relativa}/salida.zip"]));
        $this->assertFileExists("{$this->dir}/salida.zip");
    }

    public function testSinArgumentosOConUnArchivoInexistenteMuestraElUso(): void
    {
        foreach ([[], ["{$this->dir}/copia.sccr"], ["{$this->dir}/no_existe.sccr", "{$this->dir}/salida.zip"]] as $params) {
            $this->assertSame(EXIT_ERROR, $this->ejecutar('copias:descifrar', $params));
            $this->assertStringContainsString('Uso: php spark copias:descifrar <copia.sccr> <destino.zip>', $this->getStreamFilterBuffer());
        }
        $this->assertFileDoesNotExist("{$this->dir}/salida.zip");
    }

    public function testUnaCopiaAlteradaNoSeDescifra(): void
    {
        $copia = $this->copia();
        $bytes = (string) file_get_contents($copia);
        $bytes[strlen($bytes) - 20] = chr(ord($bytes[strlen($bytes) - 20]) ^ 1);
        file_put_contents($copia, $bytes);
        $this->assertSame(EXIT_ERROR, $this->ejecutar('copias:descifrar', [$copia, "{$this->dir}/salida.zip"]));
        $this->assertStringContainsString('La copia fue alterada o se cifró con otra clave.', $this->getStreamFilterBuffer());
        $this->assertFileDoesNotExist("{$this->dir}/salida.zip");
    }

    public function testConOtraClaveNoSeDescifra(): void
    {
        $copia = $this->copia();
        config('Encryption')->key = 'hex2bin:' . str_repeat('ff', 32);
        $this->assertSame(EXIT_ERROR, $this->ejecutar('copias:descifrar', [$copia, "{$this->dir}/salida.zip"]));
        $this->assertStringContainsString('La copia fue alterada o se cifró con otra clave.', $this->getStreamFilterBuffer());
    }

    // ── sigccr:correos ──────────────────────────────────────────────────────────────────────────────────────────

    private function correo(string $nombre, string $para, string $asunto, ?string $enlace, int $antiguedad): void
    {
        if (!is_dir($this->correos())) {
            mkdir($this->correos(), 0770, true);
        }
        $ruta = $this->correos() . "/prueba_comandos_{$nombre}.html";
        $cuerpo = $enlace === null ? '<p>Sin enlace</p>' : '<p><a href="' . esc($enlace, 'attr') . '">Abrir</a></p>';
        file_put_contents($ruta, '<!-- Para: ' . $para . ' | Asunto: ' . $asunto . " -->\n" . $cuerpo);
        touch($ruta, time() - $antiguedad);
    }

    public function testSinCorreosLoAvisa(): void
    {
        $this->assertSame(EXIT_SUCCESS, $this->ejecutar('sigccr:correos'));
        $this->assertStringContainsString('No hay correos simulados todavía', $this->getStreamFilterBuffer());
    }

    public function testMuestraElUltimoCorreoConSuEnlaceDecodificado(): void
    {
        $this->correo('viejo', 'ana@ejemplo.com', 'Bienvenida', 'https://localhost/portal/a', 120);
        $this->correo('nuevo', 'juan@ejemplo.com', 'Verificá tu correo & seguí', 'https://localhost/portal/verificar?t=abc&c=1', 10);
        $this->assertSame(EXIT_SUCCESS, $this->ejecutar('sigccr:correos'));
        $salida = $this->getStreamFilterBuffer();
        $this->assertStringContainsString('juan@ejemplo.com', $salida);
        $this->assertStringContainsString('Asunto: Verificá tu correo & seguí', $salida);
        $this->assertStringContainsString('Enlace: https://localhost/portal/verificar?t=abc&c=1', $salida);
        $this->assertStringNotContainsString('ana@ejemplo.com', $salida);
    }

    public function testMuestraLaCantidadPedidaDelMasNuevoAlMasViejo(): void
    {
        $this->correo('a', 'ana@ejemplo.com', 'Primero', null, 300);
        $this->correo('b', 'beto@ejemplo.com', 'Segundo', 'https://localhost/b', 200);
        $this->correo('c', 'carla@ejemplo.com', 'Tercero', 'https://localhost/c', 100);
        $this->assertSame(EXIT_SUCCESS, $this->ejecutar('sigccr:correos', ['3']));
        $salida = $this->getStreamFilterBuffer();
        $this->assertLessThan(strpos($salida, 'beto@'), strpos($salida, 'carla@'));
        $this->assertLessThan(strpos($salida, 'ana@'), strpos($salida, 'beto@'));
        $this->assertStringContainsString('Enlace: (sin enlace)', $salida);
    }

    /** D-49: con el adaptador real los correos salen por SMTP (Mailpit) y el comando lo indica. */
    public function testConElAdaptadorRealIndicaElServidorSmtp(): void
    {
        config('Sigccr')->adaptadorComunicaciones = 'real';
        $this->assertSame(EXIT_SUCCESS, $this->ejecutar('sigccr:correos'));
        $salida = $this->getStreamFilterBuffer();
        $this->assertStringContainsString('Los correos se envían por SMTP a ' . config('Sigccr')->smtpHost, $salida);
        $this->assertStringContainsString('No hay correos simulados todavía', $salida);
    }
}
