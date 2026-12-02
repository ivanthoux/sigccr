<?php

declare(strict_types=1);

namespace Tests\Unit\Contratos;

use App\Adapters\InformacionCrediticia\BcraInformacionCrediticia;
use App\Adapters\Padron\BcraPadron;
use App\Adapters\ServicioNoDisponibleException;
use CodeIgniter\Test\CIUnitTestCase;
use Config\Services;
use Tests\Support\Contratos\ServidorBcra;

/**
 * Pruebas de contrato de los adaptadores del BCRA (K11; CU-86, D-60, RNF-08): peticiones HTTP reales, con
 * CURLRequest, contra un doble que responde las respuestas grabadas con la forma publicada por el BCRA (Central de
 * Deudores v1.0). Las pruebas de EvaluacionTest y PadronTest reemplazan el cliente HTTP; estas no.
 *
 * @internal
 */
final class BcraContratoTest extends CIUnitTestCase
{
    private static ?ServidorBcra $servidor = null;

    public static function setUpBeforeClass(): void
    {
        parent::setUpBeforeClass();
        self::$servidor = new ServidorBcra();
    }

    public static function tearDownAfterClass(): void
    {
        self::$servidor?->detener();
        self::$servidor = null;
        parent::tearDownAfterClass();
    }

    protected function setUp(): void
    {
        parent::setUp();
        $this->servidor()->limpiar();
    }

    private function servidor(): ServidorBcra
    {
        return self::$servidor ?? throw new \LogicException('El doble del BCRA no está iniciado.');
    }

    /** Adaptador con su cliente HTTP real; los reintentos no esperan. */
    private function informacion(int $tiempoEspera = 5, int $reintentos = 2): BcraInformacionCrediticia
    {
        return new BcraInformacionCrediticia($this->servidor()->url(), $tiempoEspera, $reintentos, null, static function (int $ms): void {
        });
    }

    private function padron(int $tiempoEspera = 5): BcraPadron
    {
        return new BcraPadron($this->servidor()->url(), $tiempoEspera);
    }

    /** @return list<string> rutas pedidas */
    private function rutas(): array
    {
        return array_column($this->servidor()->peticiones(), 'ruta');
    }

    /** El doble responde por HTTP con el mismo cliente que usan los adaptadores (si falla, el resto no es concluyente). */
    public function testElDobleRespondePorHttp(): void
    {
        $r = Services::curlrequest(['timeout' => 5, 'connect_timeout' => 5, 'http_errors' => false, 'verify' => true], null, null, false)
            ->get($this->servidor()->url() . '/Deudas/27111111112', ['headers' => ['Accept' => 'application/json']]);
        $this->assertSame(404, $r->getStatusCode());
        $this->assertStringContainsString('No se encontró datos para la identificación ingresada.', (string) $r->getBody());
    }

    // ── Información crediticia (CU-86) ──────────────────────────────────────────────────────────────────────────

    public function testDeudasActualesEHistoricasEnPesosSinRepetir(): void
    {
        $bcra = $this->informacion();
        $deudas = $bcra->consultar('20123456786');
        $this->assertSame([
            ['entidad' => 'BANCO DE LA NACION ARGENTINA', 'periodo' => '202410', 'situacion' => 1, 'monto' => '59000.00'],
            ['entidad' => 'TARJETA NARANJA S.A.U.', 'periodo' => '202410', 'situacion' => 3, 'monto' => '125500.00'],
            ['entidad' => 'BANCO DE LA NACION ARGENTINA', 'periodo' => '202409', 'situacion' => 1, 'monto' => '61000.00'],
            ['entidad' => 'TARJETA NARANJA S.A.U.', 'periodo' => '202409', 'situacion' => 2, 'monto' => '120300.00'],
            ['entidad' => 'BANCO DE LA NACION ARGENTINA', 'periodo' => '202408', 'situacion' => 1, 'monto' => '63000.00'],
        ], $deudas);
        // Contrato de la petición: las dos rutas del catálogo, pidiendo JSON
        $this->assertSame(['/CentralDeDeudores/v1.0/Deudas/20123456786', '/CentralDeDeudores/v1.0/Deudas/Historicas/20123456786'], $this->rutas());
        $this->assertSame(['application/json', 'application/json'], array_column($this->servidor()->peticiones(), 'accept'));
        $this->assertSame([['Deudas', '200', 1], ['Historicas', '200', 1]], array_map(static fn (array $i): array => [$i['operacion'], $i['codigo'], $i['intento']], $bcra->intercambios()));
    }

    public function testSinDeudasInformadas404(): void
    {
        $bcra = $this->informacion();
        $this->assertSame([], $bcra->consultar('27111111112'));
        $this->assertSame(['404', '404'], array_column($bcra->intercambios(), 'codigo'));
    }

    public function testUnFalloTransitorioSeReintentaYLuegoResponde(): void
    {
        $bcra = $this->informacion();
        $this->assertCount(5, $bcra->consultar('20333333334'));
        $this->assertSame([['Deudas', '503', 1], ['Deudas', '200', 2], ['Historicas', '503', 1], ['Historicas', '200', 2]], array_map(static fn (array $i): array => [$i['operacion'], $i['codigo'], $i['intento']], $bcra->intercambios()));
    }

    public function testError500AgotaLosReintentos(): void
    {
        $bcra = $this->informacion();
        try {
            $bcra->consultar('20222222223');
            $this->fail('Se esperaba ServicioNoDisponibleException.');
        } catch (ServicioNoDisponibleException $e) {
            $this->assertSame('La Central de Deudores no respondió después de 2 reintentos (respuesta 500).', $e->getMessage());
        }
        $this->assertSame(['500', '500', '500'], array_column($bcra->intercambios(), 'codigo'));
    }

    public function testSinRespuestaDentroDelTiempoDeEspera(): void
    {
        $bcra = $this->informacion(1, 0);
        try {
            $bcra->consultar('20444444445');
            $this->fail('Se esperaba ServicioNoDisponibleException.');
        } catch (ServicioNoDisponibleException $e) {
            $this->assertStringContainsString('(sin respuesta del servicio)', $e->getMessage());
        }
        $this->assertSame(['SinRespuesta'], array_column($bcra->intercambios(), 'codigo'));
    }

    public function testUnParametroErroneoNoSeReintenta(): void
    {
        $bcra = $this->informacion();
        $this->expectExceptionObject(new ServicioNoDisponibleException('La Central de Deudores rechazó la consulta (respuesta 400).'));
        try {
            $bcra->consultar('20555555556');
        } finally {
            $this->assertCount(1, $this->rutas());
        }
    }

    public function testUnaRespuestaQueNoEsJsonNoEsValida(): void
    {
        $this->expectExceptionObject(new ServicioNoDisponibleException('La Central de Deudores devolvió una respuesta no válida.'));
        $this->informacion()->consultar('20666666667');
    }

    // ── Padrón (D-60) ───────────────────────────────────────────────────────────────────────────────────────────

    public function testPadronDenominacionDeLaRespuestaGrabada(): void
    {
        $this->assertSame('PEREZ ANA MARIA', $this->padron()->consultar('20123456786'));
        $this->assertSame(['/CentralDeDeudores/v1.0/Deudas/20123456786'], $this->rutas());
    }

    public function testPadronSinDeudasInformadasNoEncuentraLaPersona(): void
    {
        $this->assertNull($this->padron()->consultar('27111111112'));
    }

    public function testPadronErroresDelServicio(): void
    {
        $casos = [
            '20222222223' => 'La Central de Deudores respondió 500.',
            '20555555556' => 'La Central de Deudores respondió 400.',
            '20777777778' => 'La Central de Deudores devolvió una respuesta sin denominación.',
            '20666666667' => 'La Central de Deudores devolvió una respuesta sin denominación.',
        ];
        foreach ($casos as $cuit => $mensaje) {
            try {
                $this->padron()->consultar((string) $cuit);
                $this->fail("Se esperaba ServicioNoDisponibleException para {$cuit}.");
            } catch (ServicioNoDisponibleException $e) {
                $this->assertSame($mensaje, $e->getMessage(), (string) $cuit);
            }
        }
    }

    public function testPadronSinRespuestaDentroDelTiempoDeEspera(): void
    {
        $this->expectExceptionObject(new ServicioNoDisponibleException('La Central de Deudores no respondió.'));
        $this->padron(1)->consultar('20444444445');
    }
}
