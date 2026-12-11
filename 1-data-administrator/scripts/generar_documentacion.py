#!/usr/bin/env python3
"""Se generan documentos académicos a partir de la evidencia del diagnóstico."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
from zoneinfo import ZoneInfo
from datetime import datetime

from catalogo import KEY_FIELDS


def read_csv(path):
    with Path(path).open(newline='',encoding='utf-8') as f:
        return list(csv.DictReader(f))


def integer(value):
    return f'{int(value):,}'


def percent(a,b):
    return f'{100*a/b:.4f}%' if b else 'no calculable'


def cell(value):
    return str(value).replace('|','\\|').replace('\n',' ')


def table(headers, rows):
    return '\n'.join(['| '+' | '.join(headers)+' |',
                       '| '+' | '.join('---' for _ in headers)+' |'] +
                      ['| '+' | '.join(cell(c) for c in row)+' |' for row in rows])


def make_documents(results, docs):
    summary=json.loads((results/'resumen.json').read_text())
    state=json.loads((results/'estado_ejecucion.json').read_text())
    if state['estado']!='completada':
        raise ValueError('La ejecución no está completa; no se emiten informes finales.')
    inventory=read_csv(results/'inventario_archivos.csv')
    dictionary=read_csv(results/'diccionario_datos.csv')
    profiles=read_csv(results/'perfil_columnas.csv')
    checks=read_csv(results/'controles_calidad.csv')
    states=read_csv(results/'estados_vuelo.csv')
    context=read_csv(results/'ausencias_por_contexto.csv')
    stamp=datetime.fromisoformat(summary['fin_utc']).astimezone(ZoneInfo('America/Guatemala'))
    intro=f'**Grupo:** 3.  \n**Fecha de evaluación:** {stamp:%d/%m/%Y %H:%M}, America/Guatemala.  \n**Versión del diagnóstico:** {summary["version"]}.\n'
    docs.mkdir(parents=True,exist_ok=True)
    expected=summary['periodos_esperados']
    observed=summary['periodos_observados']
    n=summary['filas']
    valid=summary['filas_estructura_valida']
    dups=summary['duplicados']

    scope=f'''# Alcance y objetivos de la administración de datos

{intro}
## Contexto y propósito

El estudio aborda el desempeño operativo de los vuelos informados en la tabla Reporting Carrier On-Time Performance de TranStats, del Bureau of Transportation Statistics de Estados Unidos. La unidad de análisis corresponde al registro de una operación aérea informada por la fuente. La ausencia de colisiones en una clave candidata no demuestra por sí sola la granularidad de toda la población.

El alcance temporal del grupo comprende **enero de 2011 a diciembre de 2021**, con {expected} combinaciones año-mes. La entrega disponible contiene {summary['archivos']} archivos y {integer(n)} registros; las fechas observadas cubren {observed} períodos mensuales. La matriz de cobertura identifica {summary['periodos_sin_registros']} períodos sin registros en esta entrega. La falta de esos períodos describe la disponibilidad local y no implica ausencia de vuelos en la fuente.

El Data Administrator realiza el inventario, la descripción de campos, la evaluación de calidad y la trazabilidad de los datos. Data Engineering integra los meses restantes y coordina la infraestructura definitiva. La presente entrega se ejecuta en Python y no adopta un motor para la base de datos final.

## Objetivos y requerimientos de información

| ID | Objetivo | Pregunta analítica | Campos principales | Condición para el análisis |
| --- | --- | --- | --- | --- |
| O1 | Comparar la puntualidad entre aerolíneas. | ¿Qué diferencias de puntualidad se observan entre aerolíneas durante períodos comparables? | Reporting_Airline, DOT_ID_Reporting_Airline, FlightDate, ArrDel15, DepDel15, Cancelled, Diverted. | La definición del indicador deberá explicitar población, estados elegibles, datos ausentes y período. |
| O2 | Identificar aeropuertos y rutas con mayor incidencia de retrasos. | ¿En qué aeropuertos y rutas se concentra la incidencia de demora? | OriginAirportID, DestAirportID, FlightDate, ArrDelay, DepDelay, ArrDel15, DepDel15. | Los identificadores deberán conservarse y las comparaciones deberán considerar volumen y cobertura. |
| O3 | Examinar variaciones mensuales y anuales del desempeño. | ¿Cómo cambia el desempeño entre meses y años de 2011–2021? | FlightDate, Year, Quarter, Month, DayOfWeek e indicadores de desempeño. | La estacionalidad entre meses requiere el conjunto multimensual; diciembre no representa el año completo. |
| O4 | Comparar tasas de cancelación y desvío por aerolínea y aeropuerto. | ¿Cómo difiere la proporción de cancelaciones y desvíos entre segmentos? | Cancelled, Diverted, CancellationCode, Reporting_Airline, OriginAirportID, DestAirportID. | Los estados ausentes y la población del denominador deberán permanecer identificados. |

No se establecen metas numéricas de negocio, rankings definitivos ni conclusiones sobre estacionalidad a partir de esta entrega parcial. La definición final de indicadores y modelado corresponde a la coordinación con los responsables del análisis y de BI.

## Alcance ejecutado

Se inspeccionaron todos los registros de los archivos disponibles, se documentaron los 109 campos con nombre y se evaluó la columna adicional sin nombre. Se calcularon frecuencias, ausencias, cardinalidades y estadísticas descriptivas pertinentes. Se verificaron calendario, formatos, dominios, coherencia de demoras, estructura, procedencia y repeticiones. Las mediciones describen los archivos completos de esta entrega; no constituyen una estimación aleatoria del universo 2011–2021.

No se aplicaron imputaciones, exclusiones, deduplicación ni cambios de formato sobre los archivos originales. La entrega no contiene un dataset depurado ni certifica el conjunto de los 132 períodos.

## Evidencia disponible

El inventario y la cobertura se presentan en [el inventario de fuentes](02_inventario_fuentes.md). La semántica se desarrolla en [el diccionario de datos](03_diccionario_datos.md). Los hallazgos se sustentan en [el informe de calidad](04_informe_calidad.md), los resultados CSV y el manifiesto de ejecución. La atribución corresponde a BTS/TranStats y al README incluido con los datos; la fecha original de extracción y los filtros de descarga no se encuentran documentados.
'''

    inv_table=table(['ID','Período nominal','Registros CSV','Estructura inválida','Fechas observadas','Tamaño MiB'],[
        (r['id_archivo'],f"{r['anio_nominal']}-{int(r['mes_nominal']):02d}" if r['mes_nominal'] else 'sin período nominal',
         integer(r['filas_csv']),integer(r['filas_estructura_invalida']),
         f"{r['fecha_minima']} a {r['fecha_maxima']}",f"{int(r['bytes'])/1024**2:.2f}") for r in inventory])
    inv=f'''# Inventario de fuentes y cobertura

{intro}
## Identificación de la fuente

- **Organismo:** Bureau of Transportation Statistics, U.S. Department of Transportation.
- **Biblioteca y tabla:** TranStats, base On-Time, Reporting Carrier On-Time Performance (1987-present).
- **Documentación de estructura:** README HTML incluido en el directorio de entrada.
- **Origen declarado:** archivos CSV locales asociados a extracciones de BTS. El README identifica la tabla; no acredita por sí solo la fecha, el procedimiento o los filtros exactos de cada descarga.
- **Fecha de extracción y responsable original:** no documentados en la evidencia disponible.
- **Periodicidad nominal de los archivos:** mensual. La frecuencia efectiva de actualización de la fuente no se verificó en línea.
- **Formato de lectura:** CSV con coma, comillas dobles y decodificación UTF-8-sig. La configuración UTF-8-sig admite un BOM si existe; su uso no demuestra que todos los archivos lo contengan.
- **Granularidad de trabajo:** una operación informada por registro, sujeta a la comprobación de la clave candidata.

## Inventario observado

{inv_table}

El volumen total asciende a **{integer(summary['bytes_fuente'])} bytes**. Los hashes SHA-256, rutas, cabeceras, tiempos de procesamiento y fechas de modificación del sistema de archivos se conservan en [inventario_archivos.csv](../resultados/inventario_archivos.csv). La fecha de modificación de un archivo no se interpreta como fecha de descarga.

## Cobertura temporal

La matriz [cobertura_mensual.csv](../resultados/cobertura_mensual.csv) contiene una fila por cada uno de los {expected} períodos esperados. En {observed} períodos se observaron registros con fecha válida: **{percent(observed,expected)} de cobertura mensual local**. Este porcentaje cuenta períodos y no mide proporción de vuelos del universo. Los {summary['periodos_sin_registros']} períodos restantes figuran como `sin_registros_en_entrega`.

La cobertura observada se obtiene de `FlightDate`; la cobertura nominal se obtiene del nombre del archivo. El control Q03 contrasta ambas evidencias por registro. Los períodos observados fuera del intervalo asignado, si existen, se identifican en el resumen de ejecución.

## Documentación y fuentes complementarias

El README describe 109 campos. La entrega dispone de {summary['campos_documentados']} definiciones contrastadas con las cabeceras. No se incorporaron tablas lookup externas, coordenadas adicionales ni observaciones meteorológicas. Los códigos conservan sus valores de origen; las etiquetas externas y la integridad contra dimensiones no se consideran verificadas.

El archivo [esquemas.json](../resultados/esquemas.json) preserva el orden de columnas de cada archivo. El [manifiesto de ejecución](../resultados/manifiesto_ejecucion.json) vincula fuentes y artefactos mediante hashes. Una copia del mismo contenido puede compartir hash; el inventario conserva por separado la identidad de cada archivo recibido.
'''

    dic_table=table(['Campo','Descripción','Tipo lógico propuesto','Unidad','Ausentes','% ausencia'],[
        (f"`{r['columna']}`",r['descripcion'],r['tipo_logico_propuesto'],r['unidad'],
         integer(r['ausentes']),f"{float(r['porcentaje_ausencia']):.4f}%") for r in dictionary])
    dic=f'''# Diccionario de datos

{intro}
## Criterios de descripción

El diccionario documenta los **109 campos con nombre** de la fuente. Las definiciones en español se elaboraron a partir del README, cuya descripción original se conserva en el CSV del diccionario. El tipo observado describe la representación en CSV; el tipo lógico propuesto expresa la semántica y no constituye un DDL para una base de datos específica.

Los identificadores no se tratan como medidas. Los códigos FIPS y las horas conservan su representación textual para preservar ceros iniciales. Las horas son locales y no constituyen instantes UTC. El formato observado de `FlightDate` se contrasta con el formato descrito por el README en el informe de calidad.

Una ausencia corresponde a una cadena vacía o compuesta solo por espacios. Los marcadores textuales como `NA`, `NULL` o `NaN` se cuantifican por separado y no se convierten automáticamente. Los porcentajes siguientes utilizan como denominador los {integer(valid)} registros con estructura válida; los registros de estructura inválida, si existen, se informan por separado.

## Catálogo de campos

{dic_table}

## Claves, relaciones y contexto

La clave candidata comprende `{', '.join(KEY_FIELDS)}`. Se evalúa su completitud y repetición antes de considerarla una clave del conjunto final. `Reporting_Airline` y `DOT_ID_Reporting_Airline` permiten rastrear la aerolínea; el código IATA puede reutilizarse históricamente. `OriginAirportID` y `DestAirportID` identifican los aeropuertos; los campos Sequence ID representan versiones temporales de sus atributos. El número de vuelo por sí solo no identifica una operación.

Las relaciones propuestas con las futuras dimensiones corresponden a fecha, aerolínea y aeropuerto en sus papeles de origen y destino. Las PK/FK físicas, las cardinalidades efectivas y las vigencias de las dimensiones no se declaran implementadas en esta entrega. Su definición se contrastará con el esquema que construya el equipo.

Las ausencias se interpretan según cancelaciones, desvíos y aplicación de campos excepcionales. La falta de `ArrDelay` y `ActualElapsedTime` en vuelos desviados se encuentra descrita explícitamente en el README. Los campos de desvíos y retorno a puerta no requieren completitud global. Las causas de demora requieren confirmar su condición de reporte antes de establecer una regla obligatoria de presencia.

## Versión tabular ampliada

[diccionario_datos.csv](../resultados/diccionario_datos.csv) incorpora categoría, descripción original, tipo observado, tipo lógico, unidad, política de ausencias, disponibilidad temporal, relación con objetivos y cardinalidad. [perfil_por_archivo.csv](../resultados/perfil_por_archivo.csv) permite revisar diferencias entre años. La columna adicional sin nombre se perfila en el diagnóstico, pero no se presenta como un campo semántico documentado por BTS.
'''

    aggregate={}
    for r in checks:
        k=r['regla']
        if k not in aggregate:
            aggregate[k]=[r['area'],r['descripcion'],r['severidad'],0,0]
        aggregate[k][3]+=int(r['evaluados'])
        aggregate[k][4]+=int(r['incumplimientos'])
    control_table=table(['Control','Descripción','Evaluaciones','Incumplimientos','%'],[
        (k,v[1],integer(v[3]),integer(v[4]),percent(v[4],v[3])) for k,v in sorted(aggregate.items())])
    state_table=table(['Contexto','Registros','% de estructura válida'],[
        (r['contexto'],integer(r['registros']),f"{float(r['porcentaje']):.4f}%") for r in states])
    top=sorted((p for p in profiles if p['columna']!='__sin_nombre_110'),key=lambda p:(-float(p['porcentaje_ausencia']),p['columna']))[:12]
    missing_table=table(['Campo','Ausentes','%','Presentes'],[
        (p['columna'],integer(int(p['vacios'])+int(p['solo_espacios'])),f"{float(p['porcentaje_ausencia']):.4f}%",integer(p['presentes'])) for p in top])
    diagnostic_names=['ArrDelay','ActualElapsedTime','DepTime','ArrTime','CancellationCode','WeatherDelay']
    contextual=defaultdict_pair(context,diagnostic_names)
    context_table=table(['Contexto','Campo','Ausentes / registros del contexto','%'],[
        (ctx,name,f'{integer(a)} / {integer(b)}',percent(a,b)) for (ctx,name),(a,b) in sorted(contextual.items())])
    measure_table=table(['Medida','Mínimo','Q1','Mediana','Q3','Máximo','Extremos IQR','Negativos'],[
        (p['columna'],p['minimo'],p['q1'],p['mediana'],p['q3'],p['maximo'],integer(p['extremos_iqr_1_5']),integer(p['negativos']))
        for p in profiles if p['columna'] in {'DepDelay','ArrDelay','Distance','ActualElapsedTime'} and p['minimo']!=''])
    anonymous=next((p for p in profiles if p['columna']=='__sin_nombre_110'),None)
    anonymous_text=(f"La columna física 110 carece de nombre. Se observaron {integer(anonymous['presentes'])} valores presentes y {integer(int(anonymous['vacios'])+int(anonymous['solo_espacios']))} ausencias. No se eliminó la columna ni se modificó la cabecera." if anonymous else 'No se observó una columna física 110 sin nombre en esta ejecución.')
    flightdate=next(p for p in profiles if p['columna']=='FlightDate')
    key_statement=('No se encontraron repeticiones en los registros con clave completa de esta entrega. El resultado respalda su uso como candidata en estos archivos, pero no acredita unicidad en los meses aún no recibidos.' if not dups['grupos_clave_repetida'] else 'Se encontraron repeticiones de la clave candidata. Sus miembros se conservan para revisión; no se adoptó como clave única ni se eliminó ningún registro.')
    quality=f'''# Informe de calidad de datos

{intro}
## Resumen de la evaluación

La evaluación comprende {summary['archivos']} archivos, **{integer(n)} registros CSV** y {integer(valid)} registros de estructura válida. La lectura fue completa sobre los archivos disponibles. Se encontraron {integer(summary['filas_estructura_invalida'])} registros con cantidad de campos distinta de la cabecera. El alcance observado comprende {observed} de {expected} períodos mensuales; los resultados no certifican la cobertura completa de 2011–2021.

La evaluación no modifica ni depura los originales. Cada observación se interpreta en función de su población aplicable; un valor ausente no se clasifica automáticamente como error. La detección de extremos tampoco implica que el dato sea incorrecto.

## Estructura y representación

{anonymous_text}

El README describe `FlightDate` como `yyyymmdd`. La representación observada fue **{flightdate['tipo_observado']}**. Esta diferencia se documenta como divergencia entre documentación y representación; la validez de fecha y coherencia de calendario se evalúan por separado mediante Q02. Las cabeceras y sus hashes se encuentran en los esquemas y el inventario.

## Controles ejecutados

{control_table}

Q01, Q02, Q03, Q06–Q12 y Q15 cuentan registros aplicables; Q04, Q05, Q13 y Q14 cuentan celdas evaluadas de sus respectivos campos. Por ello, sus denominadores no son intercambiables ni se suman como si fueran registros únicos defectuosos. Q06 y Q07 se aplican cuando los tres componentes son numéricos finitos; los valores no evaluables permanecen visibles en los perfiles y controles de dominio. Q09 y Q12 son observaciones para revisión contextual, no órdenes de exclusión. Un control sin población aplicable no acredita conformidad: no produce evaluaciones.

El detalle por archivo, columna, severidad y ejemplos se conserva en [controles_calidad.csv](../resultados/controles_calidad.csv). Las referencias `Fxxx:n` identifican el archivo del inventario y el ordinal de registro CSV posterior a la cabecera; no necesariamente equivalen a una línea física del archivo.

## Ausencias y estado del vuelo

{state_table}

Los campos con mayor porcentaje de ausencia se muestran a continuación. Las altas proporciones en información excepcional, como escalas de desvío, deben contrastarse con su aplicación y no interpretarse como incumplimientos globales de completitud.

{missing_table}

El contraste de campos seleccionados por contexto presenta el siguiente resultado:

{context_table}

La tabla completa de todos los campos, archivos y contextos se encuentra en [ausencias_por_contexto.csv](../resultados/ausencias_por_contexto.csv). Las demoras reales negativas representan anticipación según la documentación de la fuente; no se sustituyen por cero en `DepDelay` o `ArrDelay`.

## Estadística descriptiva y extremos

{measure_table}

Los cuantiles se calculan sobre valores numéricos finitos mediante interpolación lineal de rango `(n−1)·p`. Se señalan como extremos diagnósticos los valores fuera de `[Q1−1.5·IQR, Q3+1.5·IQR]`; esa señal no constituye una regla de limpieza. Las estadísticas se calculan para medidas, sin promediar identificadores, códigos ni horas HHMM. Los conteos, medias, desviaciones poblacionales y frecuencias completas se conservan en los perfiles y tablas de frecuencias.

## Duplicados e identificación

Se encontraron **{integer(dups['grupos_duplicados_exactos'])} grupos de filas lógicamente idénticas**, equivalentes a {integer(dups['duplicados_exactos_excedentes'])} repeticiones excedentes. La identidad se detectó mediante SHA-256 sobre la secuencia de celdas y se confirmó mediante comparación del contenido de los grupos repetidos. La equivalencia se refiere a valores CSV interpretados, no a identidad byte a byte de sus comillas o terminadores de línea.

La clave candidata incluye `{', '.join(KEY_FIELDS)}`. Se evaluaron {integer(dups['registros_clave_completa'])} registros completos, con {integer(dups['claves_distintas_completas'])} combinaciones distintas. Se encontraron {integer(dups['grupos_clave_repetida'])} grupos de clave repetida y {integer(dups['registros_en_clave_repetida'])} registros pertenecientes a esos grupos. {key_statement}

Las coincidencias exactas se presentan en [duplicados_exactos.csv](../resultados/duplicados_exactos.csv) y las coincidencias de negocio en [colisiones_clave.csv](../resultados/colisiones_clave.csv). La ausencia de filas de detalle, aparte de la cabecera, representa cero coincidencias. La clave se evalúa sobre los textos originales de sus componentes, sin normalización ni imputación; variantes de representación podrían requerir una comprobación adicional si aparecen en nuevas entregas.

## Límites y decisiones de tratamiento

La entrega acredita las mediciones sobre los archivos recibidos. Permanecen fuera de esta evaluación la integridad contra lookups o dimensiones externas, la reconstrucción de instantes UTC, la integración meteorológica, las particiones de modelos predictivos y la calidad de los meses faltantes. Tampoco se validó en línea la documentación BTS ni se dispone de una bitácora histórica de descarga.

No se fijó un umbral global de aprobación ni se emitió una certificación del conjunto final. Las decisiones de exclusión, imputación, deduplicación o retirada de la columna sin nombre no se encuentran adoptadas. La evidencia permite discutir esos tratamientos con el equipo y volver a ejecutar los controles cuando se incorpore el conjunto multimensual.
'''

    methodology=f'''# Metodología, trazabilidad y reproducción

{intro}
## Procedimiento de evaluación

Se inventariaron los CSV del directorio de entrada y se calculó un hash SHA-256 de cada archivo. La lectura utilizó el módulo CSV de Python con tratamiento de campos entre comillas y decodificación UTF-8-sig. Se preservó la distinción entre registro CSV y línea física. Las filas se procesaron por lotes de 5.000 registros para limitar el uso de memoria.

Se construyeron tablas de frecuencias sobre los textos originales de cada columna. Se distinguieron cadenas vacías, cadenas compuestas por espacios y marcadores textuales de ausencia. Las cardinalidades cuentan textos presentes distintos, sin normalización. Los estadísticos numéricos utilizan valores finitos y ponderación por frecuencia. Su población puede diferir de la cantidad de valores presentes cuando existan textos no numéricos.

Los controles de negocio se limitaron a coherencias documentadas y observaciones diagnósticas explícitas. La condición de 15 minutos se contrastó con los indicadores de demora; las horas `2400` se admitieron como representación especial y no se convirtieron en fecha/hora. La coherencia de calendario se contrastó con día ISO de semana y fecha. Las duraciones y distancias se examinaron para detectar signos negativos, preservando el signo de las demoras.

## Identificación y linaje de los registros

El inventario asigna un alias `F001`, `F002`, etc. dentro de esta ejecución. El archivo [linaje_registros.csv.gz](../resultados/linaje_registros.csv.gz) contiene una fila por registro leído con alias de archivo, ordinal CSV y hash de sus celdas interpretadas. El ordinal comienza en 1 después de la cabecera e incluye registros con estructura inválida, cuando existen.

La referencia estable de procedencia se define como **SHA-256 del archivo fuente + ordinal de registro CSV**. Por ejemplo, `sha256:<hash_del_archivo>:<ordinal>`. Los alias pueden variar al incorporar archivos; el hash y el ordinal permiten reconstruir la referencia de la versión original. Dos copias idénticas del mismo archivo comparten versión de contenido, mientras el inventario conserva sus ubicaciones.

La huella de fila se calcula sobre JSON UTF-8 de la lista original de celdas, sin espacios de serialización adicionales y sin normalizar los valores. La comparación de filas repetidas confirma el contenido después de agrupar huellas. La clave candidata utiliza los seis campos de identificación acordados. Las claves incompletas se contabilizan y no se mezclan en los grupos de claves completas.

El control de duplicados utiliza un índice SQLite temporal mediante la biblioteca estándar de Python. Este índice sirve exclusivamente al diagnóstico, se elimina al finalizar y no constituye la elección del motor de la base analítica. Los originales se abren solo para lectura; su tamaño y fecha de modificación se verifican al terminar cada archivo. Los hashes permiten verificar posteriormente la conservación de las fuentes.

## Versionado y resultados

La versión del programa es `{summary['version']}`. El manifiesto registra argumentos, versiones de código, hashes del README, hashes de las fuentes y hashes de los artefactos de diagnóstico. El informe se genera desde esos resultados. El manifiesto documental vincula además los documentos generados con el manifiesto de ejecución; ambos se conservan como evidencia de la entrega.

El programa rechaza un directorio de resultados que ya contenga archivos, de modo que una nueva ejecución requiere una carpeta distinta. También rechaza salidas ubicadas dentro del directorio de fuentes y esquemas distintos del catálogo documentado. Los cambios de esquema requieren revisión explícita; no se descartan columnas desconocidas de manera silenciosa.

## Ejecución reproducible

Desde la raíz del proyecto, una nueva ejecución completa se realiza mediante:

```sh
.venv/bin/python -B data_administrator/scripts/diagnostico.py --data-dir data --output-dir data_administrator/ejecuciones/nueva_entrega
.venv/bin/python -B data_administrator/scripts/generar_documentacion.py --results-dir data_administrator/ejecuciones/nueva_entrega --docs-dir data_administrator/ejecuciones/nueva_entrega_documentos
```

El segundo comando produce documentos junto con su manifiesto documental. Los enlaces relativos se calculan con respecto a la ubicación real de resultados. Si el conjunto multimensual conserva el esquema documentado, el primer comando evalúa todos los CSV ubicados directamente en el directorio de entrada. Un archivo consolidado puede evaluarse como una única entrada; el contraste con el período del nombre solo se realiza cuando el nombre contiene año y mes reconocibles.

Las pruebas controladas se ejecutan mediante:

```sh
.venv/bin/python -B -m unittest discover -s data_administrator/tests -v
```

Se probaron coherencia de demora y umbral de 15 minutos, medianoche y estados del vuelo, cuantiles ponderados y separación de ausencias, además de una ejecución integral con duplicados exactos, colisiones de clave, cancelación, desvío, una fila de estructura inválida y conservación de la fuente. La aplicación utiliza únicamente la biblioteca estándar de Python; no requiere instalar dependencias externas.
'''

    handoff=f'''# Registro de acuerdos y entrega técnica

{intro}
## Acuerdos aplicados

| Área | Acuerdo vigente | Aplicación en la entrega |
| --- | --- | --- |
| Grupo y período | Grupo 3; enero de 2011 a diciembre de 2021, todos los meses. | Matriz de {expected} períodos; disponibilidad observada diferenciada del alcance final. |
| Objetivos | Puntualidad, aeropuertos/rutas con retrasos, variación temporal y cancelaciones/desvíos. | Trazabilidad de objetivos a campos y condiciones de calidad; no se presentan resultados anuales con diciembre únicamente. |
| Primera entrega | Documentación y diagnóstico reproducible. | Inventario, diccionario, perfilado completo, informe, scripts y resultados CSV. |
| Campos | Evaluación de las 109 columnas con nombre. | Diccionario completo y diagnóstico adicional de la columna sin nombre. |
| Identificación | Evaluación de clave compuesta y procedencia por registro. | Completitud, coincidencias de clave, comparación de filas y archivo de linaje. |
| Infraestructura | Diagnóstico en Python; motor final coordinado después con Data Engineering. | Ejecución sin motor analítico definitivo ni instalación de contenedores. |
| Tratamientos | Elección de depuración posterior al diagnóstico. | No se imputan, eliminan, deduplican ni sobrescriben registros originales. |

## Intercambio con Data Engineering

La integración posterior deberá conservar procedencia y cobertura de los meses recibidos. El inventario distingue el nombre original, período nominal, hash y cantidad de registros. Una concatenación no deberá interpretarse como evidencia suficiente de completitud temporal: las fechas internas y los conteos deberán contrastarse con los archivos aportados.

El conjunto disponible presenta {integer(n)} registros y {observed} períodos mensuales observados. Los meses adicionales se incorporarán a una nueva ejecución con su propio manifiesto. El diccionario compartido permitirá contrastar columnas, unidades y representaciones antes de definir tipos físicos y relaciones en la infraestructura definitiva.

Los hashes y el índice de linaje permiten rastrear incidencias de esta entrega. La documentación de extracción, los lookups, las dimensiones y las vigencias históricas deberán acompañar la integración cuando estén disponibles. No se atribuye al Data Administrator la construcción completa del modelo dimensional ni del dashboard.

## Estado de cierre

La primera entrega se considera ejecutada como **diagnóstico de la información disponible**. Los resultados no equivalen a aprobación del conjunto completo ni a liberación de datos depurados. El informe de calidad conserva las observaciones y limitaciones; las decisiones posteriores de tratamiento requerirán validación antes de aplicarse.
'''
    texts={'01_alcance_objetivos.md':scope,'02_inventario_fuentes.md':inv,
           '03_diccionario_datos.md':dic,'04_informe_calidad.md':quality,
           '05_metodologia_reproduccion.md':methodology,'06_acuerdos_entrega.md':handoff}
    # Los enlaces se mantienen válidos también al publicar una nueva ejecución en otra ubicación.
    import os
    result_relative=Path(os.path.relpath(results.resolve(),docs.resolve())).as_posix()
    for name, content in texts.items():
        (docs/name).write_text(content.replace('../resultados/',result_relative+'/'),encoding='utf-8')
    doc_manifest={
        'manifiesto_diagnostico_sha256':hashlib.sha256((results/'manifiesto_ejecucion.json').read_bytes()).hexdigest(),
        'generador_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'documentos':{n:hashlib.sha256((docs/n).read_bytes()).hexdigest() for n in texts},
    }
    (docs/'manifiesto_documental.json').write_text(json.dumps(doc_manifest,ensure_ascii=False,indent=2)+'\n')
    print(f'Se generaron {len(texts)} documentos en {docs}.')


def defaultdict_pair(rows,names):
    pairs={}
    for r in rows:
        if r['columna'] in names:
            key=(r['contexto'],r['columna'])
            a,b=pairs.get(key,(0,0))
            pairs[key]=(a+int(r['ausentes']),b+int(r['filas_contexto']))
    return pairs


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results-dir',type=Path,default=Path('data_administrator/resultados'))
    parser.add_argument('--docs-dir',type=Path,default=Path('data_administrator/docs'))
    args=parser.parse_args()
    make_documents(args.results_dir,args.docs_dir)


if __name__=='__main__':
    main()
