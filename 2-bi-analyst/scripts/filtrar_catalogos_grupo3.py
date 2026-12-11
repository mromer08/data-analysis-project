"""Filtra los catálogos BTS a las aerolíneas y aeropuertos presentes en 2011–2021 (Grupo 3).

Uso: python scripts/filtrar_catalogos_grupo3.py
Los códigos salen del agregado mensual del Data Analyst descriptivo (aeropuerto de llegada).
Los catálogos raw siguen siendo la referencia completa.
"""

import csv
import gzip
import json
import re
import shutil
from datetime import date, datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
RAW = RAIZ / "catalogos" / "raw"
OUT = RAIZ / "catalogos" / "grupo3"
AGREGADO = RAIZ.parent / "3-data-analyst-descriptivo" / "resultados" / "agregado_mensual_aerolinea_aeropuerto.csv.gz"
INICIO, FIN = date(2011, 1, 1), date(2021, 12, 31)

# Catálogos de dominio pequeño: se copian completos.
COPIA_DIRECTA = [
    "L_CANCELLATION", "L_DEPARRBLK", "L_DISTANCE_GROUP_250", "L_ONTIME_DELAY_GROUPS",
    "L_DIVERSIONS", "L_MONTHS", "L_WEEKDAYS", "L_QUARTERS", "L_YESNO_RESP",
    "L_STATE_ABR_AVIATION", "L_STATE_FIPS", "L_WORLD_AREA_CODES",
]


def leer(nombre):
    # BTS publica algunos catálogos en Windows-1252; la salida se normaliza a UTF-8.
    datos = (RAW / f"{nombre}.csv").read_bytes()
    try:
        texto = datos.decode("utf-8-sig")
    except UnicodeDecodeError:
        texto = datos.decode("cp1252")
    return list(csv.DictReader(texto.splitlines()))


def escribir(nombre, filas, campos):
    with open(OUT / f"{nombre}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        w.writerows(filas)
    return len(filas)


def fecha_bts(txt):
    txt = (txt or "").strip()
    return datetime.strptime(txt.split(" ")[0], "%m/%d/%Y").date() if txt else None


def codigo_airline_id(desc):
    # "Nombre: CODIGO" con sufijos opcionales como " (1)" o notas de fusión.
    m = re.search(r":\s*([A-Z0-9]{2,3})\b(?!.*:\s*[A-Z0-9]{2,3}\b)", desc)
    return m.group(1) if m else None


def solapa(ini, fin):
    return (ini is None or ini <= FIN) and (fin is None or fin >= INICIO)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with gzip.open(AGREGADO, "rt", encoding="utf-8") as f:
        agg = list(csv.DictReader(f))
    carriers = {r["carrier"] for r in agg}
    airports = {r["airport"] for r in agg}
    resumen = {}

    for nombre in COPIA_DIRECTA:
        shutil.copyfile(RAW / f"{nombre}.csv", OUT / f"{nombre}.csv")
        resumen[nombre] = len(leer(nombre))

    resumen["L_UNIQUE_CARRIERS"] = escribir(
        "L_UNIQUE_CARRIERS", [r for r in leer("L_UNIQUE_CARRIERS") if r["Code"] in carriers],
        ["Code", "Description"])

    # Historia: "Nombre (AAAA - AAAA)" o "(AAAA - )"; se conservan los tramos que tocan 2011–2021.
    hist = []
    for r in leer("L_CARRIER_HISTORY"):
        m = re.search(r"\((\d{4})\s*-\s*(\d{4})?\s*\)\s*$", r["Description"])
        if r["Code"] not in carriers or not m:
            continue
        ini, fin = int(m.group(1)), int(m.group(2)) if m.group(2) else None
        if ini <= FIN.year and (fin is None or fin >= INICIO.year):
            hist.append({"Code": r["Code"], "Description": r["Description"],
                         "nombre": r["Description"][:m.start()].strip(),
                         "anio_inicio": ini, "anio_fin": fin or ""})
    resumen["L_CARRIER_HISTORY"] = escribir(
        "L_CARRIER_HISTORY", hist, ["Code", "Description", "nombre", "anio_inicio", "anio_fin"])

    resumen["L_AIRLINE_ID"] = escribir(
        "L_AIRLINE_ID",
        [r for r in leer("L_AIRLINE_ID") if codigo_airline_id(r["Description"]) in carriers],
        ["Code", "Description"])

    # Master Coordinate: versiones de aeropuerto vigentes en algún momento de 2011–2021.
    master = [r for r in leer("T_MASTER_CORD")
              if r["AIRPORT"] in airports
              and solapa(fecha_bts(r["AIRPORT_START_DATE"]), fecha_bts(r["AIRPORT_THRU_DATE"]))]
    resumen["T_MASTER_CORD"] = escribir("T_MASTER_CORD", master, list(master[0].keys()))

    ids = {r["AIRPORT_ID"] for r in master}
    seqs = {r["AIRPORT_SEQ_ID"] for r in master}
    mercados = {r["CITY_MARKET_ID"] for r in master}
    for nombre, claves in (("L_AIRPORT_ID", ids), ("L_AIRPORT_SEQ_ID", seqs),
                           ("L_CITY_MARKET_ID", mercados), ("L_AIRPORT", airports)):
        resumen[nombre] = escribir(nombre, [r for r in leer(nombre) if r["Code"] in claves],
                                   ["Code", "Description"])

    faltan_carriers = sorted(carriers - {r["Code"] for r in hist})
    faltan_airports = sorted(airports - {r["AIRPORT"] for r in master})
    reutilizados = sorted({r["AIRPORT"] for r in master
                           if sum(m["AIRPORT"] == r["AIRPORT"] for m in master
                                  if m["AIRPORT_ID"] != r["AIRPORT_ID"])})
    informe = {
        "periodo": f"{INICIO}–{FIN}",
        "fuente_codigos": str(AGREGADO.relative_to(RAIZ.parent)),
        "aerolineas_en_agregado": len(carriers),
        "aeropuertos_en_agregado": len(airports),
        "aeropuertos_id_grupo3": len(ids),
        "versiones_aeropuerto_grupo3": len(seqs),
        "filas_por_catalogo": resumen,
        "aerolineas_sin_historia": faltan_carriers,
        "aeropuertos_sin_coordenadas": faltan_airports,
        "codigos_iata_con_mas_de_un_airport_id": reutilizados,
        "limitacion": "Códigos tomados del aeropuerto de llegada; un aeropuerto solo de origen no aparecería.",
    }
    (OUT / "informe_filtrado.json").write_text(json.dumps(informe, indent=2, ensure_ascii=False),
                                               encoding="utf-8")
    print(json.dumps(informe, indent=2, ensure_ascii=False))
    raise SystemExit(1 if faltan_carriers or faltan_airports else 0)


if __name__ == "__main__":
    main()
