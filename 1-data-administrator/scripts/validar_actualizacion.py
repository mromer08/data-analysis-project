#!/usr/bin/env python3
"""Se verifican la evaluación ampliada y sus evidencias de comparación."""

import argparse
from datetime import datetime,timezone
import json
from pathlib import Path
import re

from diagnostico import sha_file,write_json
from verificar_entrega import verify


def validate(before,after,docs):
    result=verify(after,docs)
    manifest=json.loads((docs/'manifiesto_documental.json').read_text())
    supplement=json.loads((after/'manifiesto_hallazgos.json').read_text())
    comparison=json.loads((after/'manifiesto_comparacion.json').read_text())
    expected={
        after/'manifiesto_hallazgos.json':manifest['suplemento_hallazgos_sha256'],
        after/'manifiesto_comparacion.json':manifest['comparacion_sha256'],
        after/'incidencias_medidas_negativas.csv':supplement['evidencia_sha256'],
        docs/'07_hallazgos_especificos.md':supplement['documento_sha256'],
        docs/'08_comparacion_evaluaciones.md':comparison['documento_sha256'],
        after/'manifiesto_ejecucion.json':supplement['manifiesto_diagnostico_sha256'],
        before/'resumen.json':comparison['resumen_anterior_sha256'],
        after/'resumen.json':comparison['resumen_actual_sha256'],
        before/'manifiesto_ejecucion.json':comparison['manifiesto_anterior_sha256'],
    }
    for path,checksum in expected.items():
        if sha_file(path)!=checksum:
            raise ValueError(f'La evidencia adicional difiere: {path.name}')
    if sha_file(after/'manifiesto_ejecucion.json')!=comparison['manifiesto_actual_sha256']:
        raise ValueError('La comparación corresponde a otra ejecución.')
    for name,checksum in comparison['archivos'].items():
        if sha_file(after/name)!=checksum:
            raise ValueError(f'La comparación tabular difiere: {name}')
    for name,checksum in manifest['generadores_adicionales'].items():
        if sha_file(Path(__file__).parent/name)!=checksum:
            raise ValueError(f'El generador adicional difiere: {name}')
    if sha_file(Path(__file__).parent/'localizar_incidencias.py')!=supplement['codigo_sha256']:
        raise ValueError('El código de localización de incidencias difiere.')
    if sha_file(Path(__file__).parent/'comparar_evaluaciones.py')!=comparison['codigo_sha256']:
        raise ValueError('El código de comparación difiere.')
    for path in docs.glob('*.md'):
        text=path.read_text()
        if re.search(r'\b(nosotros|nuestros|nuestra)\b',text,re.I):
            raise ValueError(f'La redacción requiere revisión: {path.name}')
        columns=None
        for number,line in enumerate(text.splitlines(),1):
            if line.startswith('|'):
                count=len(re.split(r'(?<!\\)\|',line))-2
                if columns is not None and columns!=count:
                    raise ValueError(f'Tabla con columnas inconsistentes: {path.name}:{number}')
                columns=count
            else:
                columns=None
    result.update(fecha_verificacion_utc=datetime.now(timezone.utc).isoformat(),
                  integridad_comparacion=True,integridad_suplemento=True,
                  archivos_comunes=comparison['archivos_comunes'],
                  archivos_comunes_sin_cambios=comparison['archivos_comunes_sin_cambios'],
                  codigo_verificacion_sha256=sha_file(__file__))
    write_json(after.parent/'validacion_entrega.json',result)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--before-dir',type=Path,default=Path('data_administrator/resultados'))
    p.add_argument('--after-dir',type=Path,required=True)
    p.add_argument('--docs-dir',type=Path,required=True)
    args=p.parse_args()
    print(json.dumps(validate(args.before_dir,args.after_dir,args.docs_dir),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
