<?php

declare(strict_types=1);

namespace App\Libraries\Cartera;

use App\Exceptions\ReglaNegocioException;
use App\Exceptions\ValidacionException;
use App\Libraries\Finanzas\Decimal;
use App\Libraries\Validacion\Campos;

/**
 * Reglas de la refinanciación (SS-06) que no dependen de la base de datos (K09): condiciones de la simulación
 * (CU-39, RN-70), resolución (CU-41, RN-36), aceptación (CU-74, RN-37) y cancelación de la propuesta (CU-96).
 * RefinanciacionService las aplica dentro de sus transacciones.
 */
final class ReglasRefinanciacion
{
    public const DECISIONES = ['Aprobada', 'Rechazada', 'Observada'];
    /** Estados de una propuesta que todavía puede cancelarse (CU-96 A1 y A3). */
    public const CANCELABLES = ['PendienteResolucion', 'AprobadaPendienteAceptacion', 'Observada'];

    /**
     * CU-39 pasos 5 y 6 (A2): TNA en porcentaje y cantidad de cuotas, dentro de los límites de los parámetros de
     * morosidad vigentes (RN-70).
     *
     * @param array{tasa_minima: string, tasa_maxima: string, cuotas_maximas: int} $limites
     * @return array{0: Decimal, 1: int} TNA como fracción y cantidad de cuotas
     * @throws ValidacionException
     */
    public static function condiciones(string $tasaTexto, string $cuotasTexto, array $limites): array
    {
        $t = str_replace(',', '.', str_replace([' ', '%'], '', trim($tasaTexto)));
        $n = trim($cuotasTexto);
        $errores = [];
        if (preg_match('/^\d{1,3}(\.\d{1,4})?$/', $t) !== 1) {
            $errores['tasa'] = 'Ingrese la TNA en porcentaje, por ejemplo 48 o 48,5.';
        }
        if (!ctype_digit($n) || (int) $n < 1) {
            $errores['cuotas'] = 'Ingrese una cantidad de cuotas mayor que cero.';
        }
        if ($errores === []) {
            $tasa = Decimal::of($t)->div(100);
            if ($tasa->compare($limites['tasa_minima']) < 0 || $tasa->compare($limites['tasa_maxima']) > 0) {
                $errores['tasa'] = 'La TNA debe estar entre ' . self::porcentaje($limites['tasa_minima']) . ' y ' . self::porcentaje($limites['tasa_maxima']) . ' (RN-70, A2).';
            }
            if ((int) $n > $limites['cuotas_maximas']) {
                $errores['cuotas'] = "La cantidad de cuotas no puede superar {$limites['cuotas_maximas']} (RN-70, A2).";
            }
        }
        if ($errores !== []) {
            throw new ValidacionException($errores, 'RN-70');
        }

        return [Decimal::of($t)->div(100), (int) $n];
    }

    /**
     * Variaciones por créditos que dejaron de estar en mora desde la simulación o la propuesta (RN-70).
     *
     * @param list<array<string, mixed>> $creditos con numero y estado
     * @param bool $conEstado agrega el estado actual del crédito al mensaje
     * @return list<string>
     */
    public static function creditosFueraDeMora(array $creditos, bool $conEstado = false): array
    {
        $r = [];
        foreach ($creditos as $c) {
            if ($c['estado'] !== 'EnMora') {
                $r[] = "El crédito {$c['numero']} ya no está en mora" . ($conEstado ? " ({$c['estado']})" : '') . '.';
            }
        }

        return $r;
    }

    /**
     * CU-41 pasos 5 y 6: decisión y fundamento del Gerente (RN-36).
     *
     * @throws ValidacionException
     */
    public static function validarResolucion(string $decision, string $fundamento): void
    {
        $errores = [];
        if (!in_array($decision, self::DECISIONES, true)) {
            $errores['decision'] = 'Seleccione Aprobar, Rechazar u Observar.';
        }
        if (($e = Campos::motivo($fundamento)) !== null) {
            $errores['fundamento'] = $decision === 'Aprobada' ? 'Indique el fundamento de la aprobación (al menos 5 caracteres).' : $e;
        }
        if ($errores !== []) {
            throw new ValidacionException($errores, 'RN-36');
        }
    }

    /** Estado en que queda la propuesta con la decisión del Gerente (CU-41 pasos 9 y 10, A3, A4). */
    public static function estadoResuelto(string $decision): string
    {
        return $decision === 'Aprobada' ? 'AprobadaPendienteAceptacion' : $decision;
    }

    /**
     * CU-74 paso 5: constancia de la aceptación del cliente (RN-37). Los largos son en unidades de NVARCHAR (H-16).
     *
     * @param string|null $fecha fecha de la constancia (Y-m-d) o null si no es válida
     * @param string $hoy fecha de negocio (Y-m-d)
     * @throws ValidacionException
     */
    public static function validarAceptacion(?string $fecha, string $medio, string $observaciones, string $hoy): void
    {
        $errores = [];
        if ($fecha === null || $fecha > $hoy) {
            $errores['fecha_constancia'] = 'Ingrese la fecha de la aceptación del cliente (no posterior a hoy).';
        }
        if ($medio === '' || Campos::largo($medio) > 100) {
            $errores['medio'] = 'Indique el medio de la aceptación (hasta 100 caracteres).';
        }
        if (Campos::largo($observaciones) > 500) {
            $errores['observaciones'] = 'Las observaciones admiten hasta 500 caracteres.';
        }
        if ($errores !== []) {
            throw new ValidacionException($errores, 'RN-37');
        }
    }

    /**
     * CU-74: la aceptación no puede ser anterior al registro de la propuesta.
     *
     * @param string $registro fecha de negocio del registro de la propuesta (Y-m-d)
     * @throws ValidacionException
     */
    public static function validarFechaAceptacion(string $fecha, string $registro): void
    {
        if ($fecha < $registro) {
            throw new ValidacionException(['fecha_constancia' => 'La aceptación no puede ser anterior al registro de la propuesta.'], 'RN-37');
        }
    }

    /**
     * CU-96 paso 3: el Analista registra el desistimiento del cliente y el Gerente, una causa administrativa.
     *
     * @throws ReglaNegocioException con otro rol
     */
    public static function tipoCancelacion(string $rol): string
    {
        return match ($rol) {
            'AnalistaCredito' => 'Desistimiento',
            'Gerente' => 'Administrativa',
            default => throw new ReglaNegocioException('Solo el Analista de Crédito o el Gerente pueden cancelar una propuesta.'),
        };
    }

    /**
     * CU-96 pasos 4 y 5: motivo de la cancelación y, en el desistimiento, la fecha y el medio de la constancia.
     *
     * @param string|null $fecha fecha de la constancia (Y-m-d) o null si no es válida
     * @param string $hoy fecha de negocio (Y-m-d)
     * @throws ValidacionException
     */
    public static function validarCancelacion(string $tipo, string $motivo, ?string $fecha, string $medio, string $hoy): void
    {
        $errores = [];
        if (($e = Campos::motivo($motivo, 500)) !== null) {
            $errores['motivo'] = $e;
        }
        if ($tipo === 'Desistimiento') {
            if ($fecha === null || $fecha > $hoy) {
                $errores['fecha_desistimiento'] = 'Ingrese la fecha de la constancia de desistimiento (no posterior a hoy).';
            }
            if ($medio === '' || Campos::largo($medio) > 100) {
                $errores['medio_desistimiento'] = 'Indique el medio por el que el cliente desistió (hasta 100 caracteres).';
            }
        }
        if ($errores !== []) {
            throw new ValidacionException($errores, 'RN-36');
        }
    }

    /** CU-96 A1 y A3: una propuesta aplicada, rechazada, vencida o ya cancelada no se cancela. */
    public static function cancelable(string $estado): bool
    {
        return in_array($estado, self::CANCELABLES, true);
    }

    /** TNA como fracción a porcentaje con coma decimal, sin ceros de más: «0.485» → «48,5 %». */
    public static function porcentaje(string $tasa): string
    {
        return rtrim(rtrim(number_format((float) $tasa * 100, 2, ',', '.'), '0'), ',') . ' %';
    }
}
