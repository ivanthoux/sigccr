<?php

declare(strict_types=1);

namespace Tests\Feature\Clientes;

use App\Commands\ImportarGeografia;
use CodeIgniter\CLI\Commands;
use CodeIgniter\HTTP\Response;
use CodeIgniter\HTTP\ResponseInterface;
use CodeIgniter\Test\StreamFilterTrait;
use Psr\Log\LoggerInterface;
use RuntimeException;
use Tests\Support\Feature\IntegracionTestCase;

/**
 * geografia:importar (D-18, K10): importación del catálogo de localidades censales de georef desde un archivo o
 * por descarga, idempotente, con sus errores y la constancia en la auditoría.
 *
 * @internal
 */
final class ImportarGeografiaTest extends IntegracionTestCase
{
    use StreamFilterTrait;

    private string $archivo = '';
    /** @var list<string> nombres de las localidades de la prueba */
    private array $nombres = [];
    /** @var list<string> códigos de georef de la prueba */
    private array $codigos = [];

    protected function setUp(): void
    {
        parent::setUp();
        $sufijo = (string) random_int(100000, 999999);
        // Códigos 549… (departamentos inexistentes en Misiones) y nombres únicos, para no cruzarse con el catálogo base
        $base = 54900000 + random_int(0, 9000) * 10;
        $this->codigos = [(string) $base, (string) ($base + 1)];
        $this->nombres = ["Colonia Prueba {$sufijo}", "Paraje Ensayo {$sufijo}"];
        $this->archivo = rtrim(WRITEPATH, '/') . "/georef_prueba_{$sufijo}.json";
    }

    protected function tearDown(): void
    {
        @unlink($this->archivo);
        parent::tearDown();
    }

    private function catalogo(): string
    {
        $l = [];
        foreach ($this->codigos as $i => $codigo) {
            $l[] = ['id' => $codigo, 'nombre' => strtoupper($this->nombres[$i]), 'provincia' => ['id' => '54', 'nombre' => 'Misiones'], 'departamento' => ['nombre' => 'APOSTOLES']];
        }
        // Una localidad sin provincia válida se descarta
        $l[] = ['id' => '99000010', 'nombre' => 'Fuera del pais', 'provincia' => ['id' => '99']];

        return (string) json_encode(['cantidad' => count($l), 'localidades-censales' => $l]);
    }

    /** @param array<array-key, string|null> $params */
    private function ejecutar(array $params): int
    {
        $this->resetStreamFilterBuffer();

        return (int) service('commands')->run('geografia:importar', $params);
    }

    private function importadas(): int
    {
        return $this->db->table('localidades')->whereIn('codigo', $this->codigos)->countAllResults();
    }

    public function testImportaUnArchivoYEsIdempotente(): void
    {
        file_put_contents($this->archivo, $this->catalogo());
        $this->assertSame(EXIT_SUCCESS, $this->ejecutar(['archivo' => $this->archivo]));
        $this->assertMatchesRegularExpression('/2 localidades leídas: 2 nuevas, 0 existentes/', $this->getStreamFilterBuffer());
        $this->assertSame(2, $this->importadas());
        $fila = $this->db->table('localidades')->where('codigo', $this->codigos[0])->get()->getRowArray();
        $this->assertSame([54, $this->nombres[0], 'Apostoles'], [(int) $fila['provincia_id'], $fila['nombre'], $fila['departamento']]);
        // Segunda importación: no duplica
        $this->assertSame(EXIT_SUCCESS, $this->ejecutar(['archivo' => $this->archivo]));
        $this->assertMatchesRegularExpression('/2 localidades leídas: 0 nuevas/', $this->getStreamFilterBuffer());
        $this->assertSame(2, $this->importadas());
        $this->assertGreaterThanOrEqual(2, $this->db->table('registros_auditoria')->where('accion', 'geografia.importar')->countAllResults());
    }

    /** CodeIgniter guarda «--archivo=ruta» como una opción «archivo=ruta» sin valor: el comando la reconoce igual. */
    public function testAceptaLaOpcionConSignoIgual(): void
    {
        file_put_contents($this->archivo, $this->catalogo());
        $this->assertSame(EXIT_SUCCESS, $this->ejecutar(["archivo={$this->archivo}" => null]));
        $this->assertSame(2, $this->importadas());
    }

    /** spark trabaja en public/: una ruta relativa se toma desde la raíz del proyecto. */
    public function testLaRutaRelativaEsDesdeLaRaizDelProyecto(): void
    {
        if (!str_starts_with($this->archivo, ROOTPATH)) {
            $this->markTestSkipped('writable/ no está dentro de la raíz del proyecto.');
        }
        file_put_contents($this->archivo, $this->catalogo());
        $this->assertSame(EXIT_SUCCESS, $this->ejecutar(['archivo' => substr($this->archivo, strlen(ROOTPATH))]));
        $this->assertSame(2, $this->importadas());
    }

    public function testErroresDelArchivo(): void
    {
        $this->assertSame(EXIT_ERROR, $this->ejecutar(['archivo' => null]));
        $this->assertStringContainsString('Indique la ruta del archivo', $this->getStreamFilterBuffer());
        $this->assertSame(EXIT_ERROR, $this->ejecutar(['archivo' => $this->archivo]));
        $this->assertStringContainsString("No existe el archivo {$this->archivo}.", $this->getStreamFilterBuffer());
        file_put_contents($this->archivo, '<html>no es georef</html>');
        $this->assertSame(EXIT_ERROR, $this->ejecutar(['archivo' => $this->archivo]));
        $this->assertStringContainsString('No se pudo importar el catálogo: El archivo no contiene localidades en el formato de georef.', $this->getStreamFilterBuffer());
        $this->assertSame(0, $this->importadas());
    }

    private function comandoConDescarga(ResponseInterface|RuntimeException $respuesta): ImportarGeografia
    {
        return new class (service('logger'), service('commands'), $respuesta) extends ImportarGeografia {
            public ?string $url = null;

            public function __construct(LoggerInterface $logger, Commands $commands, private ResponseInterface|RuntimeException $respuesta)
            {
                parent::__construct($logger, $commands);
            }

            protected function descargar(string $url): ResponseInterface
            {
                $this->url = $url;
                if ($this->respuesta instanceof RuntimeException) {
                    throw $this->respuesta;
                }

                return $this->respuesta;
            }
        };
    }

    private function respuesta(int $estado, string $cuerpo = ''): ResponseInterface
    {
        return (new Response(config('App')))->setStatusCode($estado)->setBody($cuerpo);
    }

    public function testSinArchivoDescargaElCatalogoConfigurado(): void
    {
        $comando = $this->comandoConDescarga($this->respuesta(200, $this->catalogo()));
        $this->resetStreamFilterBuffer();
        $this->assertSame(EXIT_SUCCESS, $comando->run([]));
        $this->assertSame(config('Sigccr')->georefLocalidadesUrl, $comando->url);
        $this->assertStringContainsString('Descargando ' . config('Sigccr')->georefLocalidadesUrl, $this->getStreamFilterBuffer());
        $this->assertSame(2, $this->importadas());
    }

    public function testErroresDeLaDescarga(): void
    {
        $this->resetStreamFilterBuffer();
        $this->assertSame(EXIT_ERROR, $this->comandoConDescarga($this->respuesta(503))->run([]));
        $this->assertStringContainsString('La descarga respondió 503. Descargue el archivo y use --archivo.', $this->getStreamFilterBuffer());
        $this->resetStreamFilterBuffer();
        $this->assertSame(EXIT_ERROR, $this->comandoConDescarga(new RuntimeException('tiempo de espera agotado'))->run([]));
        $this->assertStringContainsString('No se pudo importar el catálogo: tiempo de espera agotado', $this->getStreamFilterBuffer());
        $this->assertSame(0, $this->importadas());
    }
}
