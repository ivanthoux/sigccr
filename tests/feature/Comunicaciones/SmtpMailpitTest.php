<?php

declare(strict_types=1);

namespace Tests\Feature\Comunicaciones;

use App\Adapters\Comunicaciones\ComunicacionesInterface;
use App\Services\Acceso\AutorizacionService;
use App\Services\Comunes\ComunicacionService;
use Config\Services;
use Tests\Support\Feature\IntegracionTestCase;

/**
 * Prueba de contrato del envío por SMTP (K11; CU-95, RNF-09, D-49): la cola de comunicaciones con el adaptador real
 * entrega el correo a Mailpit, que hace de proveedor, y el mensaje recibido tiene el remitente, el asunto, el enlace
 * y el Message-ID de la operación. El CI levanta Mailpit e indica su API en MAILPIT_URL; sin esa variable, las
 * pruebas que lo necesitan se omiten.
 *
 * @internal
 */
final class SmtpMailpitTest extends IntegracionTestCase
{
    /** @var array<string, mixed> configuración original de Sigccr que la prueba cambia */
    private array $original = [];

    protected function setUp(): void
    {
        parent::setUp();
        $cfg = config('Sigccr');
        foreach (['adaptadorComunicaciones', 'smtpHost', 'smtpPuerto', 'smtpCifrado', 'smtpUsuario', 'smtpClave'] as $p) {
            $this->original[$p] = $cfg->{$p};
        }
        $cfg->adaptadorComunicaciones = 'real';
        $cfg->smtpHost = (string) (parse_url($this->mailpit(), PHP_URL_HOST) ?: '127.0.0.1');
        $cfg->smtpPuerto = (int) (getenv('MAILPIT_SMTP_PUERTO') ?: 1025);
        $cfg->smtpCifrado = '';
        $cfg->smtpUsuario = '';
        $cfg->smtpClave = '';
    }

    protected function tearDown(): void
    {
        $cfg = config('Sigccr');
        foreach ($this->original as $p => $v) {
            $cfg->{$p} = $v;
        }
        parent::tearDown();
    }

    private function mailpit(): string
    {
        return rtrim((string) getenv('MAILPIT_URL'), '/');
    }

    private function requiereMailpit(): void
    {
        if ($this->mailpit() === '') {
            $this->markTestSkipped('Sin Mailpit: definir MAILPIT_URL (por ejemplo, http://localhost:8025).');
        }
    }

    /** @return array<string, mixed> */
    private function api(string $ruta): array
    {
        $r = Services::curlrequest(['timeout' => 5, 'http_errors' => false], null, null, false)->get($this->mailpit() . $ruta, ['headers' => ['Accept' => 'application/json']]);
        $this->assertSame(200, $r->getStatusCode(), "Mailpit {$ruta}");

        return (array) json_decode((string) $r->getBody(), true);
    }

    /** Último mensaje recibido por Mailpit para el destinatario. @return array<string, mixed> */
    private function mensajePara(string $correo): array
    {
        for ($i = 0; $i < 20; $i++) {
            $lista = $this->api('/api/v1/search?query=' . rawurlencode('to:"' . $correo . '"'));
            if (($lista['messages'] ?? []) !== []) {
                return $this->api('/api/v1/message/' . rawurlencode((string) $lista['messages'][0]['ID']));
            }
            usleep(100_000);
        }
        $this->fail("Mailpit no recibió ningún mensaje para {$correo}.");
    }

    /** Comunicación de recuperación de acceso encolada como lo hace CU-02. @return array{0: int, 1: string} id y destinatario */
    private function recuperacion(): array
    {
        $u = $this->fabrica->usuario();
        $id = (new AutorizacionService($this->db))->emitir($u['id'], 'Recuperacion', $u['correo'], 'Ana Prueba', 'admin/restablecer');

        return [$id, $u['correo']];
    }

    public function testLaRecuperacionDeAccesoLlegaPorSmtpConElIdentificadorDeLaOperacion(): void
    {
        $this->requiereMailpit();
        [$id, $correo] = $this->recuperacion();
        $this->assertSame('AceptadaProveedor', (new ComunicacionService())->enviar($id));
        $c = $this->db->table('comunicaciones')->where('id', $id)->get()->getRowArray();
        $intento = $this->db->table('intentos_envio')->where('comunicacion_id', $id)->get()->getRowArray();
        $this->assertSame([ComunicacionesInterface::ACEPTADO, strtolower((string) $c['identificador_operacion'])], [$intento['resultado'], strtolower((string) $intento['id_proveedor'])]);
        // 4.4.6: aceptado el envío, el enlace ya no queda guardado
        $this->assertNull($c['datos_cifrados']);

        $m = $this->mensajePara($correo);
        $this->assertSame('SIG-CCR: recuperación de acceso', $m['Subject']);
        $this->assertSame([config('Sigccr')->correoRemitente, 'SIG-CCR'], [$m['From']['Address'], $m['From']['Name']]);
        $this->assertSame($correo, $m['To'][0]['Address']);
        // RNF-09: el Message-ID es el identificador de la operación, para que el proveedor descarte un reintento repetido
        $this->assertStringStartsWith(strtolower((string) $c['identificador_operacion']) . '@', strtolower((string) $m['MessageID']));
        // El enlace va escapado como atributo (esc(…, 'attr')): se compara el HTML decodificado
        $html = html_entity_decode((string) $m['HTML'], ENT_QUOTES | ENT_HTML5, 'UTF-8');
        $this->assertStringContainsString(site_url('admin/restablecer/'), $html);
        $this->assertStringContainsString('Definir contraseña nueva', $html);
    }

    public function testSinServidorSmtpElFalloEsTransitorioYSeReintenta(): void
    {
        // Un puerto local sin servicio: no se pudo conectar (RFC 5321, fallo transitorio)
        config('Sigccr')->smtpHost = '127.0.0.1';
        config('Sigccr')->smtpPuerto = 9;
        [$id] = $this->recuperacion();
        $this->assertSame('ReintentoProgramado', (new ComunicacionService())->enviar($id));
        $intento = $this->db->table('intentos_envio')->where('comunicacion_id', $id)->get()->getRowArray();
        $this->assertSame(ComunicacionesInterface::FALLO_TRANSITORIO, $intento['resultado']);
        $this->assertNotNull($this->db->table('comunicaciones')->select('datos_cifrados')->where('id', $id)->get()->getRow()->datos_cifrados);
    }
}
