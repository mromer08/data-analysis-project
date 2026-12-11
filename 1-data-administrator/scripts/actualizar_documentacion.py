#!/usr/bin/env python3
"""Se documenta una evaluación ampliada y su contraste con la entrega anterior."""

import argparse
import json
from pathlib import Path

from diagnostico import sha_file,write_json
from generar_documentacion import make_documents
from localizar_incidencias import locate
from comparar_evaluaciones import build_report,read_csv


def update(before,after,docs,workers=4):
    make_documents(after,docs)
    locate(after,docs)
    # La redacción debe describir resultados, incluso si aparecen coincidencias nuevas.
    path=docs/'07_hallazgos_especificos.md'
    text=path.read_text().replace(
        'La ausencia de duplicados y colisiones de la clave candidata describe únicamente los archivos evaluados.',
        'Los resultados de duplicados y colisiones de la clave candidata describen únicamente los archivos evaluados.')
    path.write_text(text,encoding='utf-8')
    coverage=read_csv(after/'cobertura_mensual.csv')
    year_counts={}
    for r in coverage:
        if r['estado']=='observado':
            year_counts[r['anio']]=year_counts.get(r['anio'],0)+1
    full=', '.join(y for y,n in sorted(year_counts.items()) if n==12) or 'ninguno'
    path=docs/'01_alcance_objetivos.md'
    text=path.read_text()
    text+=f'\n## Cobertura disponible para comparaciones temporales\n\nLos años con doce meses observados en esta ejecución son {full}. La exploración de variaciones entre meses puede realizarse en esos años con sus límites explícitos. Los años incompletos no se presentan como series anuales completas. El contraste con la entrega anterior se desarrolla en [la comparación de evaluaciones](08_comparacion_evaluaciones.md).\n'
    path.write_text(text,encoding='utf-8')
    path=docs/'05_metodologia_reproduccion.md'
    text=path.read_text()
    text+=f'''\n## Ejecución ampliada y contraste\n
La lectura se distribuyó entre {workers} procesos por archivo mediante `diagnostico_paralelo.py`. Este programa reutiliza las mismas funciones de perfilado y controles de la ejecución secuencial. Los índices parciales se incorporan a un índice global antes de comprobar duplicados y colisiones; no se presupone que distintos archivos sean disjuntos. El linaje se reúne en el orden de los archivos inventariados. Los índices auxiliares se eliminan al finalizar.

Las pruebas controladas comparan ambas modalidades, incluidos duplicados entre archivos y la igualdad del índice de linaje. La documentación de esta actualización se genera mediante `actualizar_documentacion.py`, que también emite las diferencias por archivo, columna, contexto, control y año. Las decisiones de indicadores y depuración no se modifican por la ejecución del contraste.

La reproducción de una evaluación ampliada se realiza desde la raíz del proyecto con una nueva carpeta vacía:

```sh
.venv/bin/python -B data_administrator/scripts/diagnostico_paralelo.py --data-dir data --output-dir data_administrator/ejecuciones/otra_evaluacion/resultados --workers {workers}
.venv/bin/python -B data_administrator/scripts/actualizar_documentacion.py --before-dir data_administrator/resultados --after-dir data_administrator/ejecuciones/otra_evaluacion/resultados --docs-dir data_administrator/ejecuciones/otra_evaluacion/docs --workers {workers}
.venv/bin/python -B data_administrator/scripts/validar_actualizacion.py --before-dir data_administrator/resultados --after-dir data_administrator/ejecuciones/otra_evaluacion/resultados --docs-dir data_administrator/ejecuciones/otra_evaluacion/docs
```
'''
    path.write_text(text,encoding='utf-8')
    supplement_path=after/'manifiesto_hallazgos.json'
    supplement=json.loads(supplement_path.read_text())
    supplement['documento_sha256']=sha_file(docs/'07_hallazgos_especificos.md')
    supplement['ajuste_documental_sha256']=sha_file(__file__)
    write_json(supplement_path,supplement)
    result=build_report(before,after,docs)
    manifest_path=docs/'manifiesto_documental.json'
    manifest=json.loads(manifest_path.read_text())
    manifest['documentos']={p.name:sha_file(p) for p in sorted(docs.glob('*.md'))}
    manifest['suplemento_hallazgos_sha256']=sha_file(supplement_path)
    manifest['generadores_adicionales']={p:sha_file(Path(__file__).parent/p)
                                       for p in ('actualizar_documentacion.py','comparar_evaluaciones.py')}
    write_json(manifest_path,manifest)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--before-dir',type=Path,default=Path('data_administrator/resultados'))
    p.add_argument('--after-dir',type=Path,required=True)
    p.add_argument('--docs-dir',type=Path,required=True)
    p.add_argument('--workers',type=int,default=4)
    args=p.parse_args()
    update(args.before_dir,args.after_dir,args.docs_dir,args.workers)


if __name__=='__main__':
    main()
