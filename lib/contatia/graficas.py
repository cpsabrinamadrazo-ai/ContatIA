"""Gráficas SVG para reportes y dashboard.

Sigue el skill dataviz: una sola serie por gráfica (un solo tono, sin
leyenda), etiquetas directas selectivas, marcas delgadas con extremo
redondeado, rejilla recesiva y tema claro/oscuro por variables CSS.
"""

from decimal import Decimal
from xml.sax.saxutils import escape

# Bloque de estilos que define los roles de color (referencia dataviz).
ESTILOS = """
<style>
.viz-root {
  color-scheme: light;
  --surface-1: #fcfcfb; --page: #f9f9f7;
  --text-primary: #0b0b0b; --text-secondary: #52514e; --text-muted: #898781;
  --grid: #e1e0d9; --baseline: #c3c2b7; --border: rgba(11,11,11,0.10);
  --series-1: #2a78d6;
  --status-good: #0ca30c; --status-warning: #fab219;
  --status-serious: #ec835a; --status-critical: #d03b3b;
  --delta-good: #006300;
  font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
  color: var(--text-primary); background: var(--page);
}
@media (prefers-color-scheme: dark) {
  :root:where(:not([data-theme="light"])) .viz-root {
    color-scheme: dark;
    --surface-1: #1a1a19; --page: #0d0d0d;
    --text-primary: #ffffff; --text-secondary: #c3c2b7; --text-muted: #898781;
    --grid: #2c2c2a; --baseline: #383835; --border: rgba(255,255,255,0.10);
    --series-1: #3987e5; --delta-good: #0ca30c;
  }
}
:root[data-theme="dark"] .viz-root {
  color-scheme: dark;
  --surface-1: #1a1a19; --page: #0d0d0d;
  --text-primary: #ffffff; --text-secondary: #c3c2b7; --text-muted: #898781;
  --grid: #2c2c2a; --baseline: #383835; --border: rgba(255,255,255,0.10);
  --series-1: #3987e5; --delta-good: #0ca30c;
}
.tarjeta { background: var(--surface-1); border: 1px solid var(--border);
  border-radius: 10px; padding: 16px 20px; }
.tarjeta h3 { margin: 0 0 2px; font-size: 14px; font-weight: 600; }
.tarjeta .sub { margin: 0 0 12px; font-size: 12px; color: var(--text-muted); }
.tiles { display: flex; flex-wrap: wrap; gap: 12px; }
.tile { flex: 1 1 150px; background: var(--surface-1); border: 1px solid var(--border);
  border-radius: 10px; padding: 14px 16px; }
.tile .etiqueta { font-size: 12px; color: var(--text-secondary); }
.tile .valor { font-size: 26px; font-weight: 650; margin-top: 2px; }
.tile .nota { font-size: 11px; color: var(--text-muted); margin-top: 2px; }
table.datos { border-collapse: collapse; width: 100%; font-size: 13px; }
table.datos th { text-align: left; color: var(--text-secondary); font-weight: 600;
  border-bottom: 1px solid var(--baseline); padding: 6px 8px; }
table.datos td { border-bottom: 1px solid var(--grid); padding: 6px 8px; }
table.datos td.num { text-align: right; font-variant-numeric: tabular-nums; }
.viz-svg .barra:hover { opacity: 0.85; }
</style>
"""


def _fmt(valor: Decimal) -> str:
    return f"{valor:,.2f}"


def barras_horizontales(datos: list[tuple[str, Decimal]], titulo: str, subtitulo: str = "",
                        ancho: int = 560) -> str:
    """Barras horizontales de una sola serie con etiquetas directas y tooltip nativo."""
    if not datos:
        return ""
    maximo = max((v for _, v in datos), default=Decimal(1)) or Decimal(1)
    alto_barra, paso, margen_izq, margen_der = 18, 34, 150, 90
    alto = paso * len(datos) + 24
    zona = ancho - margen_izq - margen_der

    filas = []
    for i, (etiqueta, valor) in enumerate(datos):
        y = 12 + i * paso
        w = max(int(zona * float(valor / maximo)), 2) if valor > 0 else 0
        filas.append(
            f'<text x="{margen_izq - 8}" y="{y + alto_barra / 2 + 4}" text-anchor="end" '
            f'font-size="12" fill="var(--text-secondary)">{escape(etiqueta[:24])}</text>'
        )
        if w:
            filas.append(
                f'<rect class="barra" x="{margen_izq}" y="{y}" width="{w}" height="{alto_barra}" '
                f'rx="4" fill="var(--series-1)"><title>{escape(etiqueta)}: {_fmt(valor)}</title></rect>'
            )
        filas.append(
            f'<text x="{margen_izq + (w or 0) + 6}" y="{y + alto_barra / 2 + 4}" font-size="12" '
            f'fill="var(--text-primary)">{_fmt(valor)}</text>'
        )

    svg = (
        f'<svg class="viz-svg" viewBox="0 0 {ancho} {alto}" role="img" '
        f'aria-label="{escape(titulo)}" style="max-width:100%">'
        f'<line x1="{margen_izq}" y1="6" x2="{margen_izq}" y2="{alto - 6}" '
        f'stroke="var(--baseline)" stroke-width="1"/>'
        + "".join(filas) + "</svg>"
    )
    sub = f'<p class="sub">{escape(subtitulo)}</p>' if subtitulo else ""
    return f'<div class="tarjeta"><h3>{escape(titulo)}</h3>{sub}{svg}</div>'


def tiles(valores: list[tuple[str, str, str]]) -> str:
    """Fila de stat tiles: (etiqueta, valor, nota)."""
    piezas = []
    for etiqueta, valor, nota in valores:
        piezas.append(
            f'<div class="tile"><div class="etiqueta">{escape(etiqueta)}</div>'
            f'<div class="valor">{escape(valor)}</div>'
            + (f'<div class="nota">{escape(nota)}</div>' if nota else "")
            + "</div>"
        )
    return f'<div class="tiles">{"".join(piezas)}</div>'


def tabla(encabezados: list[str], filas: list[list[str]], numericas: set[int] = frozenset()) -> str:
    ths = "".join(f"<th>{escape(h)}</th>" for h in encabezados)
    trs = []
    for fila in filas:
        tds = "".join(
            f'<td class="num">{escape(str(c))}</td>' if i in numericas else f"<td>{escape(str(c))}</td>"
            for i, c in enumerate(fila)
        )
        trs.append(f"<tr>{tds}</tr>")
    return f'<table class="datos"><thead><tr>{ths}</tr></thead><tbody>{"".join(trs)}</tbody></table>'


def pagina(titulo: str, cuerpo: str) -> str:
    return (
        "<!doctype html>\n<html lang=\"es\"><head><meta charset=\"utf-8\">"
        f"<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"><title>{escape(titulo)}</title>"
        + ESTILOS +
        "</head><body class=\"viz-root\" style=\"margin:0;padding:24px\">"
        f"<div style=\"max-width:920px;margin:0 auto;display:grid;gap:16px\">{cuerpo}</div>"
        "</body></html>"
    )
