#!/usr/bin/env python3
"""Se contrastan dos diagnósticos completos sin modificar sus resultados base."""

import argparse
from collections import defaultdict
import csv
from datetime import datetime
import json
import os
from pathlib import Path
from zoneinfo import ZoneInfo

from diagnostico import sha_file, write_csv, write_json
from generar_documentacion import table, integer


def read_csv(path):
    with Path(path).open(newline='',encoding='utf-8') as f:
        return list(csv.DictReader(f))


def ratio(a,b):
    return 100*a/b if b else None


def percentage(value):
    return 'no calculable' if value is None else f'{value:.6f}%'


def contexts(rows):
    result=defaultdict(lambda:[0,0])
    for r in rows:
        item=result[(r['contexto'],r['columna'])]
        item[0]+=int(r['ausentes'])
        item[1]+=int(r['filas_contexto'])
    return result


def controls(rows):
    result=defaultdict(lambda:[0,0])
    for r in rows:
        item=result[(r['regla'],r['columna'])]
        item[0]+=int(r['evaluados'])
        item[1]+=int(r['incumplimientos'])
    return result


def by_source(rows,inventory,keys,values):
    names={r['id_archivo']:r['archivo'] for r in inventory}
    result=defaultdict(dict)
    for r in rows:
        result[names[r['id_archivo']]][tuple(r[k] for k in keys)]=tuple(r[v] for v in values)
    return result


def compare(before,after,docs):
    for folder in (before,after):
        if json.loads((folder/'estado_ejecucion.json').read_text())['estado']!='completada':
            raise ValueError('Ambas evaluaciones deben estar completas.')
    a=json.loads((before/'resumen.json').read_text())
    b=json.loads((after/'resumen.json').read_text())
    ia,ib=read_csv(before/'inventario_archivos.csv'),read_csv(after/'inventario_archivos.csv')
    pa,pb=read_csv(before/'perfil_columnas.csv'),read_csv(after/'perfil_columnas.csv')
    ca,cb=read_csv(before/'controles_calidad.csv'),read_csv(after/'controles_calidad.csv')
    coa,cob=read_csv(before/'cobertura_mensual.csv'),read_csv(after/'cobertura_mensual.csv')
    count_keys=('archivos','filas','filas_estructura_valida','filas_estructura_invalida',
                'bytes_fuente','campos_documentados','periodos_observados','periodos_sin_registros')
    summary=[dict(medida=k,anterior=a[k],actual=b[k],diferencia=b[k]-a[k],unidad='conteo') for k in count_keys]
    for key in ('grupos_duplicados_exactos','duplicados_exactos_excedentes','grupos_clave_repetida','registros_en_clave_repetida'):
        summary.append(dict(medida=key,anterior=a['duplicados'][key],actual=b['duplicados'][key],
                            diferencia=b['duplicados'][key]-a['duplicados'][key],unidad='conteo'))
    for state in sorted(set(a['estados'])|set(b['estados'])):
        x=ratio(a['estados'].get(state,0),a['filas_estructura_valida'])
        y=ratio(b['estados'].get(state,0),b['filas_estructura_valida'])
        summary.append(dict(medida=f'proporcion_contexto_{state}',anterior=x,actual=y,
                            diferencia=y-x if x is not None and y is not None else '',unidad='puntos_porcentuales'))
    write_csv(after/'comparacion_resumen.csv',summary)
    profile_a,profile_b={r['columna']:r for r in pa},{r['columna']:r for r in pb}
    profile_rows=[]
    for name in sorted(set(profile_a)|set(profile_b)):
        x,y=profile_a.get(name,{}),profile_b.get(name,{})
        fields=('filas','vacios','solo_espacios','presentes','porcentaje_ausencia',
                'distintos_presentes','tipo_observado','minimo','q1','mediana','q3','maximo',
                'media','desviacion_poblacional','extremos_iqr_1_5','negativos')
        item={'columna':name}
        for key in fields:
            item[key+'_anterior']=x.get(key,'')
            item[key+'_actual']=y.get(key,'')
        x_missing=x.get('porcentaje_ausencia','')
        y_missing=y.get('porcentaje_ausencia','')
        item['diferencia_ausencia_pp']=float(y_missing)-float(x_missing) if x_missing and y_missing else ''
        profile_rows.append(item)
    write_csv(after/'comparacion_perfil_columnas.csv',profile_rows)
    changes=[]
    rules_a,rules_b=controls(ca),controls(cb)
    for key in sorted(rules_a.keys()|rules_b.keys()):
        tested_a,failed_a=rules_a.get(key,(0,0))
        tested_b,failed_b=rules_b.get(key,(0,0))
        changes.append(dict(regla=key[0],columna=key[1],evaluados_anterior=tested_a,
                            evaluados_actual=tested_b,incumplimientos_anterior=failed_a,
                            incumplimientos_actual=failed_b,diferencia=failed_b-failed_a,
                            porcentaje_anterior=ratio(failed_a,tested_a),porcentaje_actual=ratio(failed_b,tested_b)))
    write_csv(after/'comparacion_controles.csv',changes)
    ctx_a=contexts(read_csv(before/'ausencias_por_contexto.csv'))
    ctx_b=contexts(read_csv(after/'ausencias_por_contexto.csv'))
    ctx_rows=[]
    for key in sorted(ctx_a.keys()|ctx_b.keys()):
        x,nx=ctx_a.get(key,(0,0));y,ny=ctx_b.get(key,(0,0))
        px,py=ratio(x,nx),ratio(y,ny)
        ctx_rows.append(dict(contexto=key[0],columna=key[1],ausentes_anterior=x,
                            ausentes_actual=y,poblacion_anterior=nx,poblacion_actual=ny,
                            porcentaje_anterior=px,porcentaje_actual=py,
                            diferencia_pp=py-px if px is not None and py is not None else ''))
    write_csv(after/'comparacion_ausencias_contexto.csv',ctx_rows)
    profiles_a=read_csv(before/'perfil_por_archivo.csv')
    profiles_b=read_csv(after/'perfil_por_archivo.csv')
    profile_fields=[k for k in profiles_a[0] if k not in ('id_archivo','columna')]
    per_file_a=by_source(profiles_a,ia,['columna'],profile_fields)
    per_file_b=by_source(profiles_b,ib,['columna'],profile_fields)
    checked_a=by_source(ca,ia,['regla','columna'],['evaluados','incumplimientos'])
    checked_b=by_source(cb,ib,['regla','columna'],['evaluados','incumplimientos'])
    files_a,files_b={r['archivo']:r for r in ia},{r['archivo']:r for r in ib}
    common=[]
    for name in sorted(files_a.keys()&files_b.keys()):
        x,y=files_a[name],files_b[name]
        common.append(dict(archivo=name,id_anterior=x['id_archivo'],id_actual=y['id_archivo'],
                           sha256_igual=x['sha256']==y['sha256'],filas_anterior=x['filas_csv'],filas_actual=y['filas_csv'],
                           cabecera_igual=x['cabecera_sha256']==y['cabecera_sha256'],
                           perfiles_iguales=per_file_a[name]==per_file_b[name],
                           controles_iguales=checked_a[name]==checked_b[name]))
    write_csv(after/'comparacion_archivos_comunes.csv',common)
    years=[]
    for year in sorted({int(r['anio']) for r in coa+cob}):
        months_a=sorted(int(r['mes']) for r in coa if int(r['anio'])==year and r['estado']=='observado')
        months_b=sorted(int(r['mes']) for r in cob if int(r['anio'])==year and r['estado']=='observado')
        years.append(dict(anio=year,meses_anterior=len(months_a),meses_actual=len(months_b),
                          lista_anterior=','.join(map(str,months_a)),lista_actual=','.join(map(str,months_b)),
                          anio_completo=len(months_b)==12))
    write_csv(after/'comparacion_cobertura_anual.csv',years)
    unchanged=all(r['sha256_igual'] and r['perfiles_iguales'] and r['controles_iguales'] and r['cabecera_igual'] for r in common)
    technical_changes=[r for r in changes if r['diferencia']!=0]
    absences=sorted((r for r in profile_rows if r['diferencia_ausencia_pp']!=''),
                    key=lambda r:(-abs(r['diferencia_ausencia_pp']),r['columna']))[:12]
    metadata=dict(archivos_comunes=len(common),archivos_comunes_sin_cambios=unchanged,
                  archivos_anterior_no_presentes=sorted(files_a.keys()-files_b.keys()),
                  archivos_agregados=len(files_b.keys()-files_a.keys()),
                  registros_agregados=b['filas']-a['filas'],
                  controles_con_cambio_incumplimientos=technical_changes,
                  anios_completos=[r['anio'] for r in years if r['anio_completo']])
    return a,b,summary,changes,ctx_rows,common,years,absences,metadata


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--before-dir',type=Path,default=Path('data_administrator/resultados'))
    p.add_argument('--after-dir',type=Path,required=True)
    p.add_argument('--docs-dir',type=Path,required=True)
    args=p.parse_args()
    build_report(args.before_dir,args.after_dir,args.docs_dir)


def build_report(before,after,docs):
    a,b,summary,changes,ctx_rows,common,years,absences,metadata=compare(before,after,docs)
    docs.mkdir(parents=True,exist_ok=True)
    rel=Path(os.path.relpath(after.resolve(),docs.resolve())).as_posix()
    previous=Path(os.path.relpath(before.resolve(),docs.resolve())).as_posix()
    count_table=table(['Medida','Evaluación anterior','Evaluación ampliada','Diferencia'],[
        ('Archivos',integer(a['archivos']),integer(b['archivos']),integer(b['archivos']-a['archivos'])),
        ('Registros CSV',integer(a['filas']),integer(b['filas']),integer(b['filas']-a['filas'])),
        ('Períodos observados',a['periodos_observados'],b['periodos_observados'],b['periodos_observados']-a['periodos_observados']),
        ('Períodos sin registros locales',a['periodos_sin_registros'],b['periodos_sin_registros'],b['periodos_sin_registros']-a['periodos_sin_registros']),
        ('Campos documentados',a['campos_documentados'],b['campos_documentados'],b['campos_documentados']-a['campos_documentados']),
        ('Registros de estructura inválida',integer(a['filas_estructura_invalida']),integer(b['filas_estructura_invalida']),integer(b['filas_estructura_invalida']-a['filas_estructura_invalida'])),
        ('Grupos de duplicados exactos',a['duplicados']['grupos_duplicados_exactos'],b['duplicados']['grupos_duplicados_exactos'],b['duplicados']['grupos_duplicados_exactos']-a['duplicados']['grupos_duplicados_exactos']),
        ('Grupos de clave candidata repetida',a['duplicados']['grupos_clave_repetida'],b['duplicados']['grupos_clave_repetida'],b['duplicados']['grupos_clave_repetida']-a['duplicados']['grupos_clave_repetida'])])
    year_table=table(['Año','Meses anteriores','Meses actuales','Meses actuales identificados','Cobertura anual completa'],[
        (r['anio'],r['meses_anterior'],r['meses_actual'],r['lista_actual'],'sí' if r['anio_completo'] else 'no') for r in years])
    aggregates=[]
    for code in sorted(a['controles'].keys()|b['controles'].keys()):
        x=a['controles'].get(code,{'evaluados':0,'incumplimientos':0})
        y=b['controles'].get(code,{'evaluados':0,'incumplimientos':0})
        aggregates.append((code,integer(x['incumplimientos']),integer(y['incumplimientos']),
                           integer(y['evaluados']),percentage(ratio(y['incumplimientos'],y['evaluados']))))
    control_table=table(['Control','Incumplimientos anteriores','Incumplimientos actuales','Evaluaciones actuales','% actual'],aggregates)
    new_failures=[r for r in changes if r['incumplimientos_actual']]
    failure_table=table(['Control','Campo o alcance','Antes','Ahora','Diferencia'],[
        (r['regla'],r['columna'] or 'registro',integer(r['incumplimientos_anterior']),
         integer(r['incumplimientos_actual']),r['diferencia']) for r in new_failures])
    profile_table=table(['Campo','Ausencia anterior','Ausencia actual','Cambio en puntos porcentuales'],[
        (r['columna'],percentage(float(r['porcentaje_ausencia_anterior'])),
         percentage(float(r['porcentaje_ausencia_actual'])),f"{r['diferencia_ausencia_pp']:+.6f}") for r in absences])
    selected=[r for r in ctx_rows if r['columna'] in ('ArrDelay','ActualElapsedTime','DepTime','CancellationCode')]
    context_table=table(['Contexto','Campo','Ausencia anterior','Ausencia actual'],[
        (r['contexto'],r['columna'],percentage(r['porcentaje_anterior']),percentage(r['porcentaje_actual'])) for r in selected])
    state_table=table(['Contexto','Registros anteriores','Registros actuales','Proporción anterior','Proporción actual'],[
        (s,integer(a['estados'].get(s,0)),integer(b['estados'].get(s,0)),
         percentage(ratio(a['estados'].get(s,0),a['filas_estructura_valida'])),
         percentage(ratio(b['estados'].get(s,0),b['filas_estructura_valida'])))
        for s in sorted(a['estados'].keys()|b['estados'].keys())])
    pa={r['columna']:r for r in read_csv(before/'perfil_columnas.csv')}
    pb={r['columna']:r for r in read_csv(after/'perfil_columnas.csv')}
    def numeric(value):
        return f'{float(value):.6f}' if value not in ('',None) else 'no calculable'
    metrics=table(['Medida','Media anterior','Media actual','Mediana anterior','Mediana actual','Máximo anterior','Máximo actual'],[
        (name,numeric(pa[name]['media']),numeric(pb[name]['media']),numeric(pa[name]['mediana']),
         numeric(pb[name]['mediana']),numeric(pa[name]['maximo']),numeric(pb[name]['maximo']))
        for name in ('DepDelay','ArrDelay','ActualElapsedTime','Distance')])
    stable=('Los archivos comunes conservan sus hashes, perfiles por columna y resultados de controles. Las diferencias globales observadas se asocian a los meses incorporados y a su composición; no se encontraron alteraciones en los archivos anteriores.'
            if metadata['archivos_comunes_sin_cambios'] and not metadata['archivos_anterior_no_presentes']
            else 'La comparación detectó diferencias o ausencias entre archivos anteriores. El detalle por archivo deberá revisarse antes de atribuir todos los cambios exclusivamente a la ampliación de cobertura.')
    technical=('Los conteos de incumplimientos de los controles se mantienen respecto de la evaluación anterior, pese al aumento de registros.'
               if not metadata['controles_con_cambio_incumplimientos']
               else 'La ampliación modifica los conteos de incumplimientos de algunos controles. La caracterización técnica debe actualizarse con los hallazgos adicionales que se presentan en el detalle.')
    complete=', '.join(map(str,metadata['anios_completos'])) or 'ninguno'
    stamp_a=datetime.fromisoformat(a['fin_utc']).astimezone(ZoneInfo('America/Guatemala'))
    stamp_b=datetime.fromisoformat(b['fin_utc']).astimezone(ZoneInfo('America/Guatemala'))
    report=f'''# Comparación de las evaluaciones de calidad

**Evaluación anterior:** {stamp_a:%d/%m/%Y %H:%M}, America/Guatemala.  
**Evaluación ampliada:** {stamp_b:%d/%m/%Y %H:%M}, America/Guatemala.  
**Grupo:** 3; enero de 2011 a diciembre de 2021, todos los meses.

## Resultado principal

{technical} {stable}

La evaluación ampliada comprende **{integer(b['filas'])} registros de {b['archivos']} archivos mensuales**. Se encuentran observados {b['periodos_observados']} de los {b['periodos_esperados']} períodos esperados, equivalentes a {percentage(ratio(b['periodos_observados'],b['periodos_esperados']))} de cobertura mensual local. El porcentaje cuenta períodos, no proporción de vuelos del universo. Aún quedan {b['periodos_sin_registros']} períodos sin registros en esta entrega.

La evidencia permite distinguir estabilidad de los controles de calidad de cambios en distribuciones. Una diferencia en medias, ausencias o composición de estados no demuestra por sí sola deterioro ni mejora de la calidad. No se adopta un umbral arbitrario para declarar que ambas poblaciones son equivalentes.

## Volumen y cobertura

{count_table}

{year_table}

Los años con doce meses observados son **{complete}**. Estos años permiten explorar variaciones entre meses dentro de su propia cobertura; las comparaciones anuales de períodos incompletos requieren límites explícitos. La selección ampliada no es uniforme entre años. No corresponde atribuir cambios globales a estacionalidad o pandemia únicamente a partir de esta mezcla de períodos.

## Conservación de los archivos anteriores

Se compararon {metadata['archivos_comunes']} archivos comunes por nombre y hash, además de sus perfiles y controles. El contraste utiliza la identidad de fuente, porque los alias `Fxxx` se reasignan al añadir archivos. La tabla [comparacion_archivos_comunes.csv]({rel}/comparacion_archivos_comunes.csv) relaciona ambos alias y sus resultados.

{stable}

## Controles de calidad

{control_table}

Cada control mantiene su población aplicable. Los controles de celdas y los controles de registros no comparten denominador; sus incumplimientos no se suman como si representaran vuelos distintos. El porcentaje se acompaña del conteo absoluto para evitar que la ampliación diluya anomalías poco frecuentes.

Los controles con incumplimientos en la evaluación ampliada se detallan a continuación:

{failure_table}

El detalle completo se conserva en [comparacion_controles.csv]({rel}/comparacion_controles.csv). La localización de las medidas negativas se presenta en [los hallazgos específicos](07_hallazgos_especificos.md). Los errores de estructura, calendario, estados o coherencia, cuando existan, se identifican mediante los ejemplos del archivo de controles de la evaluación ampliada.

## Ausencias y composición de estados

{state_table}

Las columnas con las mayores diferencias absolutas en porcentaje global de ausencia se muestran a continuación. Los cambios se expresan en puntos porcentuales; los conteos absolutos aumentan naturalmente al incorporar registros.

{profile_table}

El contraste condicionado al estado del vuelo permite revisar si la diferencia global se explica por composición:

{context_table}

La tabla [comparacion_ausencias_contexto.csv]({rel}/comparacion_ausencias_contexto.csv) contiene todos los campos y contextos. Una ausencia en información de cancelación, desvío o retorno a puerta debe interpretarse según su aplicabilidad. La presencia de un campo antes vacío amplía la evidencia disponible y no implica necesariamente un cambio de esquema.

## Distribuciones de medidas

{metrics}

Estas estadísticas describen valores presentes y numéricos finitos en cada entrega. No constituyen nuevos indicadores de negocio aprobados. Los máximos, mínimos y señales IQR permanecen como observaciones; no se aplican límites de exclusión ni se interpreta automáticamente una demora elevada como un dato erróneo.

## Consecuencias para la coordinación técnica

La respuesta técnica deberá utilizar la cobertura y los hallazgos de la evaluación ampliada, conservando la distinción frente a la auditoría completa comunicada por Data Engineering. El diagnóstico local no verifica por sí solo los 132 CSV ni el volumen aproximado del conjunto completo.

Se conserva la documentación de los campos y la evaluación de la clave candidata. La unicidad, los dominios y la calidad deberán contrastarse nuevamente al incorporar los períodos restantes. Los archivos originales permanecen sin limpieza aplicada. No se adoptan nuevas reglas de depuración, fórmulas de indicadores, categorías, calendarios de festivos ni decisiones predictivas mediante esta actualización.

## Evidencia reproducible

La evaluación anterior se conserva en [su resumen]({previous}/resumen.json) y la nueva evaluación en [el resumen ampliado]({rel}/resumen.json). Los CSV `comparacion_*.csv` presentan las diferencias por medida, columna, contexto, control, archivo común y año. El manifiesto de comparación conserva hashes de ambas ejecuciones, del programa y de los resultados comparativos.
'''
    document=docs/'08_comparacion_evaluaciones.md'
    document.write_text(report,encoding='utf-8')
    metadata.update(resumen_anterior_sha256=sha_file(before/'resumen.json'),
                    resumen_actual_sha256=sha_file(after/'resumen.json'),
                    manifiesto_anterior_sha256=sha_file(before/'manifiesto_ejecucion.json'),
                    manifiesto_actual_sha256=sha_file(after/'manifiesto_ejecucion.json'),
                    codigo_sha256=sha_file(__file__),documento_sha256=sha_file(document),
                    archivos={p.name:sha_file(p) for p in sorted(after.glob('comparacion_*.csv'))})
    write_json(after/'manifiesto_comparacion.json',metadata)
    manifest_path=docs/'manifiesto_documental.json'
    if manifest_path.exists():
        manifest=json.loads(manifest_path.read_text())
        manifest['documentos'][document.name]=sha_file(document)
        manifest['comparacion_sha256']=sha_file(after/'manifiesto_comparacion.json')
        write_json(manifest_path,manifest)
    print(json.dumps({k:metadata[k] for k in ('archivos_comunes','archivos_comunes_sin_cambios',
          'archivos_agregados','registros_agregados','anios_completos')},ensure_ascii=False))
    return metadata


if __name__=='__main__':
    main()
