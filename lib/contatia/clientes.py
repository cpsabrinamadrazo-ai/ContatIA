"""Alta y consulta de clientes del despacho."""

import re
import shutil
from datetime import date

import yaml

from . import bitacora, rutas

RE_RFC = re.compile(r"^[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}$")


def alta(rfc: str, nombre: str, regimen: str = "", modelo: str = "contabilidad_ia") -> dict:
    rfc = rfc.upper().strip()
    if not RE_RFC.match(rfc):
        raise ValueError(f"RFC inválido: {rfc!r} (formato esperado: AAA010101AAA o AAAA010101AAA)")
    destino = rutas.CLIENTES / rfc
    if destino.exists():
        raise FileExistsError(f"El cliente {rfc} ya existe en {destino}")
    shutil.copytree(rutas.CLIENTES / "_plantilla", destino)

    exp_path = destino / "expediente.yml"
    exp = yaml.safe_load(exp_path.read_text(encoding="utf-8"))
    exp["datos_fiscales"]["rfc"] = rfc
    exp["datos_fiscales"]["razon_social"] = nombre
    exp["datos_fiscales"]["regimen_fiscal"] = regimen
    exp["servicio"]["modelo"] = modelo
    exp["servicio"]["fecha_alta"] = date.today().isoformat()
    exp_path.write_text(yaml.safe_dump(exp, allow_unicode=True, sort_keys=False), encoding="utf-8")

    bitacora.registrar(
        accion="cliente.alta", actor="cli", cliente=rfc,
        detalle=f"Alta de cliente {nombre} ({rfc}), modelo {modelo}",
        evidencia=[str(exp_path.relative_to(rutas.RAIZ))],
    )
    return exp


def expediente(rfc: str) -> dict:
    return yaml.safe_load((rutas.dir_cliente(rfc) / "expediente.yml").read_text(encoding="utf-8"))


def lista() -> list[dict]:
    resultado = []
    if not rutas.CLIENTES.is_dir():
        return resultado
    for d in sorted(rutas.CLIENTES.iterdir()):
        if not d.is_dir() or d.name.startswith("_"):
            continue
        exp = yaml.safe_load((d / "expediente.yml").read_text(encoding="utf-8"))
        datos = exp.get("datos_fiscales", {})
        periodos = sorted(
            f"{a.name}-{m.name}"
            for a in d.iterdir() if a.is_dir() and a.name.isdigit()
            for m in a.iterdir() if m.is_dir()
        )
        resultado.append({
            "rfc": d.name,
            "razon_social": datos.get("razon_social", ""),
            "modelo": exp.get("servicio", {}).get("modelo", ""),
            "periodos": periodos,
        })
    return resultado
