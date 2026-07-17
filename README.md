# ContatIA — Despacho Contable operado con IA

ContatIA es un **Accounting OS**: un despacho contable digital donde la
Contadora en Jefe dirige el criterio profesional y un conjunto de agentes de
IA ejecuta, revisa y documenta el trabajo operativo.

> Los agentes procesan el trabajo rutinario; la contadora decide sobre lo
> material, ambiguo o riesgoso.

## Cómo está construido

El despacho sigue la **filosofía Unix**: todo es un archivo, cada herramienta
hace una sola cosa bien, y las herramientas se combinan entre sí.

```
ContatIA/
├── CLAUDE.md                 # Instrucciones del Agente Orquestador
├── .claude/agents/           # Los 12 agentes especialistas
├── .claude/skills/graphify/  # Grafo de conocimiento del despacho
├── bin/contatia              # CLI del despacho (comandos componibles)
├── lib/contatia/             # Módulos: CFDI, bancos, conciliación, reportes…
├── despacho/                 # LOS DATOS DEL DESPACHO (la "oficina")
│   ├── clientes/<RFC>/       # Un directorio por cliente (expediente completo)
│   ├── memoria/criterio/     # Decisiones de la Contadora en Jefe
│   ├── memoria/operativa/    # Procesos realizados, pendientes, excepciones
│   ├── bitacora/             # Bitácora inmutable de cada acción (JSONL)
│   ├── tareas/               # Tareas con estados controlados
│   └── calendario/           # Obligaciones y fechas límite
├── docs/                     # Diseño del sistema y procesos documentados
└── dashboard/                # Dashboard web generado (contatia dashboard)
```

## El CLI `contatia`

```bash
bin/contatia cliente alta --rfc ABC123456XYZ --nombre "Empresa ABC"
bin/contatia cliente lista

# Importar información real
bin/contatia importar cfdi archivo.zip --cliente ABC123456XYZ --periodo 2026-06
bin/contatia importar banco estado.csv --cliente ABC123456XYZ --periodo 2026-06 --cuenta BBVA-1234

# Procesar
bin/contatia conciliar --cliente ABC123456XYZ --periodo 2026-06
bin/contatia polizas   --cliente ABC123456XYZ --periodo 2026-06

# Entregar
bin/contatia reporte   --cliente ABC123456XYZ --periodo 2026-06
bin/contatia dashboard

# Controlar
bin/contatia tareas lista
bin/contatia bitacora --cliente ABC123456XYZ
bin/contatia cierre --cliente ABC123456XYZ --periodo 2026-06   # flujo completo
```

Cada comando registra su acción en la bitácora con evidencia y nivel de
confianza. Ningún comando presenta declaraciones, libera pagos ni envía nada
al cliente: eso es **Nivel 4 — exclusivamente humano**.

## Los agentes

El **Agente Orquestador** vive en `CLAUDE.md`: al abrir Claude Code en este
repositorio, Claude actúa como orquestador del despacho. Los especialistas
están en `.claude/agents/`:

| Agente | Función |
|---|---|
| intake-documental | Recibe y ordena documentos, detecta faltantes |
| cfdi-facturacion | Valida y clasifica CFDI 4.0 |
| conciliacion-bancaria | Relaciona movimientos con comprobantes |
| contable | Pólizas, balanzas, cierre preliminar |
| fiscal | Cálculos preliminares y papeles de trabajo |
| nomina | Incidencias, cálculos y recibos timbrados |
| cuentas-por-cobrar | Antigüedad de saldos y cobranza |
| cuentas-por-pagar | Propuestas de pago (nunca libera pagos) |
| financiero-cfo | Proyecciones, escenarios, indicadores |
| cumplimiento | Calendario de obligaciones y alertas |
| comunicacion-clientes | Traducción a lenguaje sencillo |
| auditor | Revisión independiente de todo lo anterior |

## Niveles de autonomía

- **Nivel 1 — automático**: clasificar, extraer, ordenar, detectar faltantes.
- **Nivel 2 — automático con revisión posterior**: conciliaciones de alta
  confianza, reportes recurrentes.
- **Nivel 3 — requiere aprobación previa**: enviar información al cliente,
  declaraciones definitivas, cambios materiales.
- **Nivel 4 — exclusivamente humano**: firmar, presentar, autorizar pagos,
  decidir tratamientos ambiguos.

## Graphify

El despacho entero (código, agentes, expedientes, procesos) puede convertirse
en un grafo de conocimiento consultable:

```
/graphify .
```

Genera `graphify-out/graph.html` (grafo interactivo), `GRAPH_REPORT.md` y
`graph.json`. Instalación local: `uv tool install graphifyy && graphify install`.

## Requisitos

- Python 3.11+ (solo librería estándar, más `pyyaml` y `openpyxl` para Excel).
- Claude Code para operar los agentes.

## Documentación

- `docs/accounting-os.md` — el diseño completo del despacho (visión original).
- `docs/procesos/cierre-mensual.md` — el primer proceso automatizado.
