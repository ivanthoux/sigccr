# Resultados de las pruebas de rendimiento del SIG-CCR

**Resultado general:** cumple los criterios del plan.

## Volumen y entorno

```
CodeIgniter v4.7.6 Command Line Tool - Server Time: 2026-12-02 00:49:31 UTC+00:00

Volumen de rendimiento cargado en 17.4 s: 20000 clientes, 30000 créditos, 300000 cuotas (6642 vencidas).
Seeded: App\Database\Seeds\RendimientoSeeder
Carga del volumen: 18 s
Totales de la base (clientes, créditos, cuotas): 20022,30015,300201

/sigccr_e2e-app-1: 1500000000 nanoCPU, 3221225472 bytes
/sigccr_e2e-db-1: 2000000000 nanoCPU, 4294967296 bytes
/sigccr_e2e-web-1: 500000000 nanoCPU, 1073741824 bytes
CPU del equipo de prueba: 4
CI_ENVIRONMENT = production
```

## Carga mixta (RP-01 a RP-05): 10 usuarios durante 9.9 minutos

Criterio: percentil 95 menor que 2000 ms y errores ≤ 1% en las operaciones de RNF-03 y RNF-07. Tiempos en milisegundos.

| Operación | Requisito | Muestras | Por minuto | p50 | p90 | p95 | p99 | Máximo | Errores | Cumple |
|---|---|---|---|---|---|---|---|---|---|---|
| RP-01 Búsqueda de clientes por CUIL | RNF-03 | 313 | 31.6 | 15 | 18 | 27 | 81 | 82 | 0.0 % | Sí |
| RP-01 Búsqueda de clientes por apellido | RNF-03 | 313 | 31.6 | 44 | 56 | 85 | 138 | 180 | 0.0 % | Sí |
| RP-01 Búsqueda de clientes por documento | RNF-03 | 313 | 31.6 | 15 | 19 | 26 | 80 | 81 | 0.0 % | Sí |
| RP-02 Búsqueda del cliente en el cobro | RNF-03 | 477 | 48.1 | 42 | 57 | 82 | 126 | 143 | 0.0 % | Sí |
| RP-03 Deuda del cliente | RNF-03 | 477 | 48.1 | 51 | 106 | 125 | 214 | 665 | 0.0 % | Sí |
| RP-03 Registro del cobro | RNF-03 | 477 | 48.1 | 52 | 68 | 89 | 254 | 339 | 0.0 % | Sí |
| RP-05 Comprobantes del día | RNF-07 | 475 | 47.9 | 15 | 18 | 24 | 65 | 81 | 0.0 % | Sí |
| RP-05 Listado de solicitudes | RNF-07 | 312 | 31.5 | 39 | 55 | 81 | 121 | 132 | 0.0 % | Sí |
| RP-05 Reporte de cartera | Informativo | 52 | 5.2 | 1353 | 1402 | 1437 | 1502 | 1502 | 0.0 % | — |
| RP-05 Reporte de morosidad | Informativo | 52 | 5.2 | 282 | 324 | 339 | 387 | 387 | 0.0 % | — |
| RP-05 Tablero gerencial | Informativo | 52 | 5.2 | 1741 | 1822 | 1869 | 2190 | 2190 | 0.0 % | — |

## Decisiones simultáneas (RP-06, RNF-06)

| Caso | Esperado | Obtenido | Cumple |
|---|---|---|---|
| RP-06a Dos cobros simultáneos de la misma cuota | un solo cobro confirmado | 1 cobro(s) confirmado(s) | Sí |
| RP-06b Dos anulaciones simultáneas del mismo cobro | una sola anulación y un solo saldo a favor | estado Anulado, 1 anulación(es), 1 saldo(s) a favor | Sí |

- RP-06a Cobro simultáneo (RP-06a Cobro simultáneo de la misma cuota 1-1): 69 ms, HTTP 200
- RP-06a Cobro simultáneo (RP-06a Cobro simultáneo de la misma cuota 1-2): 72 ms, HTTP 200
- RP-06b Anulación simultánea (RP-06b Anulación simultánea del mismo cobro 2-1): 47 ms, HTTP 200
- RP-06b Anulación simultánea (RP-06b Anulación simultánea del mismo cobro 2-2): 50 ms, HTTP 200

## Procesos automáticos con el volumen completo (RP-07, RNF-10)

| Proceso | Duración (s) | Código de salida |
|---|---|---|
| cartera:punitorios | 91.7 | 0 |
| fondos:proyectar | 0.2 | 0 |
| vencimientos:controlar | 0.2 | 0 |
| evaluacion:ejecutar | 0.1 | 0 |
