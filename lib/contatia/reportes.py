"""Reporte financiero mensual del cliente.

Genera estado de resultados preliminar, resumen de IVA y de conciliación,
con gráficas, en HTML + borrador en Markdown para el cliente.
El borrador NO se envía: enviarlo es Nivel 3 (aprobación previa).
"""

import json
from decimal import Decimal

from . import bitacora, graficas, rutas


def _d(x) -> Decimal:
    return Decimal(str(x))


def _cargar(dper, nombre):
    f = dper / "trabajo" / nombre
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def generar(cliente: str, periodo: str) -> dict:
    cliente = cliente.upper()
    dper = rutas.dir_periodo(cliente, periodo)

    cfdi = _cargar(dper, "cfdi.json")
    if cfdi is None:
        raise FileNotFoundError("No hay CFDI importados para este periodo.")
    conc = _cargar(dper, "conciliacion.json")
    poli = _cargar(dper, "polizas.json")

    vigentes = cfdi["comprobantes"]
    ingresos = sum(_d(c["total"]) - _d(c["iva_trasladado"]) for c in vigentes
                   if c["sentido"] == "emitidos" and c["tipo"] == "I")
    gastos = sum(_d(c["total"]) - _d(c["iva_trasladado"]) for c in vigentes
                 if c["sentido"] == "recibidos" and c["tipo"] in ("I", "E"))
    iva_tras = sum(_d(c["iva_trasladado"]) for c in vigentes if c["sentido"] == "emitidos")
    iva_acred = sum(_d(c["iva_trasladado"]) for c in vigentes if c["sentido"] == "recibidos")
    utilidad = ingresos - gastos
    iva_cargo = iva_tras - iva_acred

    datos = {
        "cliente": cliente, "periodo": periodo,
        "ingresos": str(ingresos), "gastos": str(gastos), "utilidad": str(utilidad),
        "iva_trasladado": str(iva_tras), "iva_acreditable": str(iva_acred),
        "iva_a_cargo_preliminar": str(iva_cargo),
        "conciliacion": conc["resumen"] if conc else None,
        "balanza_cuadrada": poli["cuadrada"] if poli else None,
        "preliminar": True,
    }

    # --- HTML con gráficas ---
    margen = (utilidad / ingresos * 100) if ingresos else Decimal(0)
    cuerpo = [
        f"<div><h1 style='margin:0;font-size:22px'>Cierre {periodo} — {cliente}</h1>"
        "<p style='margin:4px 0 0;color:var(--text-muted);font-size:13px'>"
        "Cifras PRELIMINARES generadas por ContatIA; sujetas a revisión y aprobación "
        "de la Contadora en Jefe.</p></div>",
        graficas.tiles([
            ("Ingresos del periodo", f"${ingresos:,.2f}", "sin IVA"),
            ("Gastos del periodo", f"${gastos:,.2f}", "sin IVA"),
            ("Utilidad preliminar", f"${utilidad:,.2f}", f"margen {margen:.1f}%"),
            ("IVA a cargo preliminar", f"${iva_cargo:,.2f}", "trasladado − acreditable"),
        ]),
        graficas.barras_horizontales(
            [("Ingresos", ingresos), ("Gastos", gastos)],
            "Ingresos vs. gastos", "Montos sin IVA del periodo, según CFDI vigentes",
        ),
    ]
    if conc:
        r = conc["resumen"]
        cuerpo.append(graficas.barras_horizontales(
            [
                ("Conciliados", Decimal(r["conciliados_alta_confianza"])),
                ("Propuestas", Decimal(r["propuestas_revision"])),
                ("Pendientes", Decimal(r["pendientes"])),
                ("Transf. internas", Decimal(r["transferencias_internas"])),
            ],
            "Conciliación bancaria", "Movimientos del periodo por estado de conciliación",
        ))
        if conc["escalamientos"]["requiere_decision_humana"]:
            pend = conc["escalamientos"]["partidas_materiales_sin_soporte"]
            cuerpo.append(
                "<div class='tarjeta'><h3>⚠ Requiere decisión humana</h3>"
                f"<p class='sub'>{len(pend)} partidas materiales sin soporte documental</p>"
                + graficas.tabla(
                    ["Fecha", "Concepto", "Lado", "Monto"],
                    [[p["fecha"], p["concepto"], p["lado"], f"${_d(p['monto']):,.2f}"] for p in pend],
                    numericas={3},
                )
                + "</div>"
            )
    if poli:
        cuerpo.append(
            "<div class='tarjeta'><h3>Balanza de comprobación (propuesta)</h3>"
            f"<p class='sub'>{'Cuadrada' if poli['cuadrada'] else 'DESCUADRADA — revisar'} · "
            f"cargos ${_d(poli['total_cargos']):,.2f} · abonos ${_d(poli['total_abonos']):,.2f}</p>"
            + graficas.tabla(
                ["Cuenta", "Cargos", "Abonos", "Saldo"],
                [[b["cuenta"], f"{_d(b['cargos']):,.2f}", f"{_d(b['abonos']):,.2f}",
                  f"{_d(b['saldo']):,.2f}"] for b in poli["balanza"]],
                numericas={1, 2, 3},
            )
            + "</div>"
        )

    reportes_dir = dper / "reportes"
    reportes_dir.mkdir(parents=True, exist_ok=True)
    html = reportes_dir / f"cierre-{periodo}.html"
    html.write_text(graficas.pagina(f"Cierre {periodo} — {cliente}", "\n".join(cuerpo)), encoding="utf-8")

    # --- Borrador Markdown para el cliente ---
    borrador = reportes_dir / f"reporte-cliente-{periodo}-BORRADOR.md"
    borrador.write_text(
        f"# Resultados de {periodo} (BORRADOR — no enviar sin aprobación)\n\n"
        f"**Cliente:** {cliente}\n\n"
        f"- Ingresos del mes: ${ingresos:,.2f} (sin IVA)\n"
        f"- Gastos del mes: ${gastos:,.2f} (sin IVA)\n"
        f"- Utilidad preliminar: ${utilidad:,.2f} (margen {margen:.1f}%)\n"
        f"- IVA a cargo preliminar: ${iva_cargo:,.2f}\n\n"
        "Notas del despacho: cifras preliminares sujetas a revisión. "
        "Las excepciones detectadas están en el expediente de trabajo.\n",
        encoding="utf-8",
    )

    datos["reporte_html"] = str(html.relative_to(rutas.RAIZ))
    datos["borrador_cliente"] = str(borrador.relative_to(rutas.RAIZ))
    (dper / "trabajo" / "reporte.json").write_text(
        json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")

    bitacora.registrar(
        accion="reporte.generar", actor="agente-financiero-cfo", cliente=cliente, periodo=periodo,
        nivel_autonomia=2,
        detalle=f"Reporte de cierre {periodo}: ingresos ${ingresos:,.2f}, gastos ${gastos:,.2f}, "
                f"utilidad ${utilidad:,.2f}",
        evidencia=[datos["reporte_html"], datos["borrador_cliente"]],
        confianza="media",
    )
    return datos
