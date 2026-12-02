<?php

declare(strict_types=1);

namespace App\Libraries\Finanzas;

use DateTimeImmutable;

/**
 * Simulación comparativa de todas las líneas para un cliente (CU-99, D-10).
 *
 * Con una sola capacidad de pago (CU-87 pasos 1 y 2) se calcula, para cada línea admitida:
 *  - el monto máximo prestable: el mayor capital, entre las cantidades de cuotas de la línea, cuya primera cuota con
 *    IVA no supera la capacidad, limitado al importe mínimo y máximo de la línea (D-01, D-09);
 *  - una alternativa recomendada: el importe pedido por el cliente (o el monto máximo, si no pidió uno), en la menor
 *    cantidad de cuotas que entra en su capacidad (o en la cantidad pedida, si la indicó), que es la de menor costo
 *    total entre las que puede pagar.
 * Las líneas se ordenan por el criterio elegido: mayor monto prestable o menor CFTEA (desempate: menor total a pagar).
 * El resultado es preliminar (RN-17): no consulta la Central de Deudores ni reemplaza la evaluación crediticia.
 */
final class ComparadorLineas
{
    public const CRITERIO_MONTO = 'monto';
    public const CRITERIO_COSTO = 'costo';

    /**
     * @param list<array{id: int, nombre: string, tna: string, gasto_administrativo_cuota: string, tipo_gasto_administrativo?: string, gasto_administrativo_pct?: ?string, gasto_otorgamiento_pct: string,
     *     monto_minimo: string, monto_maximo: string, cuotas_minimas: int, cuotas_maximas: int, motivo_no_admitida?: ?string}> $lineas
     *     motivo_no_admitida informa por qué el cliente no cumple la elegibilidad de la línea (RN-75); null si la cumple
     *
     * @return array{
     *     lineas: list<array<string, mixed>>,
     *     no_viables: list<array{id: int, nombre: string, motivo: string}>,
     *     mayor_monto: ?int,
     *     menor_costo: ?int
     * }
     */
    public static function comparar(
        Decimal $capacidad,
        array $lineas,
        Decimal $alicuotaIva,
        Decimal $paso,
        DateTimeImmutable $fechaReferencia,
        ?Decimal $importePedido = null,
        ?int $cuotasPedidas = null,
        string $criterio = self::CRITERIO_MONTO,
    ): array {
        $pedido = ['importe' => $importePedido, 'cuotas' => $cuotasPedidas];
        $viables = [];
        $noViables = [];
        foreach ($lineas as $l) {
            $base = ['id' => $l['id'], 'nombre' => $l['nombre']];
            $r = self::evaluar($l, $capacidad, $alicuotaIva, $paso, $fechaReferencia, $pedido);
            if (is_string($r)) {
                $noViables[] = $base + ['motivo' => $r];
            } else {
                $viables[] = $base + $r;
            }
        }
        [$mayorMonto, $menorCosto] = self::destacadas($viables);
        usort($viables, static function (array $a, array $b) use ($criterio): int {
            if ($criterio === self::CRITERIO_COSTO) {
                return self::compararCosto($a, $b);
            }
            $porMonto = $b['monto_maximo']->compare($a['monto_maximo']);

            return $porMonto !== 0 ? $porMonto : self::compararCosto($a, $b);
        });

        return ['lineas' => $viables, 'no_viables' => $noViables, 'mayor_monto' => $mayorMonto, 'menor_costo' => $menorCosto];
    }

    /**
     * Una línea para el cliente: su alternativa recomendada o el motivo por el que no es viable (K12).
     *
     * @param array<string, mixed> $l
     * @param array{importe: ?Decimal, cuotas: ?int} $pedido
     * @return array<string, mixed>|string datos de la alternativa o motivo
     */
    private static function evaluar(array $l, Decimal $capacidad, Decimal $alicuotaIva, Decimal $paso, DateTimeImmutable $fechaReferencia, array $pedido): array|string
    {
        if (($l['motivo_no_admitida'] ?? null) !== null) {
            return (string) $l['motivo_no_admitida'];
        }
        if (!$capacidad->isPositive()) {
            return 'El cliente no tiene capacidad de pago disponible.';
        }
        $tna = Decimal::of($l['tna']);
        $gasto = GastoAdministrativo::deVersion($l);
        $minimo = Decimal::of($l['monto_minimo']);
        $plazos = range($l['cuotas_minimas'], $l['cuotas_maximas']);
        $montoMaximo = self::montoMaximo($capacidad, $tna, $plazos, $gasto, $alicuotaIva, $paso, Decimal::of($l['monto_maximo']));
        if ($montoMaximo->compare($minimo) < 0) {
            return 'Su capacidad de pago no alcanza el importe mínimo de la línea ($ ' . $minimo->toFixed(2) . ').';
        }
        $oferta = self::importeOfrecido($pedido['importe'], $minimo, $montoMaximo, Decimal::of($l['monto_maximo']));
        if (is_string($oferta)) {
            return $oferta;
        }
        [$importe, $nota] = $oferta;
        $elegido = self::plazoQueEntra($l, $plazos, $pedido['cuotas'], $importe, $tna, $gasto, $capacidad, $alicuotaIva, $fechaReferencia);
        if (is_string($elegido)) {
            return $elegido;
        }
        [$n, $plan] = $elegido;
        try {
            $desembolso = Tasas::desembolso($importe, Decimal::of($l['gasto_otorgamiento_pct']), $alicuotaIva);
        } catch (\DomainException) {
            // H-25: sin importe neto positivo no hay desembolso ni costo financiero que calcular
            return Tasas::MENSAJE_SIN_NETO;
        }
        $cftea = Tasas::cftea($desembolso['neto'], $plan->totales());
        if (Tasas::excedeRegistro($cftea)) {
            return Tasas::MENSAJE_FUERA_DE_LIMITE;
        }

        return [
            'monto_maximo' => $montoMaximo,
            'importe' => $importe,
            'cuotas' => $n,
            'primera_cuota' => $plan->cuotaTotalMaxima(),
            'total_a_pagar' => $plan->totalAPagar(),
            'neto' => $desembolso['neto'],
            'tna' => $tna,
            'tea' => Tasas::tea($tna),
            'cftea' => $cftea,
            'plan' => $plan,
            'nota' => $nota,
        ];
    }

    /**
     * Mayor capital, entre las cantidades de cuotas de la línea, cuya primera cuota entra en la capacidad, limitado al
     * máximo de la línea (D-01, D-09).
     *
     * @param list<int> $plazos
     */
    private static function montoMaximo(Decimal $capacidad, Decimal $tna, array $plazos, GastoAdministrativo $gasto, Decimal $alicuotaIva, Decimal $paso, Decimal $maximoLinea): Decimal
    {
        $montoMaximo = Decimal::zero();
        foreach ($plazos as $n) {
            $montoMaximo = Decimal::max($montoMaximo, Decimal::min(CapacidadPago::capitalMaximo($capacidad, $tna, $n, $gasto, $alicuotaIva, $paso), $maximoLinea));
        }

        return $montoMaximo;
    }

    /**
     * Importe de la alternativa: el pedido, o el monto máximo si no pidió uno o si el pedido lo supera.
     *
     * @return array{0: Decimal, 1: ?string}|string importe y nota, o motivo si el pedido es menor que el mínimo
     */
    private static function importeOfrecido(?Decimal $importePedido, Decimal $minimo, Decimal $montoMaximo, Decimal $maximoLinea): array|string
    {
        if ($importePedido === null) {
            return [$montoMaximo, null];
        }
        if ($importePedido->compare($minimo) < 0) {
            return 'El importe pedido es menor que el mínimo de la línea ($ ' . $minimo->toFixed(2) . ').';
        }
        $importe = Decimal::min($importePedido, $montoMaximo);
        $nota = $importe->compare($importePedido) < 0
            ? 'Se ofrece el monto máximo prestable: el importe pedido supera ' . ($montoMaximo->equals($maximoLinea) ? 'el máximo de la línea.' : 'su capacidad de pago.')
            : null;

        return [$importe, $nota];
    }

    /**
     * Menor cantidad de cuotas (o la pedida) cuyo plan entra en la capacidad de pago.
     *
     * @param array<string, mixed> $l
     * @param list<int> $plazos
     * @return array{0: int, 1: Plan}|string cuotas y plan, o motivo
     */
    private static function plazoQueEntra(array $l, array $plazos, ?int $cuotasPedidas, Decimal $importe, Decimal $tna, GastoAdministrativo $gasto, Decimal $capacidad, Decimal $alicuotaIva, DateTimeImmutable $fechaReferencia): array|string
    {
        $candidatos = $cuotasPedidas !== null ? array_values(array_filter($plazos, static fn ($n) => $n === $cuotasPedidas)) : $plazos;
        if ($candidatos === []) {
            return "La línea no admite {$cuotasPedidas} cuotas (admite de {$l['cuotas_minimas']} a {$l['cuotas_maximas']}).";
        }
        foreach ($candidatos as $n) {
            $plan = AmortizacionFrancesa::plan($importe, $tna, $n, $fechaReferencia, $gasto->porCuota($importe), $alicuotaIva);
            if ($plan->cuotaTotalMaxima()->compare($capacidad) <= 0) {
                return [$n, $plan];
            }
        }

        return "La cuota en {$cuotasPedidas} cuotas supera su capacidad de pago.";
    }

    /**
     * Líneas destacadas: la de mayor monto prestable y la de menor costo.
     *
     * @param list<array<string, mixed>> $viables
     * @return array{0: ?int, 1: ?int} identificadores
     */
    private static function destacadas(array $viables): array
    {
        $mayorMonto = null;
        $menorCosto = null;
        foreach ($viables as $v) {
            if ($mayorMonto === null || $v['monto_maximo']->compare($mayorMonto['monto_maximo']) > 0) {
                $mayorMonto = $v;
            }
            if ($menorCosto === null || self::compararCosto($v, $menorCosto) < 0) {
                $menorCosto = $v;
            }
        }

        return [$mayorMonto['id'] ?? null, $menorCosto['id'] ?? null];
    }

    /**
     * @param array<string, mixed> $a
     * @param array<string, mixed> $b
     */
    private static function compararCosto(array $a, array $b): int
    {
        $porCft = $a['cftea']->compare($b['cftea']);

        return $porCft !== 0 ? $porCft : $a['total_a_pagar']->compare($b['total_a_pagar']);
    }
}
