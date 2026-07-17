"""Propuesta de pólizas contables y balanza de comprobación.

Toda póliza referencia su evidencia (UUID y/o movimiento bancario).
Son PROPUESTAS (Nivel 2): la Contadora en Jefe aprueba el cierre.
"""

import json
from decimal import Decimal

from . import bitacora, rutas

# Cuentas del catálogo estándar de la plantilla
CTA = {
    "bancos": "102", "clientes": "105", "iva_acreditable": "118",
    "proveedores": "201", "iva_trasladado": "209",
    "ingresos": "401", "gastos": "601",
}


def _d(x) -> Decimal:
    return Decimal(str(x))


def proponer(cliente: str, periodo: str) -> dict:
    cliente = cliente.upper()
    dper = rutas.dir_periodo(cliente, periodo)
    trabajo = dper / "trabajo"

    f_cfdi, f_conc = trabajo / "cfdi.json", trabajo / "conciliacion.json"
    if not f_cfdi.exists():
        raise FileNotFoundError("Falta trabajo/cfdi.json: importa los CFDI primero.")
    if not f_conc.exists():
        raise FileNotFoundError("Falta trabajo/conciliacion.json: ejecuta `contatia conciliar` primero.")

    comprobantes = {c["uuid"]: c for c in json.loads(f_cfdi.read_text(encoding="utf-8"))["comprobantes"]}
    conc = json.loads(f_conc.read_text(encoding="utf-8"))
    conciliado_por_uuid = {r["uuid"]: r for r in conc["conciliados"]}

    polizas, folio = [], 0

    def poliza(tipo, concepto, movs, evidencia, confianza):
        nonlocal folio
        folio += 1
        cargos = sum(_d(m["cargo"]) for m in movs)
        abonos = sum(_d(m["abono"]) for m in movs)
        assert abs(cargos - abonos) < Decimal("0.01"), f"Póliza descuadrada: {concepto}"
        polizas.append({
            "folio": f"{tipo}-{folio:04d}", "tipo": tipo, "concepto": concepto,
            "movimientos": movs, "evidencia": evidencia, "confianza": confianza,
            "estado": "propuesta",
        })

    for uuid, c in comprobantes.items():
        if c["tipo"] not in ("I", "E"):
            continue
        subtotal, total = _d(c["subtotal"]) - _d(c["descuento"]), _d(c["total"])
        iva = _d(c["iva_trasladado"])
        # Redondeos y retenciones se absorben contra la cuenta de resultados
        base = total - iva
        registro_banco = conciliado_por_uuid.get(uuid)
        conciliado = registro_banco is not None and c["metodo_pago"] != "PPD"

        if c["sentido"] == "emitidos" and c["tipo"] == "I":
            cuenta_contra = CTA["bancos"] if conciliado else CTA["clientes"]
            movs = [
                {"cuenta": cuenta_contra, "cargo": str(total), "abono": "0"},
                {"cuenta": CTA["ingresos"], "cargo": "0", "abono": str(base)},
            ]
            if iva:
                movs.append({"cuenta": CTA["iva_trasladado"], "cargo": "0", "abono": str(iva)})
            evidencia = [f"CFDI {uuid}"] + ([f"mov {registro_banco['movimiento']}"] if conciliado else [])
            poliza("ingreso", f"Venta {c['serie']}{c['folio']} a {c['receptor_nombre']}",
                   movs, evidencia, "alta" if conciliado else "media")

        elif c["sentido"] == "recibidos" and c["tipo"] in ("I", "E"):
            cuenta_contra = CTA["bancos"] if conciliado else CTA["proveedores"]
            movs = [
                {"cuenta": CTA["gastos"], "cargo": str(base), "abono": "0"},
            ]
            if iva:
                movs.append({"cuenta": CTA["iva_acreditable"], "cargo": str(iva), "abono": "0"})
            movs.append({"cuenta": cuenta_contra, "cargo": "0", "abono": str(total)})
            evidencia = [f"CFDI {uuid}"] + ([f"mov {registro_banco['movimiento']}"] if conciliado else [])
            poliza("egreso", f"Gasto de {c['emisor_nombre']}",
                   movs, evidencia, "alta" if conciliado else "media")

    # Balanza de comprobación desde las pólizas propuestas
    saldos: dict[str, dict] = {}
    for p in polizas:
        for m in p["movimientos"]:
            s = saldos.setdefault(m["cuenta"], {"cargos": Decimal(0), "abonos": Decimal(0)})
            s["cargos"] += _d(m["cargo"])
            s["abonos"] += _d(m["abono"])
    balanza = [
        {"cuenta": cta, "cargos": str(s["cargos"]), "abonos": str(s["abonos"]),
         "saldo": str(s["cargos"] - s["abonos"])}
        for cta, s in sorted(saldos.items())
    ]
    total_cargos = sum(_d(b["cargos"]) for b in balanza)
    total_abonos = sum(_d(b["abonos"]) for b in balanza)

    resultado = {
        "cliente": cliente, "periodo": periodo,
        "polizas": polizas,
        "balanza": balanza,
        "cuadrada": bool(abs(total_cargos - total_abonos) < Decimal("0.01")),
        "total_cargos": str(total_cargos),
        "total_abonos": str(total_abonos),
        "nota": "Pólizas PROPUESTAS con catálogo estándar; la clasificación fina "
                "por tipo de gasto y las de nómina/PPD pendientes de criterio.",
    }
    (trabajo / "polizas.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding="utf-8")

    bitacora.registrar(
        accion="polizas.proponer", actor="agente-contable", cliente=cliente, periodo=periodo,
        nivel_autonomia=2,
        detalle=f"{len(polizas)} pólizas propuestas; balanza {'cuadrada' if resultado['cuadrada'] else 'DESCUADRADA'}",
        evidencia=[str((trabajo / 'polizas.json').relative_to(rutas.RAIZ))],
        confianza="alta" if resultado["cuadrada"] else "baja",
    )
    return resultado
