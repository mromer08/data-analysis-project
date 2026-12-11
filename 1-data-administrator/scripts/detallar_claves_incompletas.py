#!/usr/bin/env python3
"""Se localizan las claves incompletas sin imputar sus componentes."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

from catalogo import KEY_FIELDS
from diagnostico import canonical,is_empty,sha_file,write_csv,write_json
from generar_documentacion import table


def detail(results,docs):
    with (results/'inventario_archivos.csv').open() as f:
        inventory={r['id_archivo']:r for r in csv.DictReader(f)}
    with (results/'controles_calidad.csv').open() as f:
        targets={r['id_archivo']:int(r['incumplimientos']) for r in csv.DictReader(f)
                 if r['regla']=='Q10' and int(r['incumplimientos'])}
    records=[]
    for file_id,expected in sorted(targets.items()):
        source=inventory[file_id]
        path=Path(source['ruta'])
        if sha_file(path)!=source['sha256']:
            raise ValueError('La fuente cambió después de su evaluación.')
        found=0
        with path.open(newline='',encoding='utf-8-sig') as f:
            reader=csv.reader(f,strict=True)
            header=next(reader)
            positions={n:i for i,n in enumerate(header)}
            for number,row in enumerate(reader,1):
                if len(row)!=len(header):
                    continue
                missing=[n for n in KEY_FIELDS if is_empty(row[positions[n]])]
                if missing:
                    found+=1
                    item=dict(id_archivo=file_id,registro_csv=number,
                              referencia_estable=f'sha256:{source["sha256"]}:{number}',
                              huella_fila_sha256=hashlib.sha256(canonical(row).encode()).hexdigest(),
                              campos_ausentes=canonical(missing))
                    item.update({n:row[positions[n]] for n in (*KEY_FIELDS,'Cancelled','Diverted','ArrDelay','DepDelay')})
                    records.append(item)
        if found!=expected:
            raise ValueError('La localización no coincide con el conteo de Q10.')
    evidence=results/'incidencias_clave_incompleta.csv'
    write_csv(evidence,records,['id_archivo','registro_csv','referencia_estable','huella_fila_sha256',
              'campos_ausentes',*KEY_FIELDS,'Cancelled','Diverted','ArrDelay','DepDelay'])
    cases=table(['Referencia','Fecha','Aerolínea / vuelo','Campos ausentes','Cancelled','Diverted'],[
        (f"{r['id_archivo']}:{r['registro_csv']}",r['FlightDate'],
         f"{r['Reporting_Airline']} / {r['Flight_Number_Reporting_Airline']}",
         ', '.join(json.loads(r['campos_ausentes'])),r['Cancelled'],r['Diverted']) for r in records])
    text=f'''# Revisión de identificación de los registros

La evaluación ampliada detectó **{len(records)} registros con clave candidata incompleta**. Estos registros tienen estructura CSV válida, pero carecen de al menos uno de los componentes de la identificación propuesta.

{cases}

La evidencia se conserva en [incidencias_clave_incompleta.csv](../resultados/incidencias_clave_incompleta.csv), junto con la referencia estable de procedencia y la huella de cada fila. La localización concilia con el control Q10 y contrasta los hashes de los archivos afectados con el inventario de la evaluación.

La ausencia de una hora programada no se interpreta como `0000`. Tampoco se reconstruye automáticamente a partir de una hora real y una demora. El registro conserva sus valores y no se excluye del conjunto original.

La ausencia de colisiones entre claves completas no demuestra que la clave esté completa en toda la entrega. Los registros incompletos no participan en la agrupación de claves completas; su seguimiento requiere la referencia de fuente y ordinal CSV. La evaluación de duplicados exactos se realiza por separado sobre las filas interpretadas.

La revisión individual y cualquier tratamiento quedan pendientes de una definición explícita con el equipo. La comparación de cobertura, controles y distribuciones se presenta en [el informe comparativo](08_comparacion_evaluaciones.md).
'''
    import os
    relative=Path(os.path.relpath(results.resolve(),docs.resolve())).as_posix()
    doc=docs/'09_revision_identificacion.md'
    doc.write_text(text.replace('../resultados/',relative+'/'),encoding='utf-8')
    metadata=dict(casos=len(records),codigo_sha256=sha_file(__file__),
                  controles_sha256=sha_file(results/'controles_calidad.csv'),
                  manifiesto_ejecucion_sha256=sha_file(results/'manifiesto_ejecucion.json'),
                  evidencia_sha256=sha_file(evidence),documento_sha256=sha_file(doc))
    write_json(results/'manifiesto_identificacion.json',metadata)
    manifest_path=docs/'manifiesto_documental.json'
    manifest=json.loads(manifest_path.read_text())
    manifest['documentos'][doc.name]=sha_file(doc)
    manifest['identificacion_sha256']=sha_file(results/'manifiesto_identificacion.json')
    write_json(manifest_path,manifest)
    print(json.dumps(metadata,ensure_ascii=False))
    return records


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--results-dir',type=Path,required=True)
    p.add_argument('--docs-dir',type=Path,required=True)
    args=p.parse_args()
    detail(args.results_dir,args.docs_dir)


if __name__=='__main__':
    main()
