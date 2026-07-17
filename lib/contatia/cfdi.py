"""Procesador de CFDI 4.0 (con soporte de lectura para 3.3).

Valida estructura, extrae datos, clasifica por tipo y detecta duplicados.
Nunca modifica los XML originales: son evidencia.
"""

import json
import shutil
import zipfile
from decimal import Decimal
from pathlib import Path

from . import bitacora, rutas
from xml.etree import ElementTree as ET

NS = {
    "cfdi4": "http://www.sat.gob.mx/cfd/4",
    "cfdi3": "http://www.sat.gob.mx/cfd/3",
    "tfd": "http://www.sat.gob.mx/TimbreFiscalDigital",
    "pago20": "http://www.sat.gob.mx/Pagos20",
    "nomina12": "http://www.sat.gob.mx/nomina12",
}

TIPOS = {"I": "ingreso", "E": "egreso", "P": "pago", "N": "nomina", "T": "traslado"}


def _texto_monto(valor: str | None) -> str:
    return str(Decimal(valor)) if valor else "0"


def parsear_xml(ruta: Path) -> dict:
    """Extrae los datos clave de un CFDI. Lanza ValueError si no es un CFDI válido."""
    try:
        raiz = ET.parse(ruta).getroot()
    except ET.ParseError as e:
        raise ValueError(f"XML mal formado: {e}") from e

    if raiz.tag == f"{{{NS['cfdi4']}}}Comprobante":
        ns = "cfdi4"
    elif raiz.tag == f"{{{NS['cfdi3']}}}Comprobante":
        ns = "cfdi3"
    else:
        raise ValueError(f"No es un CFDI: elemento raíz {raiz.tag}")

    emisor = raiz.find(f"{ns}:Emisor", NS)
    receptor = raiz.find(f"{ns}:Receptor", NS)
    timbre = raiz.find(f"{ns}:Complemento/tfd:TimbreFiscalDigital", NS)
    if emisor is None or receptor is None:
        raise ValueError("CFDI sin Emisor o Receptor")

    tipo = raiz.get("TipoDeComprobante", "")
    datos = {
        "uuid": (timbre.get("UUID", "").upper() if timbre is not None else ""),
        "version": raiz.get("Version", ""),
        "fecha": raiz.get("Fecha", ""),
        "tipo": tipo,
        "tipo_nombre": TIPOS.get(tipo, tipo),
        "serie": raiz.get("Serie", ""),
        "folio": raiz.get("Folio", ""),
        "subtotal": _texto_monto(raiz.get("SubTotal")),
        "descuento": _texto_monto(raiz.get("Descuento")),
        "total": _texto_monto(raiz.get("Total")),
        "moneda": raiz.get("Moneda", "MXN"),
        "metodo_pago": raiz.get("MetodoPago", ""),
        "forma_pago": raiz.get("FormaPago", ""),
        "emisor_rfc": emisor.get("Rfc", "").upper(),
        "emisor_nombre": emisor.get("Nombre", ""),
        "receptor_rfc": receptor.get("Rfc", "").upper(),
        "receptor_nombre": receptor.get("Nombre", ""),
        "uso_cfdi": receptor.get("UsoCFDI", ""),
        "archivo": ruta.name,
    }

    if not datos["uuid"]:
        raise ValueError("CFDI sin TimbreFiscalDigital (UUID); no está timbrado")

    # Impuestos del comprobante
    impuestos = raiz.find(f"{ns}:Impuestos", NS)
    datos["iva_trasladado"] = "0"
    datos["impuestos_retenidos"] = "0"
    if impuestos is not None:
        datos["iva_trasladado"] = _texto_monto(impuestos.get("TotalImpuestosTrasladados"))
        datos["impuestos_retenidos"] = _texto_monto(impuestos.get("TotalImpuestosRetenidos"))

    # Complemento de pagos (PPD)
    if tipo == "P":
        pagos = []
        for pago in raiz.findall(f"{ns}:Complemento/pago20:Pagos/pago20:Pago", NS):
            docs = [
                {
                    "uuid_relacionado": d.get("IdDocumento", "").upper(),
                    "importe_pagado": _texto_monto(d.get("ImpPagado")),
                    "parcialidad": d.get("NumParcialidad", ""),
                }
                for d in pago.findall("pago20:DoctoRelacionado", NS)
            ]
            pagos.append({
                "fecha_pago": pago.get("FechaPago", ""),
                "monto": _texto_monto(pago.get("Monto")),
                "documentos": docs,
            })
        datos["pagos"] = pagos

    return datos


def _extraer_zip(ruta_zip: Path, destino: Path) -> list[Path]:
    extraidos = []
    with zipfile.ZipFile(ruta_zip) as z:
        for nombre in z.namelist():
            if nombre.lower().endswith(".xml") and not nombre.startswith(("__", ".")):
                destino.mkdir(parents=True, exist_ok=True)
                # Aplana la ruta interna para evitar escrituras fuera del destino
                seguro = destino / Path(nombre).name
                with z.open(nombre) as origen, seguro.open("wb") as f:
                    shutil.copyfileobj(origen, f)
                extraidos.append(seguro)
    return extraidos


def importar(archivos: list[str], cliente: str, periodo: str) -> dict:
    """Importa XML o ZIP de CFDI al periodo del cliente y actualiza trabajo/cfdi.json."""
    cliente = cliente.upper()
    dper = rutas.dir_periodo(cliente, periodo, crear=True)
    tmp = dper / "cfdi" / "_entrada"

    pendientes: list[Path] = []
    for a in archivos:
        ruta = Path(a)
        if not ruta.exists():
            raise FileNotFoundError(f"No existe: {ruta}")
        if ruta.suffix.lower() == ".zip":
            pendientes += _extraer_zip(ruta, tmp)
        else:
            pendientes.append(ruta)

    trabajo = dper / "trabajo" / "cfdi.json"
    registro = json.loads(trabajo.read_text(encoding="utf-8")) if trabajo.exists() else {
        "comprobantes": [], "errores": [], "duplicados": []
    }
    uuids = {c["uuid"] for c in registro["comprobantes"]}

    nuevos, errores, duplicados = [], [], []
    for xml in pendientes:
        try:
            datos = parsear_xml(xml)
        except ValueError as e:
            errores.append({"archivo": xml.name, "error": str(e)})
            continue
        if datos["uuid"] in uuids:
            duplicados.append({"archivo": xml.name, "uuid": datos["uuid"]})
            continue

        # Emitido si el emisor es el cliente; recibido si es el receptor.
        if datos["emisor_rfc"] == cliente:
            sentido = "emitidos"
        elif datos["receptor_rfc"] == cliente:
            sentido = "recibidos"
        else:
            errores.append({
                "archivo": xml.name, "uuid": datos["uuid"],
                "error": f"El CFDI no corresponde al cliente {cliente} "
                         f"(emisor {datos['emisor_rfc']}, receptor {datos['receptor_rfc']})",
            })
            continue

        destino = dper / "cfdi" / sentido / f"{datos['uuid']}.xml"
        if xml.resolve() != destino.resolve():
            shutil.copy2(xml, destino)
        datos["sentido"] = sentido
        datos["archivo"] = str(destino.relative_to(rutas.RAIZ))
        uuids.add(datos["uuid"])
        nuevos.append(datos)

    if tmp.exists():
        shutil.rmtree(tmp)

    registro["comprobantes"] += nuevos
    registro["errores"] += errores
    registro["duplicados"] += duplicados
    trabajo.write_text(json.dumps(registro, ensure_ascii=False, indent=2), encoding="utf-8")

    resumen = {
        "importados": len(nuevos),
        "duplicados": len(duplicados),
        "errores": len(errores),
        "total_en_periodo": len(registro["comprobantes"]),
        "detalle_errores": errores,
    }
    bitacora.registrar(
        accion="cfdi.importar", actor="agente-cfdi-facturacion", cliente=cliente, periodo=periodo,
        detalle=f"Importados {len(nuevos)} CFDI ({len(duplicados)} duplicados, {len(errores)} con error)",
        evidencia=[str(trabajo.relative_to(rutas.RAIZ))],
        confianza="alta" if not errores else "media",
    )
    return resumen
