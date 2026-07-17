"""Dashboard estático del estado del despacho completo."""

from collections import Counter

from . import clientes as clientes_mod
from . import graficas, rutas, tareas as tareas_mod


def generar() -> str:
    lista_clientes = clientes_mod.lista()
    lista_tareas = tareas_mod.lista()
    por_estado = Counter(t["estado"] for t in lista_tareas)

    cuerpo = [
        "<div><h1 style='margin:0;font-size:22px'>Panel de ContatIA</h1>"
        "<p style='margin:4px 0 0;color:var(--text-muted);font-size:13px'>"
        "Estado del despacho — generado por <code>bin/contatia dashboard</code>.</p></div>",
        graficas.tiles([
            ("Clientes activos", str(len(lista_clientes)), ""),
            ("Tareas abiertas", str(sum(v for k, v in por_estado.items() if k not in ("cerrada", "entregada"))), ""),
            ("Requieren decisión humana", str(por_estado.get("requiere_decision_humana", 0)), "revisar con la Contadora en Jefe"),
            ("Tareas cerradas", str(por_estado.get("cerrada", 0)), ""),
        ]),
    ]

    if por_estado:
        orden = ["nueva", "esperando_informacion", "lista_para_procesar", "en_ejecucion",
                 "en_revision", "requiere_decision_humana", "aprobada", "entregada", "cerrada"]
        from decimal import Decimal
        cuerpo.append(graficas.barras_horizontales(
            [(e.replace("_", " "), Decimal(por_estado.get(e, 0))) for e in orden if por_estado.get(e, 0)],
            "Tareas por estado", "Todas las tareas registradas en el despacho",
        ))

    filas_clientes = [
        [c["rfc"], c["razon_social"], c["modelo"].replace("_", " "),
         c["periodos"][-1] if c["periodos"] else "sin periodos"]
        for c in lista_clientes
    ]
    cuerpo.append(
        "<div class='tarjeta'><h3>Clientes del despacho</h3>"
        + graficas.tabla(["RFC", "Razón social", "Servicio", "Último periodo"], filas_clientes)
        + "</div>"
    )

    if lista_tareas:
        recientes = sorted(lista_tareas, key=lambda t: t["id"], reverse=True)[:10]
        cuerpo.append(
            "<div class='tarjeta'><h3>Tareas recientes</h3>"
            + graficas.tabla(
                ["Cliente", "Periodo", "Título", "Estado"],
                [[t["cliente"], t["periodo"], t["titulo"], t["estado"].replace("_", " ")] for t in recientes],
            )
            + "</div>"
        )

    html = graficas.pagina("Panel de ContatIA", "\n".join(cuerpo))
    rutas.DASHBOARD.mkdir(parents=True, exist_ok=True)
    destino = rutas.DASHBOARD / "index.html"
    destino.write_text(html, encoding="utf-8")
    return str(destino.relative_to(rutas.RAIZ))
