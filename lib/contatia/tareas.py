"""Tareas del despacho con estados controlados.

Solo la Contadora en Jefe puede aprobar: el paso a `aprobada` exige
--aprobado-por con un nombre humano.
"""

import json
from datetime import datetime, timezone

from . import bitacora, rutas

ESTADOS = [
    "nueva", "esperando_informacion", "lista_para_procesar", "en_ejecucion",
    "en_revision", "requiere_decision_humana", "aprobada", "entregada", "cerrada",
]

# Transiciones permitidas (además, cualquier estado puede regresar a
# esperando_informacion o requiere_decision_humana).
TRANSICIONES = {
    "nueva": {"esperando_informacion", "lista_para_procesar", "en_ejecucion"},
    "esperando_informacion": {"lista_para_procesar", "en_ejecucion"},
    "lista_para_procesar": {"en_ejecucion"},
    "en_ejecucion": {"en_revision"},
    "en_revision": {"requiere_decision_humana", "aprobada", "en_ejecucion"},
    "requiere_decision_humana": {"aprobada", "en_ejecucion", "esperando_informacion"},
    "aprobada": {"entregada"},
    "entregada": {"cerrada"},
    "cerrada": set(),
}
SIEMPRE_PERMITIDO = {"esperando_informacion", "requiere_decision_humana"}


def _archivo(tarea_id: str):
    return rutas.TAREAS / f"{tarea_id}.json"


def crear(titulo: str, cliente: str = "", periodo: str = "", agente: str = "") -> dict:
    rutas.TAREAS.mkdir(parents=True, exist_ok=True)
    ahora = datetime.now(timezone.utc)
    tarea_id = ahora.strftime("%Y%m%d%H%M%S")
    tarea = {
        "id": tarea_id, "titulo": titulo, "cliente": cliente.upper(), "periodo": periodo,
        "agente": agente, "estado": "nueva",
        "historial": [{"ts": ahora.isoformat(timespec="seconds"), "estado": "nueva", "por": "orquestador"}],
    }
    _archivo(tarea_id).write_text(json.dumps(tarea, ensure_ascii=False, indent=2), encoding="utf-8")
    bitacora.registrar(accion="tarea.crear", actor="orquestador", cliente=tarea["cliente"],
                       periodo=periodo, detalle=f"Tarea {tarea_id}: {titulo}")
    return tarea


def mover(tarea_id: str, estado: str, por: str = "orquestador", aprobado_por: str = "") -> dict:
    f = _archivo(tarea_id)
    if not f.exists():
        raise FileNotFoundError(f"No existe la tarea {tarea_id}")
    if estado not in ESTADOS:
        raise ValueError(f"Estado inválido {estado!r}. Estados: {', '.join(ESTADOS)}")
    tarea = json.loads(f.read_text(encoding="utf-8"))
    actual = tarea["estado"]
    if estado not in TRANSICIONES.get(actual, set()) and estado not in SIEMPRE_PERMITIDO:
        raise ValueError(f"Transición no permitida: {actual} → {estado}")
    if estado == "aprobada" and not aprobado_por:
        raise ValueError(
            "Aprobar requiere decisión humana: indica --aprobado-por con el nombre "
            "de la Contadora en Jefe (separación entre preparación y aprobación)."
        )
    tarea["estado"] = estado
    if aprobado_por:
        tarea["aprobado_por"] = aprobado_por
    tarea["historial"].append({
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "estado": estado, "por": aprobado_por or por,
    })
    f.write_text(json.dumps(tarea, ensure_ascii=False, indent=2), encoding="utf-8")
    bitacora.registrar(accion="tarea.mover", actor=por, cliente=tarea["cliente"],
                       periodo=tarea["periodo"], detalle=f"Tarea {tarea_id}: {actual} → {estado}",
                       aprobado_por=aprobado_por)
    return tarea


def lista(estado: str = "", cliente: str = "") -> list[dict]:
    if not rutas.TAREAS.is_dir():
        return []
    tareas = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(rutas.TAREAS.glob("*.json"))]
    if estado:
        tareas = [t for t in tareas if t["estado"] == estado]
    if cliente:
        tareas = [t for t in tareas if t["cliente"] == cliente.upper()]
    return tareas
