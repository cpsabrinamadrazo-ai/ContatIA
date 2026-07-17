"""Bitácora inmutable del despacho (JSONL, solo se agrega).

Cada acción responde: qué se hizo, quién, con qué evidencia, con qué nivel
de confianza y bajo qué nivel de autonomía.
"""

import getpass
import json
from datetime import datetime, timezone

from . import rutas


def registrar(
    accion: str,
    actor: str,
    detalle: str,
    cliente: str = "",
    periodo: str = "",
    evidencia: list[str] | None = None,
    confianza: str = "",
    nivel_autonomia: int = 1,
    revisado_por: str = "",
    aprobado_por: str = "",
) -> dict:
    entrada = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "actor": actor,
        "usuario_sistema": getpass.getuser(),
        "accion": accion,
        "cliente": cliente,
        "periodo": periodo,
        "detalle": detalle,
        "evidencia": evidencia or [],
        "confianza": confianza,
        "nivel_autonomia": nivel_autonomia,
        "revisado_por": revisado_por,
        "aprobado_por": aprobado_por,
    }
    rutas.BITACORA.mkdir(parents=True, exist_ok=True)
    archivo = rutas.BITACORA / f"{datetime.now(timezone.utc):%Y-%m}.jsonl"
    with archivo.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entrada, ensure_ascii=False) + "\n")
    return entrada


def leer(cliente: str = "", periodo: str = "", limite: int = 50) -> list[dict]:
    entradas: list[dict] = []
    if not rutas.BITACORA.is_dir():
        return entradas
    for archivo in sorted(rutas.BITACORA.glob("*.jsonl")):
        for linea in archivo.read_text(encoding="utf-8").splitlines():
            if not linea.strip():
                continue
            e = json.loads(linea)
            if cliente and e.get("cliente") != cliente.upper():
                continue
            if periodo and e.get("periodo") != periodo:
                continue
            entradas.append(e)
    return entradas[-limite:]
