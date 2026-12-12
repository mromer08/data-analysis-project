# Síntesis para la presentación del BI Analyst

Cinco láminas, unos 3 minutos dentro de la presentación del grupo (10–15 min). La demostración se hace sobre el tablero publicado: https://datastudio.google.com/reporting/cbbd36d6-857a-4ca6-b3c1-1fbeaeed915d

## Lámina 1. Aporte del rol

**Mensaje:** BI convierte los datos depurados en un tablero que responde O1–O4 con números conciliados.

**Contenido:**
- modelo dimensional;
- KPIs K01–K22;
- mockups y wireframes;
- tablero en Looker Studio;
- pruebas TC01–TC18;
- validación con los stakeholders.

## Lámina 2. Modelo en estrella

**Mensaje:** una fila por operación y dimensiones históricas que no mezclan operadores ni versiones de aeropuerto.

**Contenido:**
- Diagrama de la constelación: `fact_vuelos` y `fact_desvio_aterrizaje`, nueve dimensiones y agregados aditivos.
- SCD2 en aerolínea (EV fue Atlantic Southeast en 2011 y ExpressJet en 2015) y en aeropuerto (ATL cambia de `AirportSeqID` entre junio y julio de 2011).
- Seis dimensiones salen de las Get Lookup Table de BTS.

## Lámina 3. KPIs y poblaciones

**Mensaje:** cada tasa tiene su población y se calcula como cociente de sumas.

**Contenido:**
- **Poblaciones:** B = 66.794.655 y R = 65.347.021.
- **Valores 2011–2021:**
  - K03 puntualidad de llegada: 81,83 %
  - K05 cancelaciones: 1,93 %
  - K08 demora media: 12,19 min
  - K11 mediana de los retrasados: 38 min
- **Propuestos y validados contra SQL:** K12 puntualidad de salida 82,34 %; K16 causas (avión tardío 39,5 %, aerolínea 32,2 %).

## Lámina 4. Demostración del tablero

**Mensaje:** el tablero cubre los seis requisitos del enunciado.

**Recorrido sugerido (unos 90 segundos):**
1. **Resumen:** 2020 eleva K03 por encima del 90 % y K05 al 6 %.
2. **Aerolíneas:** Hawaiian es la más puntual y JetBlue la menos.
3. **Mapa:** ATL como origen y luego como destino, con valores distintos.
4. **Rankings:** EWR es el peor aeropuerto; arriba están los umbrales.
5. **Causas:** en 2020, el código D llega al 84 % de las cancelaciones, con su nota de contexto.

## Lámina 5. Validación y operación

**Mensaje:** lo que muestra el tablero coincide con el SQL y está aprobado.

**Contenido:**
- 38 controles de carga con diferencia 0.
- TC01–TC18: 18 de 18 aprobados; un defecto encontrado, corregido y verificado.
- Aprobación de Manuel, Mariano, Arturo y Luis, con las dos limitaciones aceptadas (K11 fijo, mapa con umbral).
- Operación: recarga antes del 9 de febrero de 2027, controles manuales y vuelta atrás documentada.

## Evidencia para la defensa

| Pregunta probable | Dónde está |
| --- | --- |
| ¿Por qué SCD2? | [01_modelo_dimensional.md](01_modelo_dimensional.md) y TC15–TC16 |
| ¿Cómo sé que los números están bien? | [07_ejecucion_tc.md](07_ejecucion_tc.md) y [conciliacion.sql](../looker/sql/conciliacion.sql) |
| ¿Por qué K11 no cambia con los filtros? | Una mediana no se combina desde agregados; [03](03_kpis_y_variables.md) |
| ¿Qué pasa si vencen las tablas? | [manual de operación](../looker/manual_operacion_tablero.docx) |
| ¿Quién validó? | [06_registro_validacion.md](06_registro_validacion.md) |
