"""Valida la consistencia de la entrega del BI Analyst.

Uso: python scripts/validar_entrega.py
Comprueba cobertura del mapeo, KPIs contra el contrato y el EDA, catálogos y enlaces Markdown.
"""

import csv
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PROYECTO = RAIZ.parent
errores = []


def leer_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def check(condicion, mensaje):
    print(("OK    " if condicion else "ERROR ") + mensaje)
    if not condicion:
        errores.append(mensaje)


def mapeo():
    dic = {r["columna"] for r in leer_csv(PROYECTO / "1-data-administrator/metadatos/diccionario_datos_definitivo.csv")}
    mp = leer_csv(RAIZ / "metadatos/mapeo_bts_dimensional.csv")
    cols = {r["columna_bts"] for r in mp}
    check(cols == dic, f"mapeo cubre los {len(dic)} campos del diccionario")
    check(all(r["decision"] in {"incluido", "derivado", "excluido"} for r in mp), "decisiones válidas")
    check(all(r["motivo_uso"] for r in mp), "todo campo tiene motivo")


def kpis():
    kp = {r["id"]: r for r in leer_csv(RAIZ / "metadatos/catalogo_kpis.csv")}
    contrato = (PROYECTO / "1-data-administrator/docs/08_poblaciones_kpis_variables.md").read_text(encoding="utf-8")
    for i in range(1, 12):
        k = f"K{i:02d}"
        fila = re.search(rf"\| {k} \| [^|]+ \| ([^|]+) \|", contrato)
        check(fila is not None and fila.group(1).strip() == kp[k]["formula"],
              f"{k} fórmula igual al contrato")
    eda = {r["id"]: r["valor_2011_2021"] for r in leer_csv(
        PROYECTO / "3-data-analyst-descriptivo/resultados/indicadores_contrato_K.csv")}
    for k, v in eda.items():
        if k in kp:
            check(kp[k]["valor_referencia_2011_2021"] == v, f"{k} valor de referencia = EDA ({v})")


def catalogos():
    raw = {r["catalogo"] for r in leer_csv(RAIZ / "metadatos/catalogos_lookup.csv")}
    for c in raw:
        check((RAIZ / "catalogos/raw" / f"{c}.csv").exists(), f"catálogo raw {c}")
        check((RAIZ / "catalogos/grupo3" / f"{c}.csv").exists(), f"catálogo grupo3 {c}")


def enlaces():
    for md in RAIZ.rglob("*.md"):
        texto = re.sub(r"```.*?```", "", md.read_text(encoding="utf-8"), flags=re.S)
        for destino in re.findall(r"\]\(([^)]+)\)", texto):
            if destino.startswith(("http", "#")):
                continue
            ruta = (md.parent / destino.split("#")[0]).resolve()
            check(ruta.exists(), f"enlace {md.relative_to(RAIZ)} -> {destino}")


if __name__ == "__main__":
    mapeo()
    kpis()
    catalogos()
    enlaces()
    print(f"\n{len(errores)} error(es)")
    sys.exit(1 if errores else 0)
