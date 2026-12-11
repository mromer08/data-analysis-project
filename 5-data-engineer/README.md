# Data Engineering — Grupo 3, BTS Reporting Carrier On-Time Performance (2011–2021)

Proyecto integrador CRISP-DM (Introducción al Análisis de Datos, Facultad de Ingeniería, USAC). Este componente es el del rol **Data Engineer**. **Infraestructura vigente: PostgreSQL 17.4 en Docker** (v3.1); la instancia local transitoria usada durante el desarrollo se conserva detenida como respaldo. Lleva los 132 CSV mensuales de BTS (66.794.677 registros, 109 campos) hasta una base PostgreSQL limpia, trazable y conciliada:
- capa curada común con las reglas RD01–RD14 del Data Administrator v1.1, poblaciones B/R y derivadas comunes;
- modelo dimensional del BI Analyst;
- KPIs y agregados;
- salidas para el análisis descriptivo, el predictivo y BI.

## Estado
Resultados reales en `docs/17_RESULTADOS_Y_RENDIMIENTO.md`; seguimiento en `SEGUIMIENTO.md`.

| Componente | Desarrollado | Probado | Ejecutado sobre datos reales |
|---|---|---|---|
| Inventario y procedencia (132 SHA-256) | ✅ | ✅ | ✅ 132/132 |
| Extracción, validación estructural, Q01–Q15 y C01–C12 | ✅ | ✅ | ✅ 66.794.677 filas, 0 rechazos |
| Staging en archivos y en PostgreSQL (109 campos y linaje) | ✅ | ✅ | ✅ |
| Identidad global (copias exactas / claves repetidas) | ✅ | ✅ | ✅ |
| Curado RD01–RD14, B/R, S (propuesta), derivadas, calendario, UTC | ✅ | ✅ | ✅ |
| Catálogos BTS originales (SHA verificado) y zonas IANA | ✅ | ✅ | ✅ |
| Modelo dimensional (dimensiones SCD2, hechos, desvíos) | ✅ | ✅ | ✅ |
| Agregados, KPIs K01–K11 y K12–K22 (propuestos) | ✅ | ✅ | ✅ |
| Controles globales CG01–CG20 | ✅ | ✅ | ✅ |
| Salidas Parquet descriptiva y predictiva, exportaciones BI | ✅ | ✅ | ✅ |
| Clima NOAA | ✅ componente | ✅ | ⚠️ **piloto** (10 aeropuertos, enero de 2011) |
| Control de dependencias por huellas (v3.1) y vigencia de exportaciones | ✅ | ✅ 4 regresiones de integración | ✅ curado sellado (132), hechos/agregados/BI reconstruidos, Parquet verificados por contenido |
| Reproducibilidad (rutas relativas, `local.toml`, variables BTS_*) | ✅ | ✅ repositorio simulado sin `local.toml` | — |
| PostgreSQL en **Docker** (WSL2 + Docker Desktop + Compose) | ✅ `docker/`, `herramientas/compose.ps1`, `migrar_a_docker.ps1` | ✅ unitarias 76, integración 19, aceptación 8, prueba integral 21 pasos, persistencia | ✅ **Infraestructura definitiva**: `postgres:17.4` en 127.0.0.1:5433, volumen `bts_pgdata` (E:\DockerData), 132 meses migrados y validados (12/12 comparaciones iguales). La instancia transitoria se conserva detenida |

## Inicio rápido
```bat
:: 1) PostgreSQL del proyecto (Docker: ver docker\docker-compose.yml; transitoria: abajo)
powershell -File herramientas\compose.ps1 up -d                 & rem PostgreSQL 17.4 en Docker (127.0.0.1:5433)
python -I -B ejecutar.py bd-inicializar --marcar-instancia-docker   & rem solo en una base nueva
:: 2) Pruebas
python -I -B -m unittest discover -s tests
python -I -B -m unittest discover -s tests\integracion
:: 3) Pipeline completo
python -I -B ejecutar.py staging --periodos 201101            & rem (o el lanzador paralelo de 132 meses)
bash herramientas/ejecutar_cadena.sh                          & rem carga, zonas, identidad, curado, dims, hechos, agregados, CG
.venv\Scripts\python -I -B ejecutar_exportar.py descriptivo   & rem predictivo | bi
```
El detalle de cada paso, la recuperación ante interrupciones y la protección del entorno están en `docs/19_MANUAL_EJECUCION_Y_RECUPERACION.md`.

## Estructura
```
data_engineering/
├─ README.md · SEGUIMIENTO.md · requirements.txt (.venv: pyarrow, duckdb, tzdata)
├─ ejecutar.py                CLI: staging, limpiar, cargar-todo, bd-inicializar, referencias, zonas, identidad,
│                             curar, dimensiones, hechos, agregados, calidad-global, publica-generar, clima-*
├─ ejecutar_exportar.py       exportaciones Parquet/CSV (con .venv)
├─ config/                    pipeline.toml, reglas_calidad.toml, postgres/proyecto.conf, local.toml.example
├─ docker/                    docker-compose.yml (PostgreSQL 17.4, 127.0.0.1:5433), .env.example
├─ sql/ddl/                   01 esquemas … 08 dw, 09 publica (generado), 10 clima, 90 marcador Docker
├─ sql/transformacion/        10 identidad, 20 curado (por periodo), 30 dimensiones, 40 hechos (por periodo),
│                             50 agregados, 60 controles globales
├─ src/bts_etl/               esquema, extraccion, calidad, pipeline, control, inventario, cargador_pg, bd,
│                             referencias, transformar, orquestador, publicacion, exportar, clima, cli
├─ tests/                     unitarias · integracion/ (PostgreSQL real) · aceptacion/ (datos reales)
├─ herramientas/              instancia local, monitor de recursos, cadena completa, consulta, repositorio
├─ manifiestos/               manifiesto RAW de 132 archivos
├─ resultados/evidencias/     evidencias compactas (staging, logs y control: no versionados)
└─ docs/                      01–08 (fases 2A/2A.1) y 10–21 (versión 3)
```

## Documentación (versión 3)
| Documento | Contenido |
|---|---|
| `docs/10_ARQUITECTURA_V3.md` | Flujo ETL, capas, tecnologías y justificación, decisiones físicas, CRISP-DM |
| `docs/11_DICCIONARIO_FISICO.md` | Diccionario físico (generado desde el catálogo de PostgreSQL) y mapeo origen–destino |
| `docs/12_REGLAS_RD_Y_CALIDAD.md` | RD01–RD14: campos, condición, acción, clase, conteos y evidencia; controles |
| `docs/13_MODELO_DIMENSIONAL_FISICO.md` | Diagrama físico, grano, claves, particiones y ajustes al diseño del BI |
| `docs/14_NORMALIZACION_TEMPORAL.md` | Zonas IANA, DST, 2400 y llegada deducida con evidencia |
| `docs/15_CALENDARIO_Y_CATALOGOS.md` | Calendario federal, catálogos BTS, SCD2 y códigos especiales |
| `docs/16_CLIMA_EVALUACION.md` | Evaluación NOAA, diseño y piloto |
| `docs/17_RESULTADOS_Y_RENDIMIENTO.md` | Resultados reales, tiempos, espacio, memoria, WAL y estimaciones |
| `docs/18_PUBLICACION_CONSUMIDORES.md` | Salidas descriptiva, predictiva y BI; alternativas para Looker Studio |
| `docs/19_MANUAL_EJECUCION_Y_RECUPERACION.md` | Instalación, configuración, ejecución y recuperación |
| `docs/20_GUIA_DEFENSA.md` | Guía de estudio y preguntas probables con respuestas |
| `docs/21_PRUEBAS.md` | Estrategia y resultados de pruebas |
| `docs/22_IDEMPOTENCIA_Y_DEPENDENCIAS.md` | Huellas de dependencias, cascada de invalidación, sellado verificable |
| `docs/23_INFORME_CIERRE_V3_1.md` | Informe técnico de cierre de la etapa v3.1 (correcciones, Docker, migración, validación) |
| `docs/08_INSTALACION_WSL2_DOCKER.md` | Procedimiento para autorizar WSL2 y Docker (datos en `E:\DockerData`) |

## Fuentes de verdad y responsabilidades
- **Datos:** los 132 CSV originales. No se usan los Parquet, bases ni ETL de otros integrantes; sus resultados solo sirven de contraste.
- **Reglas de negocio:** contrato del Data Administrator v1.1.
- **Modelo funcional:** diseño del BI Analyst v1.0.
- **Consumo:** especificaciones de los Data Analysts.

Las decisiones físicas (nombres, tipos, claves, particiones, índices, carga, publicación) son de Data Engineering y se justifican en `docs/10` y `docs/13`.
