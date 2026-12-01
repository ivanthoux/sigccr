<?php

/**
 * Funciones de presentación del SIG-CCR: permisos, menú y formatos locales (RNF-02, RNF-07).
 */

declare(strict_types=1);

use App\Libraries\Finanzas\Decimal;
use CodeIgniter\I18n\Time;

if (!function_exists('tiene_permiso')) {
    /** La cuenta de la sesión tiene el permiso (la autorización real la hace PermisoFilter, RNF-01). */
    function tiene_permiso(string $permiso): bool
    {
        return in_array($permiso, session('cuenta')['permisos'] ?? [], true);
    }
}

if (!function_exists('menu_panel')) {
    /**
     * Secciones y opciones visibles para la cuenta: con permiso y con la ruta ya construida.
     *
     * @return list<array{titulo: string, icono: string, opciones: list<array{texto: string, icono: string, url: string}>}>
     */
    function menu_panel(): array
    {
        $menu = [];
        foreach (config('Menu')->secciones as $s) {
            $opciones = [];
            foreach ($s['opciones'] as $o) {
                $url = route_to($o['ruta']);
                if ($url !== false && ($o['permiso'] === null || tiene_permiso($o['permiso']))) {
                    $opciones[] = ['texto' => $o['texto'], 'icono' => $o['icono'] ?? $s['icono'], 'url' => site_url(ltrim($url, '/'))];
                }
            }
            if ($opciones !== []) {
                $menu[] = ['titulo' => $s['titulo'], 'icono' => $s['icono'], 'opciones' => $opciones];
            }
        }

        return $menu;
    }
}

if (!function_exists('etiqueta_proceso')) {
    /**
     * Nombre legible de un proceso automático (comando programado) para mostrarlo como responsable de una operación:
     * «Evaluación automática» en lugar de «evaluacion:ejecutar». El registro de auditoría conserva el nombre técnico.
     */
    function etiqueta_proceso(?string $proceso): string
    {
        $nombre = [
            'evaluacion:ejecutar' => 'Evaluación automática',
            'vencimientos:controlar' => 'Control de vencimientos',
            'cartera:punitorios' => 'Cálculo de punitorios',
            'regimen:generar' => 'Régimen informativo',
            'fondos:proyectar' => 'Proyección de fondos',
            'campanas:cerrar' => 'Cierre de campañas',
            'pagos:conciliar' => 'Conciliación de pagos',
            'pagos:notificaciones' => 'Notificaciones de pago',
            'comunicaciones:enviar' => 'Envío de comunicaciones',
            'copias:generar' => 'Copia de seguridad',
            'copias:procesar' => 'Copia de seguridad',
        ][(string) $proceso] ?? null;

        return 'Proceso automático' . ($nombre !== null ? ': ' . $nombre : '');
    }
}

if (!function_exists('recurso')) {
    /**
     * URL de un recurso propio de public/ (CSS o JS del sistema) con su fecha de modificación como versión: al publicar
     * un cambio, el navegador descarga el archivo nuevo en lugar de seguir usando la copia de su caché.
     */
    function recurso(string $ruta): string
    {
        $archivo = FCPATH . ltrim($ruta, '/');

        return base_url($ruta) . (is_file($archivo) ? '?v=' . filemtime($archivo) : '');
    }
}

if (!function_exists('alertas_pendientes')) {
    /** Alertas pendientes del usuario o de su rol, para el indicador del panel (CU-83 paso 1); una consulta por pedido. */
    function alertas_pendientes(): int
    {
        static $cantidad = null;
        $cuenta = session('cuenta');
        if ($cantidad === null) {
            $cantidad = is_array($cuenta) && in_array('alertas.consultar', $cuenta['permisos'] ?? [], true)
                ? (new \App\Services\Comunes\AlertaService())->contarPendientes((int) $cuenta['id'], (string) $cuenta['rol'])
                : 0;
        }

        return $cantidad;
    }
}

if (!function_exists('formato_importe')) {
    /** Importe con separador de miles y coma decimal: $ 1.234,56 (RNF-02). Acepta cadenas, Decimal o números. */
    function formato_importe(string|int|float|Decimal|null $importe, bool $conSigno = true): string
    {
        if ($importe === null || $importe === '') {
            return '';
        }
        $texto = $importe instanceof Decimal ? $importe->toFixed(2) : Decimal::of((string) $importe)->toFixed(2);
        $negativo = str_starts_with($texto, '-');
        [$entero, $dec] = explode('.', ltrim($texto, '-'));
        $entero = strrev(implode('.', str_split(strrev($entero), 3)));

        return ($negativo ? '-' : '') . ($conSigno ? '$ ' : '') . $entero . ',' . $dec;
    }
}

if (!function_exists('formato_fecha')) {
    /** Fecha local dd/mm/aaaa. Las fechas de negocio se muestran tal cual; los instantes, en la zona de negocio. */
    function formato_fecha(string|DateTimeInterface|null $valor): string
    {
        if ($valor === null || $valor === '') {
            return '';
        }
        if (is_string($valor) && preg_match('/^\d{4}-\d{2}-\d{2}$/', $valor)) {
            return implode('/', array_reverse(explode('-', $valor)));
        }

        return a_zona_negocio($valor)->format('d/m/Y');
    }
}

if (!function_exists('formato_fecha_hora')) {
    function formato_fecha_hora(string|DateTimeInterface|null $valor): string
    {
        return $valor === null || $valor === '' ? '' : a_zona_negocio($valor)->format('d/m/Y H:i');
    }
}

if (!function_exists('a_zona_negocio')) {
    function a_zona_negocio(string|DateTimeInterface $valor): Time
    {
        $t = $valor instanceof DateTimeInterface ? Time::createFromInstance($valor) : Time::parse($valor, 'UTC');

        return $t->setTimezone(config('Sigccr')->zonaNegocio);
    }
}

if (!function_exists('etiqueta_estado_cuenta')) {
    /** Etiqueta del estado de una cuenta de acceso (usuarios internos y clientes). */
    function etiqueta_estado_cuenta(string $estado): string
    {
        [$texto, $clase] = [
            'PendienteActivacion' => ['Pendiente de activación', 'text-bg-warning'],
            'Habilitada' => ['Habilitado', 'text-bg-success'],
            'BloqueadaTemporalmente' => ['Bloqueado temporalmente', 'text-bg-danger'],
            'Desactivada' => ['Desactivado', 'text-bg-secondary'],
        ][$estado] ?? [$estado, 'text-bg-light'];

        return '<span class="badge rounded-pill ' . $clase . '">' . esc($texto) . '</span>';
    }
}

if (!function_exists('campo_invalido')) {
    /**
     * Atributos para un campo con error de validación: ' is-invalid" aria-invalid="true" aria-describedby="error-…' se
     * agrega a class="...". Si el campo tiene un texto de ayuda, se pasa su id en $ayuda y el campo no declara su propio
     * aria-describedby: el helper lo emite siempre, con el error primero y la ayuda después (un atributo repetido se
     * descarta y la ayuda dejaba de leerse justo cuando hay error).
     */
    function campo_invalido(string $campo, string $ayuda = ''): string
    {
        $ayuda = esc($ayuda, 'attr');
        if (!isset((session('errores') ?? [])[$campo])) {
            return $ayuda === '' ? '' : '" aria-describedby="' . $ayuda;
        }

        return ' is-invalid" aria-invalid="true" aria-describedby="error-' . esc($campo, 'attr') . ($ayuda === '' ? '' : ' ' . $ayuda);
    }
}

if (!function_exists('hay_criterios')) {
    /**
     * Si un listado tiene algún criterio de búsqueda aplicado (para mostrar abiertos los filtros plegables).
     *
     * @param array<string, mixed> $criterios
     */
    function hay_criterios(array $criterios): bool
    {
        return array_filter($criterios, static fn ($x): bool => (string) $x !== '') !== [];
    }
}

if (!function_exists('grupo_invalido')) {
    /**
     * Atributos para cada opción de un grupo de radios con error (por ejemplo, el rol): la marca como inválida y le
     * asocia el mensaje de error_campo(), para que el lector de pantalla lo lea al llegar al grupo.
     */
    function grupo_invalido(string $campo): string
    {
        return isset((session('errores') ?? [])[$campo]) ? ' aria-invalid="true" aria-describedby="error-' . esc($campo, 'attr') . '"' : '';
    }
}

if (!function_exists('error_campo')) {
    /** Mensaje de error de un campo, debajo del control (Bootstrap invalid-feedback). */
    function error_campo(string $campo): string
    {
        $mensaje = (session('errores') ?? [])[$campo] ?? null;

        return $mensaje === null ? '' : '<div class="invalid-feedback d-block" id="error-' . esc($campo, 'attr') . '">' . esc($mensaje) . '</div>';
    }
}

if (!function_exists('formato_cuit')) {
    /** CUIT/CUIL con guiones: 20-12345678-6. */
    function formato_cuit(?string $cuit): string
    {
        return $cuit === null || strlen($cuit) !== 11 ? (string) $cuit : substr($cuit, 0, 2) . '-' . substr($cuit, 2, 8) . '-' . substr($cuit, 10);
    }
}

if (!function_exists('formato_porcentaje')) {
    /** Tasa en tanto por uno como porcentaje local: 0.795856 -> 79,59 % (RN-63). */
    function formato_porcentaje(string|Decimal|null $tasa, int $decimales = 2): string
    {
        if ($tasa === null || $tasa === '') {
            return '';
        }

        return str_replace('.', ',', ($tasa instanceof Decimal ? $tasa : Decimal::of($tasa))->toPercent($decimales)) . ' %';
    }
}

if (!function_exists('texto_gasto_administrativo')) {
    /**
     * Gasto administrativo de una versión de condiciones: importe fijo o porcentaje del capital por cuota (D-28).
     *
     * @param array<string, mixed> $version
     */
    function texto_gasto_administrativo(array $version): string
    {
        return ($version['tipo_gasto_administrativo'] ?? 'Fijo') === 'Porcentual'
            ? formato_porcentaje((string) $version['gasto_administrativo_pct'], 2) . ' del capital por cuota'
            : formato_importe((string) $version['gasto_administrativo_cuota']) . ' por cuota';
    }
}

if (!function_exists('etiqueta_estado_solicitud')) {
    /** Insignia del estado de una solicitud (4.2.3). */
    function etiqueta_estado_solicitud(string $estado, ?string $tipoRechazo = null): string
    {
        $clase = match (true) {
            in_array($estado, ['Liquidada', 'AprobadaPendienteLiquidacion'], true) => 'text-bg-success',
            in_array($estado, ['Rechazada', 'Cancelada', 'Vencida'], true) => 'text-bg-secondary',
            in_array($estado, ['PendienteDocumentacion', 'DevueltaRevision', 'PendienteContingencia'], true) => 'text-bg-warning',
            default => 'text-bg-light border',
        };
        $texto = \App\Libraries\Solicitudes\EstadosSolicitud::etiqueta($estado) . ($estado === 'Rechazada' && $tipoRechazo === 'Documental' ? ' (documental)' : '');

        return '<span class="badge rounded-pill ' . $clase . '">' . esc($texto) . '</span>';
    }
}

if (!function_exists('finalizar_sesion')) {
    /**
     * Cierra la sesión actual sin perder el mensaje para la pantalla siguiente (RNF-11): borra todos sus datos y
     * cambia el identificador eliminando la sesión anterior. Con session()->destroy() el mensaje que se agrega con
     * with() se escribía en una sesión ya destruida y no llegaba a mostrarse.
     */
    function finalizar_sesion(): void
    {
        $sesion = session();
        $sesion->remove(array_keys((array) $sesion->get()));
        $sesion->regenerate(true);
    }
}

if (!function_exists('hoy_negocio')) {
    /**
     * Fecha de hoy en la zona de negocio (Y-m-d). PHP corre en UTC (3.5.1): date('Y-m-d') da el día siguiente entre
     * las 21:00 y las 24:00 de Argentina, y los formularios proponían una fecha futura que la validación rechaza.
     */
    function hoy_negocio(): string
    {
        return \CodeIgniter\I18n\Time::now(config('Sigccr')->zonaNegocio)->format('Y-m-d');
    }
}

if (!function_exists('valor_reporte')) {
    /**
     * Valor de un indicador o una celda de los reportes (SS-09, D-44) según su tipo: importe, entero, decimal,
     * porcentaje (ya expresado en %), fecha, fechahora o texto. Los vacíos se muestran con una raya.
     */
    function valor_reporte(mixed $valor, string $tipo, bool $conSigno = false): string
    {
        if ($valor === null || $valor === '') {
            return '—';
        }

        return match ($tipo) {
            'importe' => formato_importe((string) $valor, $conSigno),
            'entero' => number_format((int) $valor, 0, ',', '.'),
            'decimal' => number_format((float) $valor, 1, ',', '.'),
            'porcentaje' => number_format((float) $valor, 2, ',', '.') . ' %',
            'fecha' => formato_fecha((string) $valor),
            'fechahora' => formato_fecha_hora((string) $valor),
            default => (string) $valor,
        };
    }
}

if (!function_exists('texto_css')) {
    /** Cadena CSS entre comillas, sin saltos de línea ni forma de cerrar el bloque <style> (D-57). */
    function texto_css(string $texto): string
    {
        return '"' . strtr(trim((string) preg_replace('/\s+/u', ' ', $texto)), ['\\' => '\\\\', '"' => '\"', '<' => '\3C ', '>' => '\3E ']) . '"';
    }
}

if (!function_exists('datos_impresion')) {
    /**
     * Datos comunes de la impresión formal de un documento (D-57): entidad, título, momento de emisión y usuario.
     *
     * @return array{entidad: string, cuit: string, domicilio: string, titulo: string, emitido: string, usuario: string}
     */
    function datos_impresion(string $titulo): array
    {
        static $emitido = null;
        $emitido ??= \CodeIgniter\I18n\Time::now(config('Sigccr')->zonaNegocio)->format('d/m/Y H:i');
        $c = config('Sigccr');
        $cuenta = session('cuenta') ?? [];

        return [
            'entidad' => $c->entidadRazonSocial, 'cuit' => $c->entidadCuit !== '' ? formato_cuit($c->entidadCuit) : '', 'domicilio' => $c->entidadDomicilio,
            'titulo' => $titulo, 'emitido' => $emitido, 'usuario' => (string) ($cuenta['nombre'] ?? $cuenta['correo'] ?? ''),
        ];
    }
}

if (!function_exists('estilo_impresion')) {
    /**
     * Márgenes de la hoja impresa con la cabecera y el pie de cada página (D-57): la entidad y el título arriba; la
     * fecha y hora de emisión, el usuario y «Página N de M» abajo. Los navegadores basados en Chromium (Chrome y Edge
     * desde la versión 131) dibujan estas cajas de margen; los demás imprimen el documento sin ellas.
     */
    function estilo_impresion(string $titulo): string
    {
        $d = datos_impresion($titulo);
        $pie = 'Emitido el ' . $d['emitido'] . ($d['usuario'] !== '' ? ' por ' . $d['usuario'] : '') . ' · SIG-CCR';
        $caja = 'font-family: Arial, Helvetica, sans-serif; font-size: 8pt; color: #3d4a48;';

        return '<style media="print">@page { margin: 20mm 14mm 18mm 14mm;'
            . ' @top-left { content: ' . texto_css($d['entidad']) . "; {$caja} vertical-align: bottom; padding-bottom: 3mm; }"
            . ' @top-right { content: ' . texto_css($d['titulo']) . "; {$caja} vertical-align: bottom; padding-bottom: 3mm; text-align: right; }"
            . ' @bottom-left { content: ' . texto_css($pie) . "; {$caja} vertical-align: top; padding-top: 3mm; }"
            . " @bottom-right { content: \"Página \" counter(page) \" de \" counter(pages); {$caja} vertical-align: top; padding-top: 3mm; text-align: right; }"
            . ' }</style>';
    }
}

if (!function_exists('cabecera_impresion')) {
    /**
     * Cabecera formal de la primera hoja de un informe impreso (D-57): entidad, título del informe, fecha y hora de
     * emisión y usuario. Solo se ve al imprimir; los documentos con su propio encabezado (contrato, comprobantes y
     * constancias) llevan solo la cabecera y el pie de cada página.
     */
    function cabecera_impresion(string $titulo): string
    {
        $d = datos_impresion($titulo);
        $identidad = implode(' · ', array_filter([$d['cuit'] !== '' ? 'CUIT ' . $d['cuit'] : '', $d['domicilio']]));

        return '<div class="cabecera-impresion d-none d-print-block">'
            . '<div class="d-flex justify-content-between align-items-end gap-3">'
            . '<div><div class="entidad">' . esc($d['entidad']) . '</div>' . ($identidad !== '' ? '<div>' . esc($identidad) . '</div>' : '') . '</div>'
            . '<div class="text-end">SIG-CCR<br>Sistema Integral de Gestión de Créditos, Cobranzas y Refinanciación</div></div>'
            . '<div class="titulo-documento">' . esc($d['titulo']) . '</div>'
            . '<div>Emitido el ' . esc(str_replace(' ', ' a las ', $d['emitido'])) . ($d['usuario'] !== '' ? ' por ' . esc($d['usuario']) : '') . '</div>'
            . '</div>';
    }
}

if (!function_exists('acciones_filtro')) {
    /**
     * Botones de los filtros de búsqueda (D-47): el mismo tamaño, orden y texto en todos los listados. Se ubican a la
     * derecha, en la misma línea que los campos si hay lugar y debajo si no, alineados con el borde inferior de los
     * campos. $antes agrega botones propios de la pantalla (por ejemplo, Imprimir) antes de «Limpiar».
     */
    function acciones_filtro(?string $limpiar = null, string $texto = 'Buscar', string $icono = 'bi-search', string $antes = ''): string
    {
        $limpiarHtml = $limpiar === null ? '' : '<a href="' . esc($limpiar, 'attr') . '" class="btn btn-outline-secondary">Limpiar</a>';

        return '<div class="col-12 col-md-auto ms-auto d-flex flex-wrap gap-2 justify-content-end">' . $antes . $limpiarHtml
            . '<button type="submit" class="btn btn-primary text-nowrap"><i class="bi ' . esc($icono, 'attr') . ' me-1" aria-hidden="true"></i>'
            . esc($texto) . '</button></div>';
    }
}

if (!function_exists('fecha_campo')) {
    /**
     * Valor para un campo de fecha del navegador (<input type="date">), que solo acepta aaaa-mm-dd: convierte una
     * fecha dd/mm/aaaa o aaaa-mm-dd; si no es una fecha válida devuelve vacío. Así todas las fechas se ingresan igual.
     */
    function fecha_campo(?string $valor): string
    {
        return \App\Libraries\Validacion\Campos::fecha($valor ?? '') ?? '';
    }
}

if (!function_exists('periodo_campo')) {
    /** Valor para un campo de mes del navegador (<input type="month">, aaaa-mm) a partir de mm/aaaa, mmaaaa o aaaamm. */
    function periodo_campo(?string $valor): string
    {
        $d = preg_replace('/\D/', '', (string) $valor) ?? '';
        if (preg_match('/^(0[1-9]|1[0-2])(\d{4})$/', $d, $m) === 1) {
            return $m[2] . '-' . $m[1];
        }

        return preg_match('/^(\d{4})(0[1-9]|1[0-2])$/', $d, $m) === 1 ? $m[1] . '-' . $m[2] : '';
    }
}
