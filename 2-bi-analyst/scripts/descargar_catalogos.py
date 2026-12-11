"""Descarga los catálogos Get Lookup Table de BTS y la tabla Master Coordinate.

Uso: python scripts/descargar_catalogos.py [--out catalogos/raw]
Escribe cada CSV sin modificar y un manifiesto con URL, fecha, filas y SHA-256.
"""

import argparse
import hashlib
import html
import io
import json
import re
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime, timezone
from http.cookiejar import CookieJar
from pathlib import Path

BASE = "https://www.transtats.bts.gov/"
UA = {"User-Agent": "Mozilla/5.0 (catalog-download)"}

# BTS ofusca el nombre del catálogo; el parámetro debe usarse literal.
LOOKUPS = {
    "L_AIRPORT": "Y_NVecbeg",
    "L_AIRPORT_ID": "Y_NVecbeg_VQ",
    "L_AIRPORT_SEQ_ID": "Y_NVecbeg_fRd_VQ",
    "L_CITY_MARKET_ID": "Y_PVgl_ZNeXRg_VQ",
    "L_AIRLINE_ID": "Y_NVeYVaR_VQ",
    "L_UNIQUE_CARRIERS": "Y_haVdhR_PNeeVRef",
    "L_CARRIER_HISTORY": "Y_PNeeVRe_UVfgbel",
    "L_STATE_ABR_AVIATION": "Y_fgNgR_NOe_NiVNgVba",
    "L_STATE_FIPS": "Y_fgNgR_SVcf",
    "L_WORLD_AREA_CODES": "Y_jbeYQ_NeRN_PbQRf",
    "L_CANCELLATION": "Y_PNaPRYYNgVba",
    "L_DEPARRBLK": "Y_QRcNeeOYX",
    "L_DISTANCE_GROUP_250": "Y_QVfgNaPR_Tebhc_FID",
    "L_ONTIME_DELAY_GROUPS": "Y_bagVZR_QRYNl_Tebhcf",
    "L_DIVERSIONS": "Y_QViRefVbaf",
    "L_MONTHS": "Y_ZbagUf",
    "L_WEEKDAYS": "Y_jRRXQNlf",
    "L_QUARTERS": "Y_dhNegRef",
    "L_YESNO_RESP": "Y_lRfab_eRfc",
}

MASTER_URL = BASE + "DL_SelectFields.aspx?gnoyr_VQ=FLL&QO_fu146_anzr=N8vn6v10%20f722146%20gnoyr5"
MASTER_FIELDS = [
    "AIRPORT_SEQ_ID", "AIRPORT_ID", "AIRPORT", "DISPLAY_AIRPORT_NAME",
    "DISPLAY_AIRPORT_CITY_NAME_FULL", "AIRPORT_WAC", "AIRPORT_COUNTRY_NAME",
    "AIRPORT_COUNTRY_CODE_ISO", "AIRPORT_STATE_NAME", "AIRPORT_STATE_CODE",
    "AIRPORT_STATE_FIPS", "CITY_MARKET_ID", "DISPLAY_CITY_MARKET_NAME_FULL",
    "CITY_MARKET_WAC", "LATITUDE", "LONGITUDE", "UTC_LOCAL_TIME_VARIATION",
    "AIRPORT_START_DATE", "AIRPORT_THRU_DATE", "AIRPORT_IS_CLOSED", "AIRPORT_IS_LATEST",
]


def opener():
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))


def fetch(op, url, data=None):
    req = urllib.request.Request(url, data=data, headers=UA)
    with op.open(req, timeout=180) as r:
        return r.read()


def descargar_lookup(op, param):
    body = fetch(op, f"{BASE}Download_Lookup.asp?Y11x72={param}")
    if body.lstrip().startswith(b"<"):
        raise RuntimeError("BTS devolvió HTML en lugar de CSV")
    return body


def descargar_master(op):
    page = fetch(op, MASTER_URL).decode("utf-8", "replace")
    form = {}
    for name in ("__VIEWSTATE", "__VIEWSTATEGENERATOR", "__EVENTVALIDATION"):
        m = re.search(rf'id="{name}" value="([^"]*)"', page)
        if m:
            form[name] = html.unescape(m.group(1))
    form.update({"__EVENTTARGET": "", "__EVENTARGUMENT": "", "__LASTFOCUS": "",
                 "btnDownload": "Download"})
    for f in MASTER_FIELDS:
        form[f] = "on"
    body = fetch(op, MASTER_URL, urllib.parse.urlencode(form).encode())
    if body[:2] != b"PK":
        raise RuntimeError("Master Coordinate no devolvió un ZIP")
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        csv_name = next(n for n in z.namelist() if n.lower().endswith(".csv"))
        return z.read(csv_name)


def guardar(out, nombre, contenido, url, manifiesto):
    path = out / f"{nombre}.csv"
    path.write_bytes(contenido)
    manifiesto.append({
        "catalogo": nombre,
        "archivo": path.name,
        "url": url,
        "filas_datos": max(contenido.count(b"\n") - 1, 0),
        "bytes": len(contenido),
        "sha256": hashlib.sha256(contenido).hexdigest(),
    })
    print(f"{nombre:<24} {manifiesto[-1]['filas_datos']:>7} filas")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path(__file__).resolve().parents[1] / "catalogos" / "raw"))
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    op = opener()
    manifiesto, errores = [], []
    for nombre, param in LOOKUPS.items():
        try:
            guardar(out, nombre, descargar_lookup(op, param),
                    f"{BASE}Download_Lookup.asp?Y11x72={param}", manifiesto)
        except Exception as e:  # noqa: BLE001
            errores.append({"catalogo": nombre, "error": str(e)})
    try:
        guardar(out, "T_MASTER_CORD", descargar_master(op), MASTER_URL, manifiesto)
    except Exception as e:  # noqa: BLE001
        errores.append({"catalogo": "T_MASTER_CORD", "error": str(e)})

    (out / "manifiesto_catalogos.json").write_text(json.dumps({
        "fecha_descarga_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "fuente": "BTS TranStats",
        "archivos": manifiesto,
        "errores": errores,
    }, indent=2, ensure_ascii=False), encoding="utf-8")
    for e in errores:
        print(f"ERROR {e['catalogo']}: {e['error']}")
    raise SystemExit(1 if errores else 0)


if __name__ == "__main__":
    main()
