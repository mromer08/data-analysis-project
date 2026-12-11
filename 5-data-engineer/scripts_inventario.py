"""Genera el manifiesto RAW de los CSV y lo contrasta con el inventario del Data Administrator.
Uso: python -I scripts_inventario.py [procesos]
Solo lectura sobre los originales; escribe en manifiestos/."""
from pathlib import Path
import csv
import json
import sys
import time

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / 'src'))
from bts_etl.inventario import (construir_manifiesto, validar_cobertura, escribir_manifiesto,
                                comparar_con_inventario_da)

RAW = BASE.parent / 'Descomprimidos'
INV_DA = BASE.parent / 'coordinacion' / 'extraido' / 'resultados_68_meses' / 'inventario_archivos.csv'

if __name__ == '__main__':
    procesos = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    t = time.time()
    m = construir_manifiesto(RAW, procesos)
    m['segundos'] = round(time.time() - t, 1)
    m['cobertura'] = validar_cobertura(m)
    escribir_manifiesto(m, BASE / 'manifiestos', 'manifiesto_raw_132')
    comp = comparar_con_inventario_da(m, INV_DA)
    with open(BASE / 'manifiestos' / 'verificacion_68_vs_inventario_DA.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(comp[0]))
        w.writeheader(); w.writerows(comp)
    resumen = {
        'archivos_csv': len(m['archivos']), 'archivos_no_csv': m['archivos_no_csv'],
        'bytes_total': sum(r['bytes'] for r in m['archivos']),
        'registros_estimados_total': sum(r['registros_estimados'] for r in m['archivos']),
        'cobertura': m['cobertura'], 'segundos': m['segundos'],
        'comparacion_DA': {
            'archivos_DA': len(comp),
            'sha256_coinciden': sum(r['sha256_coincide'] for r in comp),
            'bytes_coinciden': sum(r['bytes_da'] == r['bytes_de'] for r in comp),
            'registros_coinciden': sum(r['registros_coinciden'] for r in comp),
            'cabecera_coincide': sum(r['cabecera_sha256_coincide'] for r in comp),
            'registros_DA_total': sum(r['registros_da'] for r in comp),
            'discrepancias': [r for r in comp if not (r['sha256_coincide'] and r['registros_coinciden'])],
        },
    }
    (BASE / 'manifiestos' / 'resumen_manifiesto.json').write_text(json.dumps(resumen, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(resumen, ensure_ascii=False, indent=1))
