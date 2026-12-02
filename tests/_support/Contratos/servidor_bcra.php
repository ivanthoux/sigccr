<?php

/**
 * Doble de la API de la Central de Deudores del BCRA para las pruebas de contrato (K11). Se ejecuta con el servidor
 * integrado de PHP (php -S 127.0.0.1:puerto servidor_bcra.php) y responde las respuestas grabadas de bcra/, con la
 * forma que publica el BCRA en su catálogo de APIs (Central de Deudores v1.0). Cada identificación representa un
 * escenario; las peticiones quedan en BCRA_ESTADO/peticiones.log para verificar lo que envía el adaptador.
 *
 *   20123456786  200 con deudas actuales e históricas     27111111112  404 sin deudas informadas
 *   20222222223  500 siempre                               20333333334  503 la primera vez, luego 200
 *   20444444445  responde después de 3 segundos            20555555556  400 parámetro erróneo
 *   20666666667  200 con un cuerpo que no es JSON          20777777778  200 sin denominación ni períodos
 */

declare(strict_types=1);

$estado = (string) getenv('BCRA_ESTADO');
$ruta = (string) parse_url((string) $_SERVER['REQUEST_URI'], PHP_URL_PATH);
file_put_contents("{$estado}/peticiones.log", json_encode(['ruta' => $ruta, 'accept' => $_SERVER['HTTP_ACCEPT'] ?? '']) . "\n", FILE_APPEND | LOCK_EX);

$grabada = static function (string $archivo, int $codigo): void {
    http_response_code($codigo);
    header('Content-Type: application/json; charset=utf-8');
    readfile(__DIR__ . "/bcra/{$archivo}");
};

if (preg_match('#^/CentralDeDeudores/v1\.0/Deudas/(Historicas/)?(\d+)$#', $ruta, $m) !== 1) {
    $grabada('404.json', 404);

    return;
}
[$historicas, $id] = [$m[1] !== '', $m[2]];
switch ($id) {
    case '20123456786':
        $grabada($historicas ? 'historicas_200.json' : 'deudas_200.json', 200);
        break;
    case '27111111112':
        $grabada('404.json', 404);
        break;
    case '20222222223':
        $grabada('500.json', 500);
        break;
    case '20333333334':
        $contador = "{$estado}/intentos_" . ($historicas ? 'historicas' : 'deudas');
        $n = (int) @file_get_contents($contador) + 1;
        file_put_contents($contador, (string) $n);
        if ($n === 1) {
            http_response_code(503);
            echo 'Service Unavailable';
            break;
        }
        $grabada($historicas ? 'historicas_200.json' : 'deudas_200.json', 200);
        break;
    case '20444444445':
        sleep(3);
        $grabada('404.json', 404);
        break;
    case '20555555556':
        $grabada('400.json', 400);
        break;
    case '20666666667':
        http_response_code(200);
        header('Content-Type: text/html');
        echo '<html><body>Mantenimiento programado</body></html>';
        break;
    case '20777777778':
        http_response_code(200);
        header('Content-Type: application/json');
        echo json_encode(['status' => 200, 'results' => ['identificacion' => 20777777778, 'denominacion' => '', 'periodos' => []]]);
        break;
    default:
        $grabada('404.json', 404);
}
