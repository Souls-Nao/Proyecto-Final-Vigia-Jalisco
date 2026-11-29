# Arquitectura propuesta (versión 2)

> **Versión 2 · 12 de noviembre de 2026.** Se agregan la clasificación en dos pasos (real o falsa alarma y nivel de severidad) y el plan de ataque con varias brigadas por incendio. Sustituye a la versión 1 (18 oct), que priorizaba y asignaba una brigada por incendio.
> La propuesta multiagente original y por qué se descartó: [02_analisis_critico_propuesta_gemini.md](02_analisis_critico_propuesta_gemini.md).
> **Principio:** cada componente existe porque lo pide un objetivo particular. Si no se puede trazar a un OP, no entra.
> **Implementación simplificada (12 nov, decisiones D10 a D12):** los módulos de la sección 4 se implementan como **scripts numerados** en `scripts/` y como páginas en `web/`, sin paquete, pruebas con pytest ni CI. Las rutas se precalculan en Python y el navegador solo reparte brigadas. La estructura vigente está en `CONTEXTO_COMPLETO.md`, secciones 7, 8 y 14.

## 1. Vista general

```
                 ┌──── modo HISTÓRICO (núcleo: días de 2024–2025, datos precalculados)
                 │     modo EN VIVO (opcional, solo si sobra tiempo)
                 ▼
 NASA FIRMS ──► ingest ──► puntos de calor (Jalisco, UTM 13N)
                               │
                               ▼
                          cluster ──► incendios candidatos
                               │
 fuentes externas ────────► features ──► variables por incendio
 (localidades, vegetación,     │         (tamaño, intensidad, persistencia,
  áreas protegidas, clima)     │          cercanía a población, vegetación, clima)
                               ▼
                   ┌──── CLASIFICACIÓN (todo Jalisco) ────┐
                   │  classify:  ¿real o falsa alarma?    │
                   │  severity:  bajo · medio · alto ·    │
                   │             crítico                  │
                   └──────────────────┬───────────────────┘
                                      ▼
            ┌─────── PLAN DE ATAQUE (región piloto) ───────┐
 OSM +      │  response: recursos que pide cada nivel      │
 bases ───► │  routing:  tiempo de cada base al punto de   │
            │            acceso de cada incendio           │
            │  plan:     orden de atención + asignación    │
            │            de brigadas (varias por incendio) │
            └──────────────────────┬───────────────────────┘
                                   ▼
                    export ──► GeoJSON + plan.json ──► web (Leaflet, GitHub Pages)

 evaluate (fuera de línea) ──► corre todo sobre 2024–2025 y produce las tablas del OP4
```

Es un **pipeline de funciones puras**: cada etapa recibe datos y devuelve datos. Así se prueba cada etapa por separado, se intercambian métodos para compararlos y se reproduce cualquier día histórico.

## 2. Clasificación

### Paso A · ¿Incendio real o falsa alarma?

| Elemento | Decisión |
| --- | --- |
| Unidad | Incendio candidato (grupo de puntos de calor cercanos en espacio y tiempo) |
| Variables | Número de puntos, persistencia (cuántas pasadas de satélite lo detectan), intensidad (FRP máximo y total), confianza, detección diurna o nocturna, tipo de vegetación o uso de suelo (forestal frente a agrícola), cercanía a fuentes de calor fijas (puntos que aparecen todo el año en el mismo lugar), dentro de un área protegida |
| Etiquetas | Un candidato es **real** si coincide con un registro de CONAFOR (distancia y fecha dentro de una tolerancia fijada en OP1). Si no coincide se trata como **probable falsa alarma**. Limitación: CONAFOR no registra todo, así que las etiquetas tienen ruido y se declara. |
| Métodos a comparar | **Reglas** explícitas (referencia) frente a **bosque aleatorio** (*random forest*, scikit-learn) |
| Validación | Entrenar con 2024 y probar con 2025 (división temporal; no mezclar años) |

### Paso B · Nivel de severidad

| Elemento | Decisión |
| --- | --- |
| Niveles | Bajo, medio, alto y crítico (ver tabla en `docs/01`) |
| Variable objetivo | Superficie afectada que registró CONAFOR, agrupada en cuatro rangos. Los cortes se fijan en OP1 con los datos (por ejemplo, por cuartiles). |
| Variables | Las del paso A más cercanía y tamaño de la localidad más cercana, viento, humedad y temperatura al momento de la detección |
| Regla de seguridad | Un incendio a menos de cierta distancia de una localidad sube al menos a nivel alto, aunque sea pequeño. La distancia se fija en OP2. |
| Métodos a comparar | **Puntaje por reglas** (suma ponderada de variables) frente a **bosque aleatorio** |
| Validación | Matriz de confusión, exactitud y exactitud con tolerancia de ±1 nivel |

## 3. Plan de ataque (región piloto)

| Componente | Qué hace | Métodos |
| --- | --- | --- |
| `response` | Traduce cada nivel en recursos: número de brigadas terrestres, unidad con motobomba y recomendación de apoyo aéreo | Tabla de respuesta configurable (`config.py`) |
| `routing` | Tiempo de cada base al **punto de acceso** del incendio (nodo vial más cercano al perímetro), no al centro del fuego | Dijkstra (una corrida por base) frente a A*; mismo resultado, se compara el tiempo de cómputo |
| `plan` · orden | Si los recursos no alcanzan, decide qué incendios se atienden primero: primero el nivel, luego el tiempo de llegada | Ordenamiento por nivel y tiempo |
| `plan` · asignación | Reparte las brigadas disponibles. Un incendio que pide *k* brigadas aparece *k* veces en la matriz de costos; el costo es el tiempo de llegada multiplicado por un peso según el nivel | **Algoritmo húngaro** con columnas repetidas (`scipy.optimize.linear_sum_assignment`) frente a **voraz por nivel** y frente a **la más cercana en línea recta** |

**Salida para el coordinador:** por cada incendio, su clasificación (con las variables que la explican), los recursos recomendados, las brigadas asignadas con su tiempo de llegada y su ruta, y los incendios que quedan sin cubrir.

## 4. Archivos que implementan cada parte

| Archivo | Responsabilidad | OP |
| --- | --- | --- |
| `scripts/config.py` | Regiones (Jalisco y piloto), CRS, umbrales, tabla de respuesta; cada valor con su fuente | — |
| `scripts/01_descargar_firms.py` | Descarga y recorta los puntos de calor de FIRMS | OP1 |
| `scripts/02_preparar_conafor.py` | Limpia los registros de CONAFOR (etiquetas) | OP1 |
| `scripts/03_agrupar_incendios.py` | Agrupa puntos en incendios candidatos (DBSCAN espacio-temporal) | OP2, OP3 |
| `scripts/04_calcular_variables.py` | Calcula las variables de cada incendio con las fuentes externas | OP1, OP3 |
| `scripts/05_clasificar.py` | Paso A (real o falsa) y paso B (severidad), cada uno con `metodo="reglas"` y `metodo="bosque"` | OP2, OP3 |
| `scripts/06_rutas_region_piloto.py` | Red vial, punto de acceso, tiempos y rutas de cada base a cada incendio | OP3 |
| `scripts/07_exportar_web.py` | Escribe los JSON de `web/datos/` | OP3 |
| `scripts/08_evaluar.py` | Métricas de E1 a E3 | OP4 |
| `web/js/plan.js` | Demanda por nivel, orden de atención y asignación (`metodo="hungaro" \| "voraz" \| "cercana"`) en el navegador | OP2, OP3 |
| `web/*.html` | Mapa de incendios, plan de ataque, probar clasificación, resultados y acerca de | OP3 |

## 5. Fuentes externas

> Todas son públicas. Antes de usar cada una hay que confirmar que esté disponible, su licencia y su formato; si alguna falla, se aplica el plan B.

| Fuente | Qué aporta | Plan B |
| --- | --- | --- |
| **NASA FIRMS** (VIIRS 375 m, MODIS 1 km). Requiere `FIRMS_MAP_KEY` gratuita | Puntos de calor, intensidad (FRP), confianza | — (indispensable) |
| **Registros de incendios de CONAFOR** 2024–2025 | Etiquetas para entrenar y validar: ubicación, fecha y superficie afectada | Si no hay coordenadas, usar solo los que traen municipio y predio; si no hay superficie, usar el producto de área quemada MODIS como referencia de tamaño |
| **INEGI · localidades** (Marco Geoestadístico) | Cercanía a población y tamaño de la localidad | — |
| **INEGI · uso de suelo y vegetación** | Forestal frente a agrícola; tipo de vegetación | Usar la clasificación de cobertura de OpenStreetMap |
| **Áreas naturales protegidas** (CONANP, SEMADET) | Si el incendio está dentro o cerca | — |
| **Clima** (servicio meteorológico con histórico gratuito, por ejemplo Open-Meteo; verificar) | Viento, humedad y temperatura | Usar solo variables del satélite y declararlo |
| **OpenStreetMap** vía OSMnx (solo región piloto) | Red de caminos | — |
| **Bases de brigadas** | Origen de los recursos | Bases hipotéticas documentadas como supuesto |

**Regiones:** Jalisco completo para la clasificación; región piloto `W -103.90, S 20.40, E -103.15, N 20.95` (La Primavera y el AMG) para el plan de ataque. CRS de trabajo **EPSG:32613**.

## 6. Stack

| Capa | Herramienta |
| --- | --- |
| Lenguaje | Python 3.12 (scripts numerados) |
| Datos | pandas, GeoPandas, Shapely, pyproj |
| Algoritmos | scikit-learn (DBSCAN y bosque aleatorio), NetworkX + OSMnx (rutas), SciPy (húngaro en Python, solo para pruebas y evaluación) |
| Almacenamiento | Archivos CSV en `datos/` y JSON en `web/datos/` |
| Web | HTML + CSS + JavaScript plano + Leaflet 1.9.4, publicado en GitHub Pages (repositorio público) |
| Pruebas | Scripts con `assert` en `pruebas/` |

## 7. Contrato de datos (simplificado)

```text
Hotspot   : id, lat, lon, x, y, acq_datetime, satellite, confidence(0–1), frp, daynight
Fire      : fire_id, hotspot_ids[], geometry, centroid, first_seen, last_seen,
            features{...}, is_real(bool), p_real(0–1), level(bajo|medio|alto|critico),
            level_reasons[]
Demand    : fire_id, level, brigades_needed, pump_unit(bool), request_air(bool)
Brigade   : brigade_id, base_name, lat, lon, kind(terrestre|motobomba), available
Assignment: brigade_id, fire_id, access_point, route, eta_min, method
Plan      : generated_at, mode(live|sim), sim_datetime?, fires[], demands[],
            assignments[], uncovered[], runtime_ms{...}
```

## 8. Decisiones de diseño registradas

| # | Decisión | Alternativa descartada | Razón |
| --- | --- | --- | --- |
| D1 | Pipeline + cron | Bus de eventos | Los datos llegan cada pocas horas |
| D2 | Archivos en lugar de base de datos | PostGIS | Volumen pequeño y hosting gratuito |
| D3 | Ruta al **punto de acceso** | Buffer que bloquea 500 m | El buffer hacía inalcanzable el destino |
| D4 | Modelos verificables (reglas y bosque aleatorio) | LLM que decide | Se pueden medir y reproducir |
| D5 | Cobertura mixta: clasificación estatal, plan en región piloto | Todo piloto o todo estatal | Muchos casos para validar la clasificación sin el costo de rutas estatales |
| D6 | Web estática en Pages | Servidor | Costo cero y URL pública |
| D7 | Clasificación en dos pasos (real y severidad) | Un solo índice de prioridad | Cada paso se valida por separado contra CONAFOR |
| D8 | Varias brigadas por incendio con columnas repetidas en el húngaro | Una brigada por incendio | Un incendio grave necesita más recursos |
| D9 | Entrenar con 2024 y probar con 2025 | Mezclar años al azar | Evita resultados optimistas por fuga de información |
