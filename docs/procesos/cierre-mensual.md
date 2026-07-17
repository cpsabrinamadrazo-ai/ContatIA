# Proceso: Cierre contable mensual

Primer proceso automatizado del despacho. Es recurrente, tiene entradas y
entregables claros, involucra a varios especialistas y genera valor visible.

## Entradas

- CFDI emitidos y recibidos del periodo (XML 4.0, sueltos o en ZIP).
- Estados de cuenta bancarios del periodo (CSV o Excel).
- Incidencias de nómina (si aplica).
- Expediente del cliente al corriente (`expediente.yml`).

## Flujo

| # | Paso | Ejecuta | Comando / agente | Autonomía |
|---|------|---------|------------------|-----------|
| 1 | Validar documentos recibidos y detectar faltantes | intake-documental | `contatia importar` | Nivel 1 |
| 2 | Importar movimientos bancarios | conciliacion-bancaria | `contatia importar banco` | Nivel 1 |
| 3 | Validar y clasificar CFDI | cfdi-facturacion | `contatia importar cfdi` | Nivel 1 |
| 4 | Conciliar cuentas bancarias | conciliacion-bancaria | `contatia conciliar` | Nivel 2 |
| 5 | Clasificar operaciones y proponer pólizas | contable | `contatia polizas` | Nivel 2 |
| 6 | Revisar incidencias de nómina | nomina | manual + subagente | Nivel 2 |
| 7 | Cálculos fiscales preliminares | fiscal | subagente fiscal | Nivel 2 |
| 8 | Estados financieros y gráficas | financiero-cfo | `contatia reporte` | Nivel 2 |
| 9 | Control de calidad | auditor | subagente auditor | Nivel 2 |
| 10 | Resolver excepciones | Contadora en Jefe | conversación | Nivel 4 |
| 11 | Reporte para el cliente | comunicacion-clientes | borrador | **Nivel 3: no se envía sin aprobación** |

## Salidas

- `despacho/clientes/<RFC>/<AAAA>/<MM>/trabajo/` — cfdi.json, movimientos.json,
  conciliacion.json, polizas.json (trazabilidad completa).
- `despacho/clientes/<RFC>/<AAAA>/<MM>/reportes/` — estados financieros,
  gráficas y borrador del reporte al cliente.
- Entradas en bitácora por cada paso, con nivel de confianza y evidencia.
- Tarea de cierre en estado `requiere_decision_humana` si hubo excepciones,
  o `en_revision` esperando aprobación final.

## Criterios de escalamiento

- Movimientos bancarios sin soporte documental.
- CFDI cancelados con póliza registrada.
- Diferencias de conciliación mayores al umbral de materialidad del cliente.
- Saldos atípicos contra el mes anterior.
- Cualquier situación no cubierta por `despacho/memoria/criterio/`.
