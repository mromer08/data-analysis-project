#!/usr/bin/env python3
"""Se localizan las medidas negativas detectadas y se conserva su evidencia."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

from catalogo import MEASURES, SIGNED, KEY_FIELDS
from diagnostico import canonical, finite, sha_file, write_csv, write_json


def locate(results, docs):
    with (results/'inventario_archivos.csv').open(newline='') as f:
        inventory={r['id_archivo']:r for r in csv.DictReader(f)}
    targets={}
    expected=0
    with (results/'controles_calidad.csv').open(newline='') as f:
        for row in csv.DictReader(f):
            if row['regla']=='Q14' and int(row['incumplimientos']):
                targets.setdefault(row['id_archivo'],set()).add(row['columna'])
                expected+=int(row['incumplimientos'])
    evidence=[]
    for file_id,fields in sorted(targets.items()):
        source=inventory[file_id]
        path=Path(source['ruta'])
        if sha_file(path)!=source['sha256']:
            raise ValueError('La fuente difiere de la versión evaluada.')
        with path.open(newline='',encoding='utf-8-sig') as f:
            reader=csv.reader(f,strict=True)
            header=next(reader)
            positions={n:i for i,n in enumerate(header)}
            for number,row in enumerate(reader,1):
                if len(row)!=len(header):
                    continue
                for field in sorted(fields):
                    value=finite(row[positions[field]])
                    if value is not None and value<0:
                        item=dict(id_archivo=file_id, registro_csv=number,
                                  referencia_estable=f'sha256:{source["sha256"]}:{number}',
                                  huella_fila_sha256=hashlib.sha256(canonical(row).encode()).hexdigest(),
                                  columna=field,valor_original=row[positions[field]],
                                  Cancelled=row[positions['Cancelled']],Diverted=row[positions['Diverted']])
                        item.update({k:row[positions[k]] for k in KEY_FIELDS})
                        evidence.append(item)
    if len(evidence)!=expected:
        raise ValueError('Las incidencias localizadas no coinciden con el diagnóstico.')
    csv_path=results/'incidencias_medidas_negativas.csv'
    write_csv(csv_path,evidence,['id_archivo','registro_csv','referencia_estable','huella_fila_sha256',
                              'columna','valor_original','Cancelled','Diverted',*KEY_FIELDS])
    import os
    relative=Path(os.path.relpath(results.resolve(),docs.resolve())).as_posix()
    lines=['| Referencia | Campo | Valor original | Fecha | Aerolínea / vuelo | Cancelado | Desviado |',
           '| --- | --- | --- | --- | --- | --- | --- |']
    for r in evidence:
        lines.append(f'| {r["id_archivo"]}:{r["registro_csv"]} | `{r["columna"]}` | {r["valor_original"]} | '
                     f'{r["FlightDate"]} | {r["Reporting_Airline"]} / {r["Flight_Number_Reporting_Airline"]} | '
                     f'{r["Cancelled"]} | {r["Diverted"]} |')
    report='''# Hallazgos específicos y evidencia de revisión

## Duraciones negativas

El control Q14 identificó valores negativos en campos que representan duraciones. A diferencia de `DepDelay` o `ArrDelay`, cuyo signo negativo representa anticipación, una duración negativa requiere revisión específica. Su detección no determina por sí sola el origen del problema ni autoriza una corrección.

'''+ '\n'.join(lines)+f'''

Se localizaron **{len(evidence)} celdas observadas** y se conservaron sus valores originales. El archivo [incidencias_medidas_negativas.csv]({relative}/incidencias_medidas_negativas.csv) contiene la clave candidata, referencia estable de fuente y huella de la fila. El número posterior al alias de archivo corresponde al ordinal CSV después de la cabecera.

La lectura de localización se restringió a los archivos con incumplimientos en Q14. Los hashes de estos archivos se contrastaron con el inventario de la evaluación. El conteo de casos recuperados coincide con el conteo del control. No se imputaron ni excluyeron los registros.

## Interpretación de otros resultados

La ausencia de duplicados y colisiones de la clave candidata describe únicamente los archivos evaluados. Las verificaciones deberán repetirse al incorporar otros meses. La columna adicional sin nombre está vacía en toda la entrega; esta observación no implica su eliminación automática de los originales.

La falta de demoras de llegada y duración real en cancelaciones o desvíos se interpreta según el estado operacional. No se infiere un error a partir de porcentajes de ausencia globales. Los extremos identificados por IQR permanecen como señales de exploración; no se adoptan como límites de exclusión.

Los valores negativos señalados quedan pendientes de revisión con el equipo antes de adoptar cualquier tratamiento. La entrega conserva el diagnóstico, la evidencia y la trazabilidad necesarios para discutir su resolución.
'''
    document=docs/'07_hallazgos_especificos.md'
    document.write_text(report,encoding='utf-8')
    supplement=results/'manifiesto_hallazgos.json'
    write_json(supplement,dict(
        manifiesto_diagnostico_sha256=sha_file(results/'manifiesto_ejecucion.json'),
        codigo_sha256=sha_file(__file__),casos=len(evidence),
        evidencia_sha256=sha_file(csv_path),documento_sha256=sha_file(document)))
    doc_manifest_path=docs/'manifiesto_documental.json'
    doc_manifest=json.loads(doc_manifest_path.read_text())
    doc_manifest['documentos'][document.name]=sha_file(document)
    doc_manifest['suplemento_hallazgos_sha256']=sha_file(supplement)
    write_json(doc_manifest_path,doc_manifest)
    print(json.dumps(dict(casos=len(evidence),evidencia=str(csv_path),documento=str(document)),ensure_ascii=False))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--results-dir',type=Path,default=Path('data_administrator/resultados'))
    p.add_argument('--docs-dir',type=Path,default=Path('data_administrator/docs'))
    args=p.parse_args()
    locate(args.results_dir,args.docs_dir)


if __name__=='__main__':
    main()
