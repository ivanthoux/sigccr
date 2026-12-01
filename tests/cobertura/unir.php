<?php

/*
 * Une la cobertura de las suites de PHPUnit (build/*.cov) con las líneas que ejecutó la batería de punta a punta
 * (build/cobertura-e2e/*.gz) y escribe un Clover por conjunto: unitarias (Finanzas, Unitarias y Rutas),
 * + integración, + punta a punta. Uso: php tests/cobertura/unir.php
 */
require_once __DIR__ . '/../../vendor/autoload.php';

use SebastianBergmann\CodeCoverage\CodeCoverage;
use SebastianBergmann\CodeCoverage\Report\Clover;
use SebastianBergmann\CodeCoverage\Report\Html\Facade as Html;
use SebastianBergmann\CodeCoverage\Report\Text;
use SebastianBergmann\CodeCoverage\Report\Thresholds;

$raiz = getcwd() . '/';
// Cada .cov de PHPUnit es un archivo PHP que devuelve la cobertura: se carga una vez y se copia para cada conjunto
/** @var CodeCoverage $unitarias */
$unitarias = require_once 'build/a.cov';
/** @var CodeCoverage|null $integracion */
$integracion = is_file('build/b.cov') ? require_once 'build/b.cov' : null;
$copia = static fn (CodeCoverage $c): CodeCoverage => unserialize(serialize($c));
$conjunto = static function () use ($unitarias, $integracion, $copia): CodeCoverage {
    $a = $copia($unitarias);
    if ($integracion !== null) {
        $a->merge($copia($integracion));
    }

    return $a;
};
(new Clover())->process($copia($unitarias), 'build/clover-unitarias.xml');
$a = $conjunto();
(new Clover())->process($a, 'build/clover-phpunit.xml');

// Líneas ejecutadas por la batería de punta a punta, con la ruta del contenedor traducida a la del repositorio
$e2e = [];
$archivos = glob('build/cobertura-e2e/*.gz') ?: [];
foreach ($archivos as $f) {
    foreach (explode("\n", (string) gzdecode((string) file_get_contents($f))) as $fila) {
        if ($fila === '') {
            continue;
        }
        [$archivo, $lineas] = explode("\t", $fila, 2);
        $archivo = str_replace('/var/www/html/', $raiz, $archivo);
        foreach (explode(',', $lineas) as $l) {
            $e2e[$archivo][(int) $l] = true;
        }
    }
}
echo 'Archivos de punta a punta: ' . count($archivos) . ', archivos de app/ ejecutados: ' . count($e2e) . PHP_EOL;

// El informe de $a quedó en caché al escribir los Clover anteriores: se arma un objeto nuevo con los mismos datos
$a = $conjunto();
$datos = $a->getData();
$lineas = $datos->lineCoverage();
$soloE2e = [];
foreach ($lineas as $archivo => $porLinea) {
    foreach ($porLinea as $l => $pruebas) {
        if ($pruebas !== null && isset($e2e[$archivo][$l])) {
            $lineas[$archivo][$l] = array_values(array_unique(array_merge((array) $pruebas, ['e2e'])));
            $soloE2e[$archivo][$l] = true;
        }
    }
}
$datos->setLineCoverage($lineas);
$a->setData($datos);
$a->setTests($a->getTests() + ['e2e' => ['size' => 'large', 'status' => 'success']]);
if (method_exists($a, 'clearCache')) {
    $a->clearCache();
}
(new Clover())->process($a, 'build/clover-total.xml');
file_put_contents('build/e2e-lineas.json', json_encode(array_map('array_keys', $soloE2e)));
echo (new Text(Thresholds::default(), false, true))->process($a, false);
try {
    (new Html())->process($a, 'build/html');
} catch (Throwable $e) {
    echo 'Sin informe HTML: ' . $e->getMessage() . PHP_EOL;
}
