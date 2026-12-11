"""Verificación focalizada (solo lectura) de los 4 grupos de clave repetida comunicados por el Data Analyst
predictivo. Compara la clave con códigos (Origin/Dest, fase 1 y analista) y con AirportID (DA / pipeline).
No elimina ni modifica nada. Salida: resultados/evidencias/claves_focalizadas_2017_2018.{csv,json}"""
from collections import defaultdict
from pathlib import Path
import csv
import json
import sys

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / 'src'))
from bts_etl.esquema import COLUMNAS            # noqa: E402
from bts_etl.pipeline import huella_fila        # noqa: E402
from bts_etl.control import sha256_archivo      # noqa: E402

RAW = BASE.parent / 'Descomprimidos'
NOMBRE = 'On_Time_Reporting_Carrier_On_Time_Performance_(1987_present)_{}_{}.csv'
OBJETIVOS = [('2017-05-21', 'F9', '170', 'DEN', 'PHL'), ('2017-07-05', 'AS', '608', 'SEA', 'LAS'),
             ('2017-11-16', 'OO', '4529', 'MSP', 'DLH'), ('2018-06-21', 'YX', '3624', 'DEN', 'XNA')]
I = {c: i for i, c in enumerate(COLUMNAS)}

if __name__ == '__main__':
    man = {r['periodo']: r['sha256'] for r in
           json.loads((BASE / 'manifiestos' / 'manifiesto_raw_132.json').read_text(encoding='utf-8'))['archivos']}
    filas = []
    for fecha, aer, vuelo, o, d in OBJETIVOS:
        anio, mes = int(fecha[:4]), int(fecha[5:7])
        ruta = RAW / NOMBRE.format(anio, mes)
        periodo = anio * 100 + mes
        assert sha256_archivo(ruta) == man[periodo], f'SHA distinto del manifiesto: {ruta.name}'
        with open(ruta, newline='', encoding='utf-8-sig') as f:
            rd = csv.reader(f); next(rd)
            for n, r in enumerate(rd, 1):
                if (r[I['FlightDate']], r[I['Reporting_Airline']], r[I['Flight_Number_Reporting_Airline']],
                        r[I['Origin']], r[I['Dest']]) == (fecha, aer, vuelo, o, d):
                    filas.append({'periodo': periodo, 'registro_ordinal': n, 'huella_fila': huella_fila(r),
                                  **{c: r[I[c]] for c in COLUMNAS}})
    grupos = defaultdict(list); grupos_id = defaultdict(list)
    for f in filas:
        base = (f['FlightDate'], f['Reporting_Airline'], f['Flight_Number_Reporting_Airline'])
        grupos[base + (f['Origin'], f['Dest'], f['CRSDepTime'])].append(f)
        grupos_id[base + (f['OriginAirportID'], f['DestAirportID'], f['CRSDepTime'])].append(f)
    resumen = []
    for k, g in grupos.items():
        difieren = [c for c in COLUMNAS if len({x[c] for x in g}) > 1]
        kid = (g[0]['FlightDate'], g[0]['Reporting_Airline'], g[0]['Flight_Number_Reporting_Airline'],
               g[0]['OriginAirportID'], g[0]['DestAirportID'], g[0]['CRSDepTime'])
        resumen.append({'clave_codigos': '|'.join(k), 'filas_clave_codigos': len(g),
                        'clave_airport_id': '|'.join(kid), 'filas_clave_airport_id': len(grupos_id[kid]),
                        'referencias': [f"{x['periodo']}:{x['registro_ordinal']}" for x in g],
                        'huellas_distintas': len({x['huella_fila'] for x in g}),
                        'tipo': 'duplicado_exacto' if len({x['huella_fila'] for x in g}) == 1 else 'colision',
                        'columnas_que_difieren': difieren,
                        'valores_que_difieren': [{c: x[c] for c in difieren} for x in g]})
    salida = BASE / 'resultados' / 'evidencias'
    with open(salida / 'claves_focalizadas_2017_2018.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
    (salida / 'claves_focalizadas_2017_2018.json').write_text(json.dumps(resumen, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(resumen, ensure_ascii=False, indent=1))
