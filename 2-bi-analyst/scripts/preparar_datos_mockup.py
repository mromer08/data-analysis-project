"""Prepara los datos del mockup del dashboard a partir de insumos reales del repositorio.

Uso: python scripts/preparar_datos_mockup.py [ruta_states-10m.json]
Salida: mockups/datos_mockup.json y, si se indica el TopoJSON de us-atlas, mockups/estados_us.json.
"""

import csv
import gzip
import hashlib
import json
import shutil
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PROYECTO = RAIZ.parent
AGREGADO = PROYECTO / "3-data-analyst-descriptivo/resultados/agregado_mensual_aerolinea_aeropuerto.csv.gz"
FRECUENCIAS = PROYECTO / "1-data-administrator/resultados/diagnostico_132_meses/frecuencias_columnas.csv.gz"
CATALOGOS = RAIZ / "catalogos/grupo3"
SALIDA = RAIZ / "mockups"

# Orden de las medidas en cada fila de los cubos.
MEDIDAS = ["arr_flights", "arr_cancelled", "arr_diverted", "arr_del15", "arr_delay",
           "carrier_delay", "weather_delay", "nas_delay", "security_delay", "late_aircraft_delay"]


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def leer_catalogo(nombre):
    with open(CATALOGOS / f"{nombre}.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def num(v):
    return float(v) if v not in ("", None) else 0.0


def cubos():
    por_anio = defaultdict(lambda: [0.0] * len(MEDIDAS))   # (anio, aerolínea, aeropuerto)
    por_mes = defaultdict(lambda: [0.0] * len(MEDIDAS))    # (anio, mes, aerolínea)
    meses_aeropuerto = defaultdict(set)                    # (anio, aeropuerto) -> meses
    with gzip.open(AGREGADO, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            a, m = int(r["year"]), int(r["month"])
            valores = [num(r[k]) for k in MEDIDAS]
            for cubo, clave in ((por_anio, (a, r["carrier"], r["airport"])), (por_mes, (a, m, r["carrier"]))):
                fila = cubo[clave]
                for i, v in enumerate(valores):
                    fila[i] += v
            meses_aeropuerto[(a, r["airport"])].add(m)
    redondear = lambda fila: [round(v) for v in fila]
    return (
        [[a, c, ap, *redondear(v)] for (a, c, ap), v in sorted(por_anio.items())],
        [[a, m, c, *redondear(v)] for (a, m, c), v in sorted(por_mes.items())],
        [[a, ap, len(ms)] for (a, ap), ms in sorted(meses_aeropuerto.items())],
    )


def aeropuertos(codigos):
    # Última versión de cada código dentro de los catálogos Grupo 3.
    mejor = {}
    for r in leer_catalogo("T_MASTER_CORD"):
        cod = r["AIRPORT"]
        if cod not in codigos or not r["LATITUDE"]:
            continue
        clave = (r["AIRPORT_IS_LATEST"] == "1", int(r["AIRPORT_SEQ_ID"]))
        if cod not in mejor or clave > mejor[cod][0]:
            mejor[cod] = (clave, r)
    return {
        cod: {
            "nombre": r["DISPLAY_AIRPORT_NAME"],
            "ciudad": r["DISPLAY_AIRPORT_CITY_NAME_FULL"],
            "estado": r["AIRPORT_STATE_CODE"],
            "estado_nombre": r["AIRPORT_STATE_NAME"],
            "lat": round(float(r["LATITUDE"]), 4),
            "lon": round(float(r["LONGITUDE"]), 4),
        }
        for cod, (_, r) in sorted(mejor.items())
    }


def aerolineas():
    actual = {r["Code"]: r["Description"] for r in leer_catalogo("L_UNIQUE_CARRIERS")}
    tramos = defaultdict(list)
    for r in leer_catalogo("L_CARRIER_HISTORY"):
        tramos[r["Code"]].append({
            "nombre": r["nombre"],
            "desde": int(r["anio_inicio"]),
            "hasta": int(r["anio_fin"]) if r["anio_fin"] else None,
        })
    return {c: {"nombre": actual.get(c, c), "tramos": sorted(t, key=lambda x: x["desde"])}
            for c, t in sorted(tramos.items())}


def frecuencias():
    f_col = defaultdict(dict)
    interes = {"ArrivalDelayGroups", "CancellationCode", "DepTimeBlk", "DayOfWeek", "DepDelay", "ArrDelay"}
    with gzip.open(FRECUENCIAS, "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["columna"] in interes:
                f_col[r["columna"]][r["valor"]] = int(r["frecuencia"])

    def resumen_retraso(col):
        n = puntual = anticip = severo = suma_min = suma_signo = 0
        for v, c in f_col[col].items():
            if v == "":
                continue
            x = float(v)
            n += c
            puntual += c if x < 15 else 0
            anticip += c if x < 0 else 0
            severo += c if x >= 180 else 0
            suma_min += c * max(x, 0)
            suma_signo += c * x
        return {"n": n, "puntual": puntual, "anticipados": anticip, "severos": severo, "suma_min": round(suma_min),
                "suma_signo": round(suma_signo)}

    grupos = {int(v): c for v, c in f_col["ArrivalDelayGroups"].items() if v != ""}
    return {
        "grupos_llegada": [[g, grupos[g]] for g in sorted(grupos)],
        "grupos_llegada_sin_dato": f_col["ArrivalDelayGroups"].get("", 0),
        "cancelacion": {k: v for k, v in f_col["CancellationCode"].items() if k},
        "bloques_salida": sorted([k, v] for k, v in f_col["DepTimeBlk"].items() if k),
        "dia_semana": sorted([int(k), v] for k, v in f_col["DayOfWeek"].items()),
        "salida": resumen_retraso("DepDelay"),
        "llegada": resumen_retraso("ArrDelay"),
    }


def main():
    SALIDA.mkdir(exist_ok=True)
    anual, mensual, meses_ap = cubos()
    datos = {
        "meta": {
            "generado": date.today().isoformat(),
            "medidas": MEDIDAS,
            "fuentes": {
                str(p.relative_to(PROYECTO)): sha256(p)
                for p in (AGREGADO, FRECUENCIAS, CATALOGOS / "T_MASTER_CORD.csv", CATALOGOS / "L_CARRIER_HISTORY.csv")
            },
        },
        "anual_aerolinea_aeropuerto": anual,
        "mensual_aerolinea": mensual,
        "meses_aeropuerto": meses_ap,
        "aeropuertos": aeropuertos({r[2] for r in anual}),
        "aerolineas": aerolineas(),
        "totales_periodo": frecuencias(),
    }
    destino = SALIDA / "datos_mockup.json"
    destino.write_text(json.dumps(datos, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{destino.relative_to(RAIZ)}: {destino.stat().st_size / 1024:.0f} KB, "
          f"{len(anual)} filas anuales, {len(mensual)} mensuales, {len(datos['aeropuertos'])} aeropuertos")

    if len(sys.argv) > 1:
        shutil.copyfile(sys.argv[1], SALIDA / "estados_us.json")
        print("mockups/estados_us.json copiado")


if __name__ == "__main__":
    main()
