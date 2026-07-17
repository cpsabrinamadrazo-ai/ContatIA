"""Importador de estados de cuenta bancarios (CSV o Excel).

Detecta columnas de forma flexible (fecha, concepto, cargo, abono, saldo).
Lo que no pueda interpretar se reporta como error: prohibido inventar.
"""

import csv
import hashlib
import json
import re
import unicodedata
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

from . import bitacora, rutas

ALIAS_COLUMNAS = {
    "fecha": {"fecha", "fecha operacion", "fecha de operacion", "date", "fecha mov", "fecha movimiento"},
    "concepto": {"concepto", "descripcion", "referencia", "detalle", "movimiento", "description"},
    "cargo": {"cargo", "cargos", "retiro", "retiros", "debito", "debe", "egreso", "withdrawal"},
    "abono": {"abono", "abonos", "deposito", "depositos", "credito", "haber", "ingreso", "deposit"},
    "monto": {"monto", "importe", "cantidad", "amount"},
    "saldo": {"saldo", "balance"},
}

FORMATOS_FECHA = ("%d/%m/%Y", "%d/%m/%y", "%Y-%m-%d", "%d-%m-%Y", "%d-%b-%Y", "%d %b %Y")


def _normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", texto).strip().lower()


def _mapear_columnas(encabezados: list[str]) -> dict[str, int]:
    mapa = {}
    for i, enc in enumerate(encabezados):
        n = _normalizar(enc)
        for campo, alias in ALIAS_COLUMNAS.items():
            if campo not in mapa and n in alias:
                mapa[campo] = i
    return mapa


def _monto(valor) -> Decimal | None:
    if valor is None:
        return None
    if isinstance(valor, (int, float, Decimal)):
        return Decimal(str(valor))
    texto = str(valor).strip().replace("$", "").replace(",", "").replace(" ", "")
    if not texto or texto in {"-", "--"}:
        return None
    negativo = texto.startswith("(") and texto.endswith(")")
    if negativo:
        texto = texto[1:-1]
    try:
        m = Decimal(texto)
    except InvalidOperation:
        return None
    return -m if negativo else m


def _fecha(valor) -> str | None:
    if isinstance(valor, datetime):
        return valor.date().isoformat()
    texto = str(valor).strip()
    for fmt in FORMATOS_FECHA:
        try:
            return datetime.strptime(texto, fmt).date().isoformat()
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(texto).date().isoformat()
    except ValueError:
        return None


def _leer_filas(ruta: Path) -> list[list]:
    if ruta.suffix.lower() in {".xlsx", ".xlsm"}:
        import openpyxl
        hoja = openpyxl.load_workbook(ruta, data_only=True, read_only=True).active
        return [[c for c in fila] for fila in hoja.iter_rows(values_only=True)]
    with ruta.open(encoding="utf-8-sig", newline="") as f:
        muestra = f.read(4096)
        f.seek(0)
        try:
            dialecto = csv.Sniffer().sniff(muestra, delimiters=",;\t")
        except csv.Error:
            dialecto = csv.excel
        return [fila for fila in csv.reader(f, dialecto)]


def importar(archivo: str, cliente: str, periodo: str, cuenta: str) -> dict:
    """Importa un estado de cuenta y actualiza trabajo/movimientos.json."""
    cliente = cliente.upper()
    ruta = Path(archivo)
    if not ruta.exists():
        raise FileNotFoundError(f"No existe: {ruta}")
    dper = rutas.dir_periodo(cliente, periodo, crear=True)

    filas = _leer_filas(ruta)
    # Busca la fila de encabezados en las primeras 15 filas (los estados de
    # cuenta suelen traer logotipos y datos del banco arriba).
    mapa, fila_enc = {}, None
    for i, fila in enumerate(filas[:15]):
        m = _mapear_columnas([str(c) if c is not None else "" for c in fila])
        if "fecha" in m and ("monto" in m or "cargo" in m or "abono" in m):
            mapa, fila_enc = m, i
            break
    if fila_enc is None:
        raise ValueError(
            f"No se reconocieron las columnas del estado de cuenta {ruta.name}. "
            "Se necesita al menos una columna de fecha y una de cargo/abono/monto."
        )

    movimientos, descartadas = [], []
    for num, fila in enumerate(filas[fila_enc + 1:], start=fila_enc + 2):
        if not any(c not in (None, "") for c in fila):
            continue
        fecha = _fecha(fila[mapa["fecha"]]) if mapa["fecha"] < len(fila) else None
        if not fecha:
            descartadas.append({"fila": num, "motivo": "fecha ilegible", "contenido": [str(c) for c in fila]})
            continue
        concepto = str(fila[mapa["concepto"]]).strip() if "concepto" in mapa and mapa["concepto"] < len(fila) and fila[mapa["concepto"]] is not None else ""

        cargo = _monto(fila[mapa["cargo"]]) if "cargo" in mapa and mapa["cargo"] < len(fila) else None
        abono = _monto(fila[mapa["abono"]]) if "abono" in mapa and mapa["abono"] < len(fila) else None
        if cargo is None and abono is None and "monto" in mapa and mapa["monto"] < len(fila):
            monto = _monto(fila[mapa["monto"]])
            if monto is not None:
                cargo, abono = (-monto, None) if monto < 0 else (None, monto)
        if cargo is None and abono is None:
            descartadas.append({"fila": num, "motivo": "sin importe legible", "contenido": [str(c) for c in fila]})
            continue

        saldo = _monto(fila[mapa["saldo"]]) if "saldo" in mapa and mapa["saldo"] < len(fila) else None
        mov_id = hashlib.sha1(f"{cuenta}|{fecha}|{concepto}|{cargo}|{abono}|{num}".encode()).hexdigest()[:12]
        movimientos.append({
            "id": mov_id,
            "cuenta": cuenta,
            "fecha": fecha,
            "concepto": concepto,
            "cargo": str(abs(cargo)) if cargo else "0",
            "abono": str(abono) if abono else "0",
            "saldo": str(saldo) if saldo is not None else "",
            "origen": ruta.name,
        })

    # Guarda copia del original como evidencia
    evidencia = dper / "bancos" / ruta.name
    if ruta.resolve() != evidencia.resolve():
        evidencia.write_bytes(ruta.read_bytes())

    trabajo = dper / "trabajo" / "movimientos.json"
    registro = json.loads(trabajo.read_text(encoding="utf-8")) if trabajo.exists() else {
        "movimientos": [], "descartadas": []
    }
    existentes = {m["id"] for m in registro["movimientos"]}
    nuevos = [m for m in movimientos if m["id"] not in existentes]
    registro["movimientos"] += nuevos
    registro["descartadas"] += descartadas
    trabajo.write_text(json.dumps(registro, ensure_ascii=False, indent=2), encoding="utf-8")

    resumen = {
        "importados": len(nuevos),
        "ya_existian": len(movimientos) - len(nuevos),
        "filas_descartadas": len(descartadas),
        "total_en_periodo": len(registro["movimientos"]),
        "detalle_descartadas": descartadas,
    }
    bitacora.registrar(
        accion="banco.importar", actor="agente-conciliacion-bancaria", cliente=cliente, periodo=periodo,
        detalle=f"Importados {len(nuevos)} movimientos de {cuenta} desde {ruta.name} "
                f"({len(descartadas)} filas descartadas)",
        evidencia=[str(evidencia.relative_to(rutas.RAIZ)), str(trabajo.relative_to(rutas.RAIZ))],
        confianza="alta" if not descartadas else "media",
    )
    return resumen
