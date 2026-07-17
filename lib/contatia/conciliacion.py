"""Conciliación bancaria: relaciona movimientos con CFDI.

Solo las coincidencias de alta confianza se aplican en automático (Nivel 2);
el resto queda como propuesta o pendiente. Nunca se "cuadra" con ajustes.
"""

import json
from datetime import date
from decimal import Decimal

import yaml

from . import bitacora, rutas

VENTANA_DIAS_ALTA = 3
VENTANA_DIAS_MEDIA = 10
TOLERANCIA = Decimal("0.01")


def _dias(a: str, b: str) -> int:
    return abs((date.fromisoformat(a[:10]) - date.fromisoformat(b[:10])).days)


def conciliar(cliente: str, periodo: str) -> dict:
    cliente = cliente.upper()
    dper = rutas.dir_periodo(cliente, periodo)
    trabajo = dper / "trabajo"

    f_cfdi = trabajo / "cfdi.json"
    f_mov = trabajo / "movimientos.json"
    if not f_cfdi.exists() or not f_mov.exists():
        faltan = [f.name for f in (f_cfdi, f_mov) if not f.exists()]
        raise FileNotFoundError(
            f"Faltan insumos para conciliar: {', '.join(faltan)}. "
            "Importa primero los CFDI y los estados de cuenta."
        )

    comprobantes = json.loads(f_cfdi.read_text(encoding="utf-8"))["comprobantes"]
    movimientos = json.loads(f_mov.read_text(encoding="utf-8"))["movimientos"]

    exp = yaml.safe_load((rutas.dir_cliente(cliente) / "expediente.yml").read_text(encoding="utf-8"))
    umbral = Decimal(str(exp.get("autorizaciones", {}).get("umbral_materialidad_mxn", 10000)))

    # Candidatos: CFDI vigentes de ingreso (para abonos) y recibidos (para cargos).
    # Los CFDI tipo P concilian por el monto de cada pago del complemento.
    candidatos = []
    for c in comprobantes:
        if c["tipo"] == "I" and c["sentido"] == "emitidos":
            candidatos.append({"uuid": c["uuid"], "lado": "abono", "monto": Decimal(c["total"]),
                               "fecha": c["fecha"][:10], "contraparte": c["receptor_nombre"]})
        elif c["tipo"] in ("I", "E") and c["sentido"] == "recibidos":
            candidatos.append({"uuid": c["uuid"], "lado": "cargo", "monto": Decimal(c["total"]),
                               "fecha": c["fecha"][:10], "contraparte": c["emisor_nombre"]})
        elif c["tipo"] == "P":
            lado = "abono" if c["sentido"] == "emitidos" else "cargo"
            for p in c.get("pagos", []):
                candidatos.append({"uuid": c["uuid"], "lado": lado, "monto": Decimal(p["monto"]),
                                   "fecha": p["fecha_pago"][:10] or c["fecha"][:10],
                                   "contraparte": c["receptor_nombre"] if lado == "abono" else c["emisor_nombre"]})

    conciliados, propuestas, usados = [], [], set()

    def buscar(mov, lado, monto):
        mejores = (None, None)  # (candidato, dias)
        for cand in candidatos:
            if id(cand) in usados or cand["lado"] != lado:
                continue
            if abs(cand["monto"] - monto) > TOLERANCIA:
                continue
            d = _dias(mov["fecha"], cand["fecha"])
            if d > VENTANA_DIAS_MEDIA:
                continue
            if mejores[0] is None or d < mejores[1]:
                mejores = (cand, d)
        return mejores

    transferencias_internas = []
    pendientes = []
    for mov in movimientos:
        cargo, abono = Decimal(mov["cargo"]), Decimal(mov["abono"])
        lado = "abono" if abono > 0 else "cargo"
        monto = abono if abono > 0 else cargo

        concepto = mov["concepto"].lower()
        if "traspaso" in concepto or "transferencia entre cuentas" in concepto:
            transferencias_internas.append({"movimiento": mov["id"], "concepto": mov["concepto"], "monto": str(monto)})
            continue

        cand, d = buscar(mov, lado, monto)
        if cand is None:
            pendientes.append({
                "movimiento": mov["id"], "fecha": mov["fecha"], "concepto": mov["concepto"],
                "lado": lado, "monto": str(monto),
                "material": bool(monto >= umbral),
                "motivo": "sin CFDI con monto coincidente en la ventana de fechas",
            })
            continue
        usados.add(id(cand))
        registro = {
            "movimiento": mov["id"], "uuid": cand["uuid"], "lado": lado,
            "monto": str(monto), "dias_diferencia": d, "contraparte": cand["contraparte"],
        }
        if d <= VENTANA_DIAS_ALTA:
            registro["confianza"] = "alta"
            conciliados.append(registro)
        else:
            registro["confianza"] = "media"
            propuestas.append(registro)

    cfdi_sin_cobro = [c["uuid"] for c in candidatos if id(c) not in usados]
    materiales = [p for p in pendientes if p["material"]]

    resultado = {
        "cliente": cliente, "periodo": periodo,
        "conciliados": conciliados,
        "propuestas": propuestas,
        "pendientes": pendientes,
        "transferencias_internas": transferencias_internas,
        "cfdi_sin_movimiento": cfdi_sin_cobro,
        "escalamientos": {
            "partidas_materiales_sin_soporte": materiales,
            "requiere_decision_humana": bool(materiales),
        },
        "resumen": {
            "movimientos": len(movimientos),
            "conciliados_alta_confianza": len(conciliados),
            "propuestas_revision": len(propuestas),
            "pendientes": len(pendientes),
            "transferencias_internas": len(transferencias_internas),
            "cfdi_sin_movimiento": len(cfdi_sin_cobro),
        },
    }
    salida = trabajo / "conciliacion.json"
    salida.write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding="utf-8")

    bitacora.registrar(
        accion="conciliacion.ejecutar", actor="agente-conciliacion-bancaria",
        cliente=cliente, periodo=periodo, nivel_autonomia=2,
        detalle=(f"{len(conciliados)} conciliados alta confianza, {len(propuestas)} propuestas, "
                 f"{len(pendientes)} pendientes ({len(materiales)} materiales que escalan)"),
        evidencia=[str(salida.relative_to(rutas.RAIZ))],
        confianza="alta" if not materiales else "media",
    )
    return resultado
