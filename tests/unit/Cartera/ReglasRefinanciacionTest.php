<?php

declare(strict_types=1);

namespace Tests\Unit\Cartera;

use App\Exceptions\ReglaNegocioException;
use App\Exceptions\ValidacionException;
use App\Libraries\Cartera\ReglasRefinanciacion;
use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;

/**
 * Reglas de la refinanciación sin base de datos (K09): CU-39 (RN-70), CU-41 (RN-36), CU-74 (RN-37) y CU-96.
 *
 * @internal
 */
final class ReglasRefinanciacionTest extends TestCase
{
    private const LIMITES = ['tasa_minima' => '0.30', 'tasa_maxima' => '0.80', 'cuotas_maximas' => 36];
    private const HOY = '2026-12-01';

    /** @return array<string, string> errores de la validación, o [] si no lanzó */
    private static function errores(callable $fn): array
    {
        try {
            $fn();
        } catch (ValidacionException $e) {
            return $e->errores;
        }

        return [];
    }

    // ── CU-39: condiciones (RN-70) ──────────────────────────────────────────────────────────────────────────────

    /** @return array<string, array{0: string, 1: string, 2: string, 3: int}> */
    public static function condicionesValidas(): array
    {
        return [
            'entera' => ['48', '12', '0.48', 12],
            'con coma' => ['48,5', '6', '0.485', 6],
            'con signo y espacios' => [' 50 % ', ' 24 ', '0.5', 24],
            'en los límites' => ['30', '36', '0.3', 36],
            'tope de la TNA' => ['80,0000', '1', '0.8', 1],
        ];
    }

    #[DataProvider('condicionesValidas')]
    public function testCondicionesValidas(string $tasa, string $cuotas, string $fraccion, int $n): void
    {
        [$t, $c] = ReglasRefinanciacion::condiciones($tasa, $cuotas, self::LIMITES);
        $this->assertSame(0, $t->compare($fraccion));
        $this->assertSame($n, $c);
    }

    /** @return array<string, array{0: string, 1: string, 2: array<string, string>}> */
    public static function condicionesInvalidas(): array
    {
        return [
            'TNA con letras' => ['cuarenta', '12', ['tasa' => 'Ingrese la TNA en porcentaje, por ejemplo 48 o 48,5.']],
            'TNA con cinco decimales' => ['48,12345', '12', ['tasa' => 'Ingrese la TNA en porcentaje, por ejemplo 48 o 48,5.']],
            'sin cuotas' => ['48', '0', ['cuotas' => 'Ingrese una cantidad de cuotas mayor que cero.']],
            'cuotas decimales' => ['48', '6,5', ['cuotas' => 'Ingrese una cantidad de cuotas mayor que cero.']],
            'TNA bajo el mínimo' => ['29,99', '12', ['tasa' => 'La TNA debe estar entre 30 % y 80 % (RN-70, A2).']],
            'TNA sobre el máximo' => ['80,01', '12', ['tasa' => 'La TNA debe estar entre 30 % y 80 % (RN-70, A2).']],
            'demasiadas cuotas' => ['48', '37', ['cuotas' => 'La cantidad de cuotas no puede superar 36 (RN-70, A2).']],
            'las dos' => ['', '', ['tasa' => 'Ingrese la TNA en porcentaje, por ejemplo 48 o 48,5.', 'cuotas' => 'Ingrese una cantidad de cuotas mayor que cero.']],
        ];
    }

    /** @param array<string, string> $esperados */
    #[DataProvider('condicionesInvalidas')]
    public function testCondicionesInvalidas(string $tasa, string $cuotas, array $esperados): void
    {
        $this->assertSame($esperados, self::errores(static fn () => ReglasRefinanciacion::condiciones($tasa, $cuotas, self::LIMITES)));
    }

    public function testLosLimitesSeInformanConCommaDecimal(): void
    {
        $limites = ['tasa_minima' => '0.325', 'tasa_maxima' => '0.785', 'cuotas_maximas' => 24];
        $this->assertSame(['tasa' => 'La TNA debe estar entre 32,5 % y 78,5 % (RN-70, A2).'], self::errores(static fn () => ReglasRefinanciacion::condiciones('20', '12', $limites)));
        $this->assertSame('100 %', ReglasRefinanciacion::porcentaje('1'));
        $this->assertSame('48,25 %', ReglasRefinanciacion::porcentaje('0.4825'));
    }

    public function testCreditosQueDejaronDeEstarEnMora(): void
    {
        $creditos = [['numero' => 10, 'estado' => 'EnMora'], ['numero' => 11, 'estado' => 'Activo'], ['numero' => 12, 'estado' => 'Cancelado']];
        $this->assertSame(['El crédito 11 ya no está en mora.', 'El crédito 12 ya no está en mora.'], ReglasRefinanciacion::creditosFueraDeMora($creditos));
        $this->assertSame(['El crédito 11 ya no está en mora (Activo).', 'El crédito 12 ya no está en mora (Cancelado).'], ReglasRefinanciacion::creditosFueraDeMora($creditos, true));
        $this->assertSame([], ReglasRefinanciacion::creditosFueraDeMora([$creditos[0]]));
    }

    // ── CU-41: resolución (RN-36) ───────────────────────────────────────────────────────────────────────────────

    public function testResolucion(): void
    {
        foreach (ReglasRefinanciacion::DECISIONES as $d) {
            $this->assertSame([], self::errores(static fn () => ReglasRefinanciacion::validarResolucion($d, 'Fundamento suficiente')));
        }
        $this->assertSame(['decision' => 'Seleccione Aprobar, Rechazar u Observar.'], self::errores(static fn () => ReglasRefinanciacion::validarResolucion('Aplicada', 'Fundamento suficiente')));
        $this->assertSame(['fundamento' => 'Indique el fundamento de la aprobación (al menos 5 caracteres).'], self::errores(static fn () => ReglasRefinanciacion::validarResolucion('Aprobada', 'ok')));
        $rechazo = self::errores(static fn () => ReglasRefinanciacion::validarResolucion('Rechazada', ''));
        $this->assertArrayHasKey('fundamento', $rechazo);
        $this->assertNotSame('Indique el fundamento de la aprobación (al menos 5 caracteres).', $rechazo['fundamento']);
    }

    public function testEstadoDeLaPropuestaResuelta(): void
    {
        $this->assertSame('AprobadaPendienteAceptacion', ReglasRefinanciacion::estadoResuelto('Aprobada'));
        $this->assertSame('Rechazada', ReglasRefinanciacion::estadoResuelto('Rechazada'));
        $this->assertSame('Observada', ReglasRefinanciacion::estadoResuelto('Observada'));
    }

    // ── CU-74: aceptación (RN-37) ───────────────────────────────────────────────────────────────────────────────

    public function testAceptacion(): void
    {
        $this->assertSame([], self::errores(static fn () => ReglasRefinanciacion::validarAceptacion(self::HOY, 'Nota firmada', '', self::HOY)));
        $this->assertSame([
            'fecha_constancia' => 'Ingrese la fecha de la aceptación del cliente (no posterior a hoy).',
            'medio' => 'Indique el medio de la aceptación (hasta 100 caracteres).',
            'observaciones' => 'Las observaciones admiten hasta 500 caracteres.',
        ], self::errores(static fn () => ReglasRefinanciacion::validarAceptacion('2026-12-02', '', str_repeat('a', 501), self::HOY)));
        $this->assertSame(['fecha_constancia' => 'Ingrese la fecha de la aceptación del cliente (no posterior a hoy).', 'medio' => 'Indique el medio de la aceptación (hasta 100 caracteres).'], self::errores(static fn () => ReglasRefinanciacion::validarAceptacion(null, str_repeat('m', 101), '', self::HOY)));
        // H-16: el largo se cuenta en unidades de NVARCHAR (un emoji ocupa dos)
        $this->assertSame([], self::errores(static fn () => ReglasRefinanciacion::validarAceptacion(self::HOY, str_repeat('ñ', 100), str_repeat('á', 500), self::HOY)));
        $this->assertArrayHasKey('medio', self::errores(static fn () => ReglasRefinanciacion::validarAceptacion(self::HOY, str_repeat('😀', 51), '', self::HOY)));
    }

    public function testLaAceptacionNoEsAnteriorAlRegistro(): void
    {
        $this->assertSame([], self::errores(static fn () => ReglasRefinanciacion::validarFechaAceptacion('2026-11-28', '2026-11-28')));
        $this->assertSame(['fecha_constancia' => 'La aceptación no puede ser anterior al registro de la propuesta.'], self::errores(static fn () => ReglasRefinanciacion::validarFechaAceptacion('2026-11-27', '2026-11-28')));
    }

    // ── CU-96: cancelación ──────────────────────────────────────────────────────────────────────────────────────

    public function testTipoDeCancelacionSegunElRol(): void
    {
        $this->assertSame('Desistimiento', ReglasRefinanciacion::tipoCancelacion('AnalistaCredito'));
        $this->assertSame('Administrativa', ReglasRefinanciacion::tipoCancelacion('Gerente'));
        $this->expectException(ReglaNegocioException::class);
        $this->expectExceptionMessage('Solo el Analista de Crédito o el Gerente pueden cancelar una propuesta.');
        ReglasRefinanciacion::tipoCancelacion('Cajero');
    }

    public function testCancelacion(): void
    {
        $this->assertSame([], self::errores(static fn () => ReglasRefinanciacion::validarCancelacion('Desistimiento', 'El cliente desistió', self::HOY, 'Correo', self::HOY)));
        // La causa administrativa no lleva constancia del cliente
        $this->assertSame([], self::errores(static fn () => ReglasRefinanciacion::validarCancelacion('Administrativa', 'Error de carga', null, '', self::HOY)));
        $this->assertSame(
            ['fecha_desistimiento', 'medio_desistimiento'],
            array_keys(self::errores(static fn () => ReglasRefinanciacion::validarCancelacion('Desistimiento', 'El cliente desistió', '2026-12-02', '', self::HOY))),
        );
        $this->assertArrayHasKey('motivo', self::errores(static fn () => ReglasRefinanciacion::validarCancelacion('Administrativa', '', null, '', self::HOY)));
        $this->assertArrayHasKey('motivo', self::errores(static fn () => ReglasRefinanciacion::validarCancelacion('Administrativa', str_repeat('x', 501), null, '', self::HOY)));
    }

    public function testEstadosCancelables(): void
    {
        foreach (['PendienteResolucion', 'AprobadaPendienteAceptacion', 'Observada'] as $e) {
            $this->assertTrue(ReglasRefinanciacion::cancelable($e), $e);
        }
        foreach (['Aplicada', 'Rechazada', 'Vencida', 'Cancelada'] as $e) {
            $this->assertFalse(ReglasRefinanciacion::cancelable($e), $e);
        }
    }
}
