"""Rutas del despacho. Todo vive en el sistema de archivos."""

import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
DESPACHO = RAIZ / "despacho"
CLIENTES = DESPACHO / "clientes"
BITACORA = DESPACHO / "bitacora"
TAREAS = DESPACHO / "tareas"
MEMORIA = DESPACHO / "memoria"
DASHBOARD = RAIZ / "dashboard"

RE_PERIODO = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


def validar_periodo(periodo: str) -> str:
    """Un periodo siempre es AAAA-MM."""
    if not RE_PERIODO.match(periodo or ""):
        raise ValueError(f"Periodo inválido: {periodo!r}. Usa el formato AAAA-MM, p. ej. 2026-06")
    return periodo


def dir_cliente(rfc: str) -> Path:
    d = CLIENTES / rfc.upper().strip()
    if not d.is_dir():
        disponibles = [p.name for p in CLIENTES.iterdir() if p.is_dir() and not p.name.startswith("_")]
        raise FileNotFoundError(
            f"No existe el cliente {rfc}. Clientes dados de alta: {', '.join(disponibles) or 'ninguno'}"
        )
    return d


def dir_periodo(rfc: str, periodo: str, crear: bool = False) -> Path:
    validar_periodo(periodo)
    anio, mes = periodo.split("-")
    d = dir_cliente(rfc) / anio / mes
    if crear:
        for sub in ("cfdi/emitidos", "cfdi/recibidos", "bancos", "trabajo", "reportes", "evidencias"):
            (d / sub).mkdir(parents=True, exist_ok=True)
    return d
