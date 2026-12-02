<?php

declare(strict_types=1);

namespace Tests\Support\Contratos;

use RuntimeException;

/**
 * Levanta el doble de la Central de Deudores (servidor_bcra.php) con el servidor integrado de PHP en un puerto libre
 * de 127.0.0.1, para que los adaptadores hagan peticiones HTTP reales con CURLRequest (K11).
 */
final class ServidorBcra
{
    /** @var resource|null */
    private $proceso = null;
    private string $estado;
    private int $puerto;

    public function __construct()
    {
        $this->estado = sys_get_temp_dir() . '/bcra_' . bin2hex(random_bytes(4));
        mkdir($this->estado);
        $socket = stream_socket_server('tcp://127.0.0.1:0');
        if ($socket === false) {
            throw new RuntimeException('No hay un puerto libre para el doble del BCRA.');
        }
        $this->puerto = (int) substr((string) strrchr((string) stream_socket_get_name($socket, false), ':'), 1);
        fclose($socket);
        $null = PHP_OS_FAMILY === 'Windows' ? 'NUL' : '/dev/null';
        $this->proceso = proc_open(
            [PHP_BINARY, '-S', "127.0.0.1:{$this->puerto}", __DIR__ . '/servidor_bcra.php'],
            [0 => ['file', $null, 'r'], 1 => ['file', $null, 'w'], 2 => ['file', $null, 'w']],
            $tuberias,
            null,
            // Varios procesos: la respuesta demorada de un escenario no retiene las peticiones de la prueba siguiente
            ['BCRA_ESTADO' => $this->estado, 'PHP_CLI_SERVER_WORKERS' => '4'] + getenv(),
        ) ?: null;
        // Las peticiones a 127.0.0.1 no pasan por un proxy del entorno
        putenv('NO_PROXY=127.0.0.1,localhost');
        putenv('no_proxy=127.0.0.1,localhost');
        for ($i = 0; $i < 100; $i++) {
            $c = @fsockopen('127.0.0.1', $this->puerto, $errno, $error, 0.1);
            if ($c !== false) {
                fclose($c);

                return;
            }
            usleep(50_000);
        }
        $this->detener();
        throw new RuntimeException('El doble del BCRA no se inició.');
    }

    /** URL base, como BcraInformacionCrediticia::URL. */
    public function url(): string
    {
        return "http://127.0.0.1:{$this->puerto}/CentralDeDeudores/v1.0";
    }

    /** @return list<array{ruta: string, accept: string}> peticiones recibidas desde la última limpieza */
    public function peticiones(): array
    {
        $log = "{$this->estado}/peticiones.log";
        $r = [];
        foreach (is_file($log) ? (array) file($log, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES) : [] as $linea) {
            $r[] = json_decode((string) $linea, true);
        }

        return $r;
    }

    /** Borra el registro de peticiones y los contadores de intentos. */
    public function limpiar(): void
    {
        foreach (glob("{$this->estado}/*") ?: [] as $f) {
            unlink($f);
        }
    }

    public function detener(): void
    {
        if ($this->proceso !== null) {
            proc_terminate($this->proceso);
            proc_close($this->proceso);
            $this->proceso = null;
        }
        $this->limpiar();
        @rmdir($this->estado);
    }
}
