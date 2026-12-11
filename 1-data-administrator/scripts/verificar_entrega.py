#!/usr/bin/env python3
"""Se verifica la integridad de fuentes, resultados y documentos de la entrega."""

import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(4*1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()


def rows(path):
    with Path(path).open(newline='',encoding='utf-8') as f:
        return list(csv.DictReader(f))


def verify(results,docs,verify_trace=True):
    issues=[]
    manifest=json.loads((results/'manifiesto_ejecucion.json').read_text())
    summary=json.loads((results/'resumen.json').read_text())
    inventory=rows(results/'inventario_archivos.csv')
    state=json.loads((results/'estado_ejecucion.json').read_text())
    if state['estado']!='completada':
        issues.append('La ejecución no figura como completada.')
    for item in inventory:
        path=Path(item['ruta'])
        if not path.exists() or sha(path)!=item['sha256']:
            issues.append(f'Fuente ausente o modificada: {item["id_archivo"]}')
    for name,expected in manifest['artefactos'].items():
        path=results/name
        if not path.exists() or sha(path)!=expected['sha256']:
            issues.append(f'Artefacto ausente o modificado: {name}')
    for name,expected in manifest['codigo_sha256'].items():
        path=Path(__file__).parent/name
        if not path.exists() or sha(path)!=expected:
            issues.append(f'Versión de código distinta: {name}')
    source_readme=Path(manifest['argumentos']['data_dir'])/'readme.html'
    if not source_readme.exists() or sha(source_readme)!=manifest['readme_sha256']:
        issues.append('La documentación de fuente difiere de la versión evaluada.')
    doc_manifest=json.loads((docs/'manifiesto_documental.json').read_text())
    if sha(results/'manifiesto_ejecucion.json')!=doc_manifest['manifiesto_diagnostico_sha256']:
        issues.append('El manifiesto documental no corresponde a la ejecución.')
    if sha(Path(__file__).parent/'generar_documentacion.py')!=doc_manifest['generador_sha256']:
        issues.append('La versión del generador documental difiere.')
    for name,expected in doc_manifest['documentos'].items():
        path=docs/name
        if not path.exists() or sha(path)!=expected:
            issues.append(f'Documento ausente o modificado: {name}')
    if sum(int(r['filas_csv']) for r in inventory)!=summary['filas']:
        issues.append('Los conteos del inventario y resumen no coinciden.')
    coverage=rows(results/'cobertura_mensual.csv')
    if len(coverage)!=summary['periodos_esperados']:
        issues.append('La cobertura no contiene todos los períodos esperados.')
    if len({(r['anio'],r['mes']) for r in coverage})!=len(coverage):
        issues.append('La cobertura repite períodos.')
    if sum(int(r['registros_fecha_valida']) for r in coverage)>summary['filas_estructura_valida']:
        issues.append('La cobertura excede las filas válidas.')
    dictionary=rows(results/'diccionario_datos.csv')
    if len(dictionary)!=summary['campos_documentados'] or len({r['columna'] for r in dictionary})!=len(dictionary):
        issues.append('El diccionario presenta campos faltantes o repetidos.')
    for r in rows(results/'perfil_columnas.csv'):
        if int(r['vacios'])+int(r['solo_espacios'])+int(r['presentes'])!=int(r['filas']):
            issues.append(f'Perfil sin reconciliar: {r["columna"]}')
    for r in rows(results/'ausencias_por_contexto.csv'):
        if int(r['ausentes'])+int(r['presentes'])!=int(r['filas_contexto']):
            issues.append(f'Contexto sin reconciliar: {r["id_archivo"]}/{r["columna"]}')
    if verify_trace:
        from collections import Counter
        traced=Counter()
        with gzip.open(results/'linaje_registros.csv.gz','rt',newline='',encoding='utf-8') as f:
            for r in csv.DictReader(f):
                traced[r['id_archivo']]+=1
                if int(r['registro_csv'])!=traced[r['id_archivo']]:
                    raise ValueError('El índice de procedencia no conserva ordinales consecutivos.')
        if dict(traced)!={r['id_archivo']:int(r['filas_csv']) for r in inventory}:
            issues.append('El índice de procedencia no reconcilia por archivo.')
    for path in sorted(docs.glob('*.md')):
        content=path.read_text()
        if content.count('```')%2:
            issues.append(f'Bloque de código sin cerrar: {path.name}')
        for match in re.findall(r'\]\((<[^>]+>|[^)]+)\)',content):
            target=match.strip('<>').split('#')[0]
            if not target.startswith(('http:','https:')) and not (path.parent/target).exists():
                issues.append(f'Enlace ausente en {path.name}: {target}')
    if issues:
        raise ValueError('\n'.join(issues))
    return dict(estado='verificada',archivos=summary['archivos'],registros=summary['filas'],
                campos=summary['campos_documentados'],fuentes_conservadas=True,
                integridad_artefactos=True,integridad_documentos=True,linaje_completo=verify_trace)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--results-dir',type=Path,default=Path('data_administrator/resultados'))
    p.add_argument('--docs-dir',type=Path,default=Path('data_administrator/docs'))
    args=p.parse_args()
    print(json.dumps(verify(args.results_dir,args.docs_dir),ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
