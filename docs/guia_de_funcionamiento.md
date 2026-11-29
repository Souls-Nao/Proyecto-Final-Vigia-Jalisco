# Cómo funciona Vigía Jalisco: de un punto de calor a un incendio clasificado en el mapa

> **Guía explicativa del proyecto, con el estado al domingo 15 de noviembre de 2026.**
> Cubre todo lo entregado del jueves 12 al domingo 15: la descarga de los datos, su limpieza, el agrupamiento con DBSCAN, las variables, las etiquetas de CONAFOR, la clasificación por reglas y el mapa web.
> No cubre lo que llegó después (rutas, plan de ataque y reparto de brigadas).
> Está escrita para que **cualquier persona, aunque no haya visto el código**, entienda punto por punto cómo un renglón de texto de un satélite termina como un círculo de color en un mapa, clasificado automáticamente.

---

## Índice

1. [La idea en una página](#1-la-idea-en-una-página)
2. [Conceptos que hay que tener claros antes de empezar](#2-conceptos-que-hay-que-tener-claros-antes-de-empezar)
3. [Un incendio real, de principio a fin](#3-un-incendio-real-de-principio-a-fin)
4. [Las fuentes de datos](#4-las-fuentes-de-datos)
5. [Cómo está organizado el proyecto](#5-cómo-está-organizado-el-proyecto)
6. [Cada archivo de Python, explicado](#6-cada-archivo-de-python-explicado)
7. [Las pruebas](#7-las-pruebas)
8. [El sitio web: cómo un archivo de datos se vuelve un mapa](#8-el-sitio-web-cómo-un-archivo-de-datos-se-vuelve-un-mapa)
9. [Los números de la corrida completa](#9-los-números-de-la-corrida-completa)
10. [Qué tan bien funciona y qué no resuelve todavía](#10-qué-tan-bien-funciona-y-qué-no-resuelve-todavía)
11. [Cómo correrlo uno mismo](#11-cómo-correrlo-uno-mismo)
12. [Glosario](#12-glosario)

---

## 1. La idea en una página

### El problema

Varios satélites de la NASA pasan sobre México todos los días y detectan **lugares más calientes de lo normal**. Cada detección es un **punto de calor**: un renglón de texto con una latitud, una longitud, una fecha, una hora y qué tan intenso es el calor.

Un coordinador de incendios que recibe esos puntos tiene tres problemas:

1. **Un incendio produce muchos puntos.** Un incendio mediano puede generar 6, 20 o 800 puntos a lo largo de varias horas o días. Ver 800 puntos no es ver 800 incendios.
2. **No todo punto de calor es un incendio forestal.** Hay quemas agrícolas, fábricas, ladrilleras y otros lugares que siempre están calientes.
3. **No todos los incendios son igual de graves.** Hay que saber cuáles atender primero.

### Lo que hace la herramienta, en cinco pasos

```
  1. OBTENER          2. ORGANIZAR          3. AGRUPAR             4. DESCRIBIR Y        5. MOSTRAR
                                               (DBSCAN)                CLASIFICAR
 ┌────────────┐     ┌──────────────┐      ┌────────────────┐     ┌─────────────────┐   ┌──────────────┐
 │ Satélites  │     │ Solo Jalisco │      │ Puntos cercanos│     │ ¿Es real?       │   │ Círculos de  │
 │ NASA FIRMS │ ──▶ │ hora local   │ ──▶  │ en distancia y │ ──▶ │ ¿Qué tan grave? │──▶│ colores en   │
 │ + CONAFOR  │     │ en metros    │      │ tiempo = un    │     │ ¿Por qué?       │   │ un mapa web  │
 │ + INEGI... │     │ en español   │      │ incendio       │     │                 │   │              │
 └────────────┘     └──────────────┘      └────────────────┘     └─────────────────┘   └──────────────┘
  752,411 puntos      44,662 puntos         14,118 incendios        1,679 reales          un archivo
  de todo México      en Jalisco            candidatos              con su nivel          por año
  (2024 y 2025)
```

Cada paso es un **script de Python numerado** que lee lo que dejó el anterior y escribe un archivo nuevo. Al final, un script convierte el resultado en un archivo que el navegador entiende, y una página web lo dibuja.

### Lo más importante para entender el proyecto

- **Todo el trabajo pesado se hace antes, en Python, en la computadora del equipo.** El sitio web no calcula nada difícil: solo lee un archivo ya preparado, filtra por día y dibuja.
- **Cada paso deja un archivo que se puede abrir y revisar** (con Excel, con el Bloc de notas o con el navegador). No hay nada escondido.
- **Las reglas se ajustaron con los datos de 2024 y se prueban con los de 2025.** Nunca se mezclan los años, para que la prueba sea honesta.
- **La herramienta recomienda; no envía alertas** ni contacta a nadie.

---

## 2. Conceptos que hay que tener claros antes de empezar

### 2.1 Punto de calor

Una detección de un satélite: “en este lugar, a esta hora, había algo más caliente que su alrededor”. No dice qué era. Puede ser un incendio forestal, una quema de rastrojo o una chimenea industrial.

### 2.2 Satélite, sensor y pasada

- Se usan dos sensores: **VIIRS** (en el satélite Suomi NPP) y **MODIS** (en los satélites Terra y Aqua).
- VIIRS ve cuadritos (píxeles) de **375 m**; MODIS, de **1 km**. Por eso un mismo fuego puede aparecer como varios puntos, uno por cada cuadrito caliente.
- Cada satélite da una vuelta a la Tierra en unos **100 minutos** y pasa sobre Jalisco pocas veces al día. Cada vez que pasa es una **pasada**. Todos los puntos que detecta en una pasada tienen la misma hora.

### 2.3 FRP (intensidad)

*Fire Radiative Power*: cuánta energía emite el fuego, en **megawatts (MW)**. La mitad de los puntos de Jalisco tiene 6.9 MW o menos; el más fuerte tuvo 2,186.5 MW.

### 2.4 Coordenadas en grados y en metros

- Los satélites dan la ubicación en **latitud y longitud** (grados). Así también la necesita el mapa web. Su nombre técnico es **EPSG:4326**.
- Pero con grados **no se pueden medir distancias fácilmente**: un grado de longitud no mide lo mismo en todos lados.
- Por eso, para medir distancias, cada punto se convierte a **metros** con el sistema **UTM zona 13 norte (EPSG:32613)**, que cubre casi todo Jalisco. En ese sistema cada punto tiene una `x` (metros hacia el este) y una `y` (metros hacia el norte), y la distancia entre dos puntos es la de la escuela: la raíz de (diferencia en x)² + (diferencia en y)².

Regla del proyecto: **se trabaja en metros y se le entrega al mapa en grados.**

### 2.5 Hora universal y hora local

FIRMS da la hora en **tiempo universal (UTC)**. Jalisco va **6 horas atrás** todo el año (no hay horario de verano desde 2022). Una detección a las 19:26 UTC fue a la 1:26 de la tarde en Jalisco. Se guardan las dos, porque CONAFOR anota sus fechas en hora local.

### 2.6 Formatos de archivo

| Formato | Qué es | Dónde se usa |
| --- | --- | --- |
| **CSV** | Una tabla en texto: una fila por renglón y las columnas separadas por comas. Se abre con Excel. | Casi todos los datos intermedios |
| **GeoJSON** | Texto que guarda **figuras** (puntos, polígonos) con sus datos. | El contorno de Jalisco y las áreas quemadas de CONAFOR |
| **Shapefile en .zip** | Formato clásico de mapas; varios archivos dentro de un .zip. | Vegetación y áreas protegidas |
| **JSON** | Texto con listas y “fichas” (diccionarios). Es el formato que entiende JavaScript. | Los datos que lee el sitio web |

### 2.7 Tabla en Python (DataFrame)

Los scripts usan la librería **pandas**, que guarda una tabla en memoria (un *DataFrame*). Con ella se filtra (“solo los de Jalisco”), se agrupa (“por incendio”) y se resume (“el máximo de cada grupo”) en una línea. **geopandas** es lo mismo pero con una columna de figuras, y sabe responder preguntas como “¿este punto cae dentro de este polígono?”.

### 2.8 Cruce espacial

Pegar a cada elemento de una tabla el dato de otra tabla **según dónde está**. Ejemplo: a cada incendio se le pega el tipo de vegetación del polígono en el que cae. En geopandas se llama `sjoin` (unir por espacio) y `sjoin_nearest` (unir con el más cercano).

### 2.9 Etiqueta, ajuste y prueba

- Una **etiqueta** es la “respuesta correcta” conocida: aquí, si un incendio candidato coincide con un incendio que **CONAFOR registró** y de qué tamaño fue.
- Las reglas se **ajustan** mirando solo 2024, y se **prueban** con 2025, que las reglas nunca “vieron”. Si funcionan en 2025, no fue suerte de memorizar 2024.

---

## 3. Un incendio real, de principio a fin

Antes de explicar archivo por archivo, sigamos **un incendio de verdad** por toda la herramienta. Es el incendio **2025-2978**: el 18 de abril de 2025, en Tlajomulco de Zúñiga, dentro de la región piloto.

### Paso 1 · Así llega del satélite (texto puro)

En el archivo de FIRMS de México 2025 hay 276,921 renglones de VIIRS y 64,966 de MODIS. Entre ellos están estos seis (tal cual vienen):

```
latitude,longitude,bright_ti4,scan,track,acq_date,acq_time,satellite,instrument,confidence,version,bright_ti5,frp,daynight,type
20.50533,-103.44323,367.0,0.4,0.6,2025-04-18,1926,N,VIIRS,h,2,314.06,21.76,D,0
20.50379,-103.45031,367.0,0.4,0.6,2025-04-18,1926,N,VIIRS,h,2,307.04,36.52,D,0
20.50456,-103.44675,353.09,0.4,0.6,2025-04-18,1926,N,VIIRS,n,2,310.71,36.52,D,0
20.51048,-103.44585,340.47,0.4,0.6,2025-04-18,1926,N,VIIRS,n,2,303.79,21.76,D,0

latitude,longitude,brightness,scan,track,acq_date,acq_time,satellite,instrument,confidence,version,bright_t31,frp,daynight,type
20.502,-103.4594,331.4,1.5,1.2,2025-04-18,2135,Aqua,MODIS,72,61.03,314.0,18.4,D,0
20.5037,-103.4457,344.3,1.5,1.2,2025-04-18,2135,Aqua,MODIS,89,61.03,316.2,55.6,D,0
```

Cómo se lee el primero: en la latitud 20.50533, longitud −103.44323, el 18 de abril de 2025 a las **19:26 UTC**, el satélite **N** (Suomi NPP) con el sensor **VIIRS** detectó calor con confianza **h** (alta), intensidad **21.76 MW**, de **día** (D), tipo **0** (vegetación).

Hasta aquí son **seis renglones sueltos**. Nadie ha dicho que sean el mismo incendio.

### Paso 2 · Organizado (script 01)

El script 01 se queda solo con los puntos de Jalisco, les pone nombres en español, calcula la hora local, pone la confianza en una sola escala de 0 a 1 y agrega la posición en metros. Los mismos seis puntos quedan así en `puntos_calor_jalisco.csv`:

| # | Hora local | Sensor | Satélite | Confianza | FRP (MW) | x (m) | y (m) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P1 | 18 abr 13:26 | VIIRS | N | 0.90 | 21.76 | 662,335.5 | 2,268,175.4 |
| P2 | 18 abr 13:26 | VIIRS | N | 0.90 | 36.52 | 661,598.7 | 2,267,997.9 |
| P3 | 18 abr 13:26 | VIIRS | N | 0.55 | 36.52 | 661,969.2 | 2,268,086.7 |
| P4 | 18 abr 13:26 | VIIRS | N | 0.55 | 21.76 | 662,056.8 | 2,268,742.9 |
| P5 | 18 abr 15:35 | MODIS | Aqua | 0.72 | 18.40 | 660,652.5 | 2,267,790.8 |
| P6 | 18 abr 15:35 | MODIS | Aqua | 0.89 | 55.60 | 662,079.6 | 2,267,992.5 |

Fíjate: la confianza “h” se volvió 0.90, la “n” 0.55 y el “72” de MODIS 0.72. Las 19:26 UTC son las 13:26 en Jalisco.

### Paso 3 · Agrupado en un incendio (script 03, DBSCAN)

DBSCAN mide la distancia entre cada par de puntos, contando **también el tiempo** (cada hora vale 20.8 m; la sección 6.5 explica por qué). Distancias en metros entre los seis:

|  | P1 | P2 | P3 | P4 | P5 | P6 |
| --- | --- | --- | --- | --- | --- | --- |
| **P1** | — | 758 | 377 | 632 | 1,727 | 318 |
| **P2** | 758 | — | 381 | 875 | **970** | 483 |
| **P3** | 377 | 381 | — | 662 | 1,350 | 152 |
| **P4** | 632 | 875 | 662 | — | 1,697 | 752 |
| **P5** | 1,727 | **970** | 1,350 | 1,697 | — | 1,441 |
| **P6** | 318 | 483 | 152 | 752 | 1,441 | — |

La regla es: **dos puntos a 1,000 o menos quedan unidos**. P1, P2, P3, P4 y P6 están todos a menos de 1,000 entre sí. P5 está lejos de casi todos, **pero está a 970 de P2**, así que también entra: queda unido **a través de P2**. Resultado: los seis puntos son **un solo incendio**, al que se le pone el identificador `2025-2978` (año y número por orden de inicio).

```
   P4 ──632── P1 ──318── P6 ──152── P3 ──381── P2 ──970── P5

   Una de las cadenas que une a los seis (distancias en metros).
   P5 está a 1.7 km de P1, pero entra al incendio porque está a
   970 de P2, y P2 ya es parte del incendio.
```

En `incendios_candidatos.csv` queda **una sola fila**: empezó el 18 de abril a las 13:26, terminó a las 15:35, tiene 6 puntos, y su centro (el promedio de los seis) está en 20.50498, −103.44854.

### Paso 4 · Descrito con variables (script 04)

Se calculan sus características:

| Variable | Valor | De dónde sale |
| --- | --- | --- |
| `n_puntos` | 6 | Cuántos puntos tiene |
| `n_pasadas` | 2 | Una pasada de Suomi NPP (13:26) y una de Aqua (15:35) |
| `duracion_horas` | 2.2 | De 13:26 a 15:35 |
| `frp_max` | 55.6 MW | El punto más intenso (P6) |
| `confianza_media` | 0.75 | Promedio de 0.90, 0.90, 0.55, 0.55, 0.72 y 0.89 |
| `fuente_fija` | 0 (no) | En ese cuadro de 1 km hubo calor solo en 2 meses del año |
| `nombre_localidad` | Los Abedules [Fraccionamiento] | La localidad de 100 habitantes o más más cercana (9,009 hab.) |
| `dist_localidad_km` | 1.70 | Distancia a esa localidad |
| `vegetacion` / `es_forestal` | Bosque de encino / 1 (sí) | Mapa de vegetación del INEGI |
| `en_area_protegida` | 0 (no) | Mapa de áreas protegidas federales |
| `en_piloto` | 1 (sí) | Su centro cae en la región piloto |

### Paso 5 · Comparado con CONAFOR (script 04b)

CONAFOR registró el incendio **25-14-1077**: Tlajomulco de Zúñiga, empezó y se apagó el 18 de abril de 2025, **81.97 hectáreas**. El centro de nuestro incendio cae **dentro** del polígono quemado que dibujó CONAFOR, y las fechas coinciden. Etiqueta: **coincide**, y como 81.97 ha está entre 30 y 100, su **nivel real es medio**.

> Este dato se usa solo para **medir** qué tan bien clasifica la herramienta. La clasificación del paso siguiente **no lo mira**.

### Paso 6 · Clasificado (script 05)

**Paso A, ¿es real?** Se revisan las reglas en orden:

1. ¿Es fuente fija? No → sigue.
2. ¿Terreno forestal **y** visto en 2 o más pasadas? Bosque de encino y 2 pasadas → **sí: incendio real**.

**Paso B, ¿qué tan grave?** Se suman puntos:

| Condición | ¿Se cumple? | Suma |
| --- | --- | --- |
| 5 o más puntos de calor (15: +2, 40: +3) | 6 puntos | +1 |
| Intensidad de 30 MW o más (100: +2) | 55.6 MW | +1 |
| Duró 24 horas o más | 2.2 horas | 0 |
| Dentro de un área protegida | No | 0 |
| A 4 km o más de una localidad | 1.70 km | 0 |
| **Puntaje** | | **2** |

Con 2 puntos el nivel es **medio** (0 bajo; 1 o 2 medio; 3 o 4 alto; 5 o más crítico). La regla de seguridad (a menos de 1 km de una localidad sube a alto) no aplica: está a 1.70 km.

Resultado: **incendio real, nivel medio**, que es justo el nivel real que dio CONAFOR. Las razones quedan escritas en palabras:

```
Terreno forestal (Bosque de encino) y visto en 2 pasadas de satélite | 6 puntos de calor (+1) | Intensidad máxima de 56 MW (+1)
```

### Paso 7 · Preparado para la web (script 07)

El script 07 copia solo lo que el mapa necesita al archivo `web/datos/incendios_2025.json`. El incendio queda así:

```json
{
  "id": "2025-2978",
  "inicio": "2025-04-18T13:26",
  "fin": "2025-04-18T15:35",
  "lat": 20.505,
  "lon": -103.4485,
  "n_puntos": 6,
  "n_pasadas": 2,
  "frp_max": 55.6,
  "es_real": true,
  "prob_real": 0.36,
  "nivel": "medio",
  "razones": [
    "Terreno forestal (Bosque de encino) y visto en 2 pasadas de satélite",
    "6 puntos de calor (+1)",
    "Intensidad máxima de 56 MW (+1)"
  ],
  "en_piloto": true,
  "conafor": { "coincide": true, "superficie_ha": 81.97 }
}
```

### Paso 8 · Dibujado en el mapa (navegador)

Cuando alguien abre el sitio, elige 2025 y el 18 de abril:

1. El navegador baja `incendios_2025.json` (7,089 incendios).
2. `mapa.js` se queda con los que estaban activos ese día: **53** (14 reales y 39 probables falsas alarmas).
3. Por cada uno dibuja un círculo en su latitud y longitud. El nuestro es real y medio: **círculo amarillo** (`#f2c200`) de radio 8. Las falsas alarmas van en gris y más chicas.
4. Al hacer clic aparece la ficha: “Incendio real · nivel medio”, sus fechas, “6 puntos de calor · 2 pasadas · hasta 55.6 MW”, las tres razones, “De los casos parecidos de 2024, el 36 % coincidió con un registro de CONAFOR” y “Coincide con un incendio registrado por CONAFOR: 81.97 ha”.

**Eso es todo el viaje: seis renglones de texto → seis puntos ordenados → un incendio → once variables → una etiqueta → una clasificación con razones → una ficha JSON → un círculo amarillo en el mapa.**

---

## 4. Las fuentes de datos

Todas son **públicas y gratuitas**. Ninguna pide clave.

| Clave | Fuente | Qué aporta | Formato | Lo baja |
| --- | --- | --- | --- | --- |
| F1 | **NASA FIRMS**: archivos anuales de México | Los puntos de calor de VIIRS y MODIS, 2024 y 2025 | CSV | Script 01 |
| — | **INEGI**: Marco Geoestadístico | El contorno oficial de Jalisco | GeoJSON | Script 01 |
| F2 | **CONAFOR**: Concentrado Nacional de Polígonos de Incendios Forestales (servidor IDEFOR) | Los incendios que CONAFOR registró en Jalisco: polígono quemado, fechas, hectáreas, causa | GeoJSON (pedido por WFS) | Script 02 |
| F3 | **INEGI**: catálogo de localidades | 10,332 localidades de Jalisco con ubicación y población (Censo 2020) | JSON del servicio | Script 02b |
| F4 | **INEGI**: Uso del suelo y vegetación, Serie VII (bajado del geoportal de CONABIO) | El tipo de vegetación de cada lugar | Shapefile en .zip (317 MB) | Script 02b |
| F5 | **CONANP**: Áreas naturales protegidas federales (bajado del geoportal de CONABIO) | Si un lugar está en un área protegida | Shapefile en .zip (6 MB) | Script 02b |

Dos cosas que pasaron y conviene saber:

- **El servidor de CONAFOR (IDEFOR) dejó de responder** el 12 y 13 de noviembre. Los registros de incendios ya se habían bajado, pero la vegetación y las áreas protegidas se tuvieron que bajar de **CONABIO**, que publica las mismas capas oficiales.
- Por eso las áreas protegidas son **solo las federales** (24 en Jalisco y su borde, como La Primavera, Sierra de Manantlán y Sierra de Quila). Faltan las estatales y municipales.

Las URL exactas de todas las fuentes están en `scripts/config.py`.

---

## 5. Cómo está organizado el proyecto

### 5.1 Carpetas (estado al domingo 15)

```
vigia-jalisco/
├── index.html                   Redirige al sitio web (necesario para GitHub Pages)
├── requirements.txt             Lista de librerías de Python que hay que instalar
├── .gitignore                   Qué NO se sube a GitHub (datos crudos, claves)
├── scripts/                     Los programas de Python, numerados en el orden en que se corren
│   ├── config.py                Todos los números, carpetas y direcciones en un solo lugar
│   ├── 01_descargar_firms.py    Puntos de calor
│   ├── 02_preparar_conafor.py   Incendios registrados por CONAFOR
│   ├── 02b_fuentes_complementarias.py   Localidades, vegetación y áreas protegidas
│   ├── 03_agrupar_incendios.py  DBSCAN: puntos → incendios candidatos
│   ├── 04_calcular_variables.py Características de cada incendio
│   ├── 04b_etiquetar.py         Cruce con CONAFOR (la "respuesta correcta")
│   ├── 05_clasificar.py         Reglas: ¿real? ¿qué nivel? ¿por qué?
│   └── 07_exportar_web.py       Tabla → archivos JSON para el sitio
├── pruebas/                     Comprobaciones con casos hechos a mano
│   ├── probar_agrupamiento.py
│   └── probar_clasificacion.py
├── datos/
│   ├── crudos/                  Descargas tal cual (pesadas; NO se suben)
│   ├── referencia/              Archivos pequeños de apoyo (contorno de Jalisco, localidades)
│   └── procesados/              Las tablas que va dejando cada script
├── web/                         El sitio
│   ├── index.html               Página del mapa
│   ├── acerca.html              Página "Acerca de"
│   ├── css/estilos.css          Colores, tamaños y acomodo
│   ├── js/comun.js              Funciones que comparten las páginas
│   ├── js/mapa.js               El mapa y sus controles
│   └── datos/incendios_2024.json, incendios_2025.json
├── reportes/analisis_datos.md   Análisis de los datos y resultados
└── docs/                        Planteamiento, arquitectura, modelo de decisión, esta guía
```

> **¿Por qué no hay un script 06?** El número está apartado para las rutas de la región piloto, que se hicieron después del domingo. El 07 ya existía porque el mapa lo necesitaba.

### 5.2 La cadena de archivos

Cada script lee archivos y escribe uno nuevo. Esta es la cadena completa:

```
INTERNET                         SCRIPT                        ARCHIVO QUE DEJA
─────────                        ──────                        ────────────────
FIRMS (4 CSV de México) ──┐
INEGI (contorno Jalisco) ─┴──▶  01_descargar_firms  ──▶  procesados/puntos_calor_jalisco.csv  (44,662 puntos)
                                                          referencia/jalisco.geojson

CONAFOR / IDEFOR ─────────────▶ 02_preparar_conafor ──▶  procesados/incendios_conafor_jalisco.csv      (1,869)
                                                          procesados/incendios_conafor_jalisco.geojson  (polígonos)

INEGI localidades ────────┐
CONABIO vegetación ───────┼──▶ 02b_fuentes_compl.  ──▶  referencia/localidades_jalisco.csv  (10,332)
CONABIO áreas protegidas ─┘                               crudos/conabio/*.zip

puntos_calor_jalisco.csv ─────▶ 03_agrupar_incendios ─▶  procesados/puntos_agrupados.csv     (cada punto con su incendio)
                                                          procesados/incendios_candidatos.csv (14,118)

puntos_agrupados + candidatos
+ localidades + vegetación ───▶ 04_calcular_variables ─▶ procesados/incendios_variables.csv
+ áreas protegidas

incendios_variables
+ polígonos de CONAFOR ───────▶ 04b_etiquetar ────────▶  procesados/incendios_etiquetados.csv

incendios_etiquetados ────────▶ 05_clasificar ────────▶  procesados/incendios_clasificados.csv

incendios_clasificados ───────▶ 07_exportar_web ──────▶  web/datos/incendios_2024.json, incendios_2025.json

incendios_2025.json ──────────▶ navegador (mapa.js) ──▶  círculos en el mapa
```

### 5.3 Reglas con las que está escrito el código

- **Todo en español**, incluso los nombres de variables y funciones (sin acentos ni ñ, porque Python y JavaScript los manejan mal en nombres).
- **Funciones cortas**, cada una hace una sola cosa y tiene una línea que dice qué hace.
- **Cada archivo empieza con un encabezado** que dice qué hace, qué lee, qué escribe y cómo se corre.
- **Ningún número va escondido en el código**: todos están en `config.py` con un comentario de dónde salió.
- **Cada script se puede volver a correr** sin romper nada: si un archivo ya está descargado, no lo vuelve a bajar.

---

## 6. Cada archivo de Python, explicado

### 6.1 `scripts/config.py` · el tablero de control

**Qué es:** un archivo que no procesa datos. Guarda en un solo lugar todo lo que los demás scripts necesitan saber. Cada script empieza con `import config` y usa, por ejemplo, `config.DISTANCIA_MAXIMA_M`.

**Por qué existe:** si mañana el equipo decide que el radio de agrupamiento debe ser 1,500 m en lugar de 1,000, se cambia **un número en un archivo** y todo el proyecto lo respeta. Y como cada número trae su justificación, cualquiera puede preguntar “¿por qué 1,000?” y la respuesta está escrita al lado.

**Qué contiene, por secciones:**

| Sección | Ejemplos | Para qué |
| --- | --- | --- |
| 1. Años | `ANIO_ENTRENAMIENTO = 2024`, `ANIO_PRUEBA = 2025` | Separar ajuste y prueba |
| 2. Coordenadas | `CRS_GRADOS = "EPSG:4326"`, `CRS_METROS = "EPSG:32613"` | Grados para la web, metros para medir |
| 3. Regiones | Caja de Jalisco (−105.75 a −101.45, 18.87 a 22.80); caja de la región piloto; diferencia horaria de −6 h | Recortes rápidos |
| 4. Carpetas y archivos | `ARCHIVO_PUNTOS_CALOR`, `ARCHIVO_CANDIDATOS`… | Que todos los scripts sepan dónde leer y escribir |
| 5 y 6. Fuentes | Direcciones de FIRMS, CONAFOR, INEGI y CONABIO; la tabla de confianza de VIIRS (`l` 0.15, `n` 0.55, `h` 0.90) | Descargas |
| 7. Agrupamiento | `DISTANCIA_MAXIMA_M = 1000`, `VENTANA_HORAS = 48`, `METROS_POR_HORA` | DBSCAN |
| 8. Variables | `MINUTOS_MISMA_PASADA = 30`, `POBLACION_MINIMA_LOCALIDAD = 100`, `MESES_FUENTE_FIJA = 6` | Script 04 |
| 9. Etiquetas | `TOLERANCIA_KM = 1`, `TOLERANCIA_DIAS = 2`, `CORTES_SEVERIDAD_HA = [30, 100, 600]` | Script 04b |
| 10 y 11. Reglas | `PASADAS_MINIMAS_REAL = 2`, `PUNTOS_MINIMOS_REAL = 15`, `PUNTOS_SEVERIDAD`, `FRP_SEVERIDAD`, `DISTANCIA_SEGURIDAD_KM = 1`… | Script 05 |

**Si se corre solo** (`python scripts/config.py`), revisa que las cajas tengan sentido, crea las carpetas de datos que falten y muestra la configuración.

**Un detalle técnico:** la línea `sys.stdout.reconfigure(encoding="utf-8")` hace que los acentos se vean bien en cualquier terminal de Windows. Como todos los scripts importan `config`, basta ponerla aquí.

---

### 6.2 `scripts/01_descargar_firms.py` · obtener los puntos de calor

**Lee:** internet (4 archivos de FIRMS y el contorno de Jalisco del INEGI).
**Escribe:** `datos/crudos/firms/*.csv` (las descargas tal cual), `datos/referencia/jalisco.geojson` y `datos/procesados/puntos_calor_jalisco.csv`.

**Qué hace, paso por paso:**

1. **Descarga el contorno de Jalisco** del INEGI (`descargar_archivo`). Si ya estaba en la computadora, no lo vuelve a bajar.
2. **Descarga los 4 archivos de FIRMS**: VIIRS 2024, VIIRS 2025, MODIS 2024 y MODIS 2025. Cada uno trae **todo México** (entre 65 mil y 330 mil renglones).
3. **Primer recorte, rápido** (`leer_puntos`): se queda solo con los puntos dentro de la **caja** rectangular de Jalisco. Es una comparación de números (¿la longitud está entre −105.75 y −101.45?), muy rápida, que quita la mayor parte de México.
   - Detalle: la hora se lee como texto, porque “0739” (7:39) leída como número perdería el cero y sería 739.
4. **Ordena las columnas** (`ordenar_columnas`): cambia los nombres de FIRMS por nombres en español, une fecha y hora en un solo dato (`fecha_hora_utc`), calcula la hora local (−6 h) y pone la confianza en una sola escala (`normalizar_confianza`):
   - MODIS la da de 0 a 100 → se divide entre 100.
   - VIIRS la da como letra → se traduce con la tabla de `config` (baja 0.15, nominal 0.55, alta 0.90). Son los puntos medios de los rangos que MODIS usa para esas mismas clases.
   - Se descartan columnas que no se usan (brillo, tamaño del píxel, versión).
5. **Segundo recorte, fino** (`recortar_a_jalisco`): la caja incluye pedazos de Nayarit, Zacatecas, Michoacán, etc. Ahora se pregunta, punto por punto, **¿cae dentro del polígono oficial de Jalisco?** Esto se hace con un cruce espacial (`gpd.sjoin(..., predicate="within")`).
6. **Agrega las coordenadas en metros** (`x`, `y`) convirtiendo a EPSG:32613.
7. **Ordena por hora y guarda** `puntos_calor_jalisco.csv`.

**Columnas que quedan:**

| Columna | Significado |
| --- | --- |
| `lat`, `lon` | Ubicación en grados |
| `fecha_hora_utc`, `fecha_hora_local` | Cuándo se detectó |
| `anio` | 2024 o 2025 |
| `sensor`, `satelite` | viirs-snpp o modis; N, Terra o Aqua |
| `confianza` | De 0 a 1 |
| `frp` | Intensidad en MW |
| `dia_noche` | D o N |
| `tipo_fuente` | 0 vegetación, 1 volcán, 2 fuente fija en tierra, 3 sobre el mar |
| `x`, `y` | Ubicación en metros |

**Resultado:** de 752,411 renglones de todo México quedan **44,662 puntos en Jalisco** (23,281 en 2024 y 21,381 en 2025). El 88 % cae de marzo a junio, la temporada de estiaje.

---

### 6.3 `scripts/02_preparar_conafor.py` · obtener los incendios registrados

**Lee:** internet (el servidor IDEFOR de CONAFOR).
**Escribe:** `datos/crudos/conafor/*.geojson`, `datos/procesados/incendios_conafor_jalisco.csv` y `incendios_conafor_jalisco.geojson`.

**Para qué sirve:** CONAFOR es la institución que registra los incendios forestales que atendió: dónde (el polígono del área quemada), cuándo empezó, cuándo se apagó (“liquidó”) y cuántas hectáreas quemó. **Es la “respuesta correcta” contra la que se compara la herramienta.**

**Qué hace:**

1. **Pide los datos al servidor** (`descargar_capa`) con un protocolo estándar de mapas llamado **WFS**. En la petición va un filtro, `ESTADO='Jalisco'`, para que el servidor mande solo Jalisco. Hay una capa por año.
2. **Limpia** (`limpiar_incendios`):
   - Repara polígonos mal dibujados (`make_valid`): a veces el contorno se cruza consigo mismo y eso rompe los cálculos.
   - Calcula el **centro** de cada polígono (en metros y en grados).
   - Cambia los nombres de columnas de CONAFOR (`CLAVEINC`, `FECHAINIC`, `FECHALIQ`, `AREA_HA`…) por nombres claros (`id_conafor`, `fecha_inicio`, `fecha_fin`, `superficie_ha`…).
   - Calcula la duración en días.
   - Cambia “N/A” por “ninguna” en el área protegida, porque pandas confunde “N/A” con un dato vacío.
3. **Guarda dos archivos:**
   - Una **tabla** (CSV) con todos los datos, sin la figura.
   - Los **polígonos** (GeoJSON), simplificados: se quitan vértices que mueven el contorno menos de 20 m. Un píxel de VIIRS mide 375 m, así que esos 20 m no cambian nada y el archivo baja de 27 MB a unos pocos.

**Resultado:** 1,869 incendios registrados (950 en 2024 y 919 en 2025), sin datos faltantes. La mitad quemó menos de 15 ha; el más grande, 5,444.9 ha.

---

### 6.4 `scripts/02b_fuentes_complementarias.py` · obtener el contexto

**Lee:** internet (INEGI y CONABIO).
**Escribe:** `datos/referencia/localidades_jalisco.csv`, `datos/crudos/conabio/usv250s7gw.zip` y `anpmx.zip`.

Se llama **02b** porque va después del 02 y antes del 03. Baja tres cosas:

1. **Localidades** (`descargar_localidades`): el servicio del INEGI entrega primero la lista de los **125 municipios** de Jalisco y luego, municipio por municipio, sus localidades con nombre, latitud, longitud, si es urbana o rural y su población (Censo 2020). Son 126 peticiones, por eso tarda cerca de un minuto.
   - `limpiar_localidades` convierte los textos a números, quita las que no tienen coordenadas o no tienen habitantes y agrega `x`, `y` en metros.
   - Resultado: **10,332 localidades**, que suman 8.35 millones de habitantes, lo mismo que Jalisco.
2. **Vegetación** del INEGI (317 MB, todo el país).
3. **Áreas protegidas federales** (6 MB).

Los dos mapas pesados se bajan **por partes** (`descargar_archivo_grande`) para no llenar la memoria, y primero con un nombre temporal: si la descarga se corta, no queda un archivo a medias con el nombre bueno.

---

### 6.5 `scripts/03_agrupar_incendios.py` · DBSCAN: de puntos a incendios

**Lee:** `datos/procesados/puntos_calor_jalisco.csv`.
**Escribe:** `datos/procesados/puntos_agrupados.csv` (cada punto con el incendio al que pertenece) e `incendios_candidatos.csv` (una fila por incendio).

**Este es el corazón del primer algoritmo del proyecto.**

#### El problema que resuelve

Hay 44,662 puntos sueltos. Hay que decidir **cuáles pertenecen al mismo incendio**. La idea intuitiva: dos puntos son del mismo incendio si están **cerca en el espacio y cerca en el tiempo**.

- Cerca en el espacio: un píxel de MODIS mide 1 km, así que dos detecciones del mismo fuego pueden quedar a esa distancia. **Valor elegido: 1,000 m.**
- Cerca en el tiempo: 3 de cada 4 incendios de CONAFOR duran un día o menos, y 48 horas dan margen para que el satélite vuelva a pasar. **Valor elegido: 48 horas.**

¿Por qué importa el tiempo? Sin él, dos incendios en el mismo cerro, uno en marzo y otro en mayo, se contarían como uno solo.

#### Qué es DBSCAN

DBSCAN (*Density-Based Spatial Clustering of Applications with Noise*) es un algoritmo clásico de **agrupamiento**: recibe puntos y una distancia máxima `eps`, y forma grupos de puntos que están conectados por vecinos cercanos. Lo trae la librería **scikit-learn**.

Con la configuración del proyecto (`min_samples=1`), su regla es muy sencilla:

> **Dos puntos a una distancia de `eps` o menos van en el mismo grupo. Y si A está con B y B está con C, los tres van juntos**, aunque A y C estén lejos entre sí.

A esto se le llama **encadenamiento**, y es lo que se vio con P5 en el ejemplo de la sección 3. Tiene sentido para incendios: un incendio que avanza deja una “cadena” de detecciones.

`min_samples=1` quiere decir que **un punto solo también es un grupo**. Un incendio pequeño real puede verse una sola vez, así que no se tira ningún punto.

#### El truco: convertir el tiempo en metros

DBSCAN solo sabe medir **una** distancia. Pero aquí hay dos cosas: metros y horas. La solución es convertir las horas en “metros equivalentes”:

```
METROS_POR_HORA = 1,000 m / 48 h = 20.83 metros por cada hora
```

Así, cada punto se vuelve un punto en **tres dimensiones**: (x en metros, y en metros, horas × 20.83). Y DBSCAN mide la distancia normal en 3D:

```
distancia = √( (x₁ − x₂)² + (y₁ − y₂)² + ((h₁ − h₂) × 20.83)² )
```

Con `eps = 1,000`:

| Dos puntos… | Distancia combinada | ¿Mismo incendio? |
| --- | --- | --- |
| en el mismo lugar, con 48 h de diferencia | 1,000 | Sí, justo en el límite |
| a 1,000 m, a la misma hora | 1,000 | Sí, justo en el límite |
| a 700 m, con 34 h de diferencia | √(700² + 708²) ≈ 996 | Sí |
| a 800 m, con 36 h de diferencia | √(800² + 750²) ≈ 1,097 | No |
| en el mismo lugar, un mes después | ≈ 15,000 | No |

> **Ojo, para explicarlo bien:** la regla no es “menos de 1 km **y** menos de 48 h” por separado. Es una **combinación**: mientras más lejos están en el espacio, menos tiempo pueden separarse, y al revés. Geométricamente, cada punto “alcanza” a los que caen dentro de una esfera de radio 1,000 en el espacio (x, y, tiempo convertido).

#### Qué hace el código

1. `agrupar_puntos`: calcula las horas desde el primer punto, las multiplica por 20.83, arma la lista de coordenadas (x, y, tiempo) y llama a `DBSCAN(eps=1000, min_samples=1).fit_predict(...)`. El resultado es, para cada punto, un número de grupo.
2. `poner_identificadores`: cambia esos números por identificadores legibles como `2025-0412` (año y número por orden de inicio).
3. `resumir_incendios`: arma la tabla de incendios, una fila por grupo, con su año, inicio, fin, centro (promedio de sus puntos) y número de puntos.
4. `mostrar_resumen`: imprime cuántos incendios hay de cada tamaño.

#### Resultado

- **44,662 puntos → 14,118 incendios candidatos** (7,029 en 2024 y 7,089 en 2025), en unos segundos.
- Seis de cada diez candidatos son **un punto solo**.
- El más grande tiene **799 puntos**: el incendio 2025-3053, del 20 al 27 de abril de 2025, en el oeste del estado, cerca de la costa.

Se llaman **candidatos** porque todavía no se sabe si son incendios forestales de verdad. Eso lo decide el script 05.

#### Cuánto tarda conforme crecen los datos (complejidad)

Para cada punto, DBSCAN busca a sus vecinos cercanos. Hacerlo comparando contra todos los demás costaría del orden de n² comparaciones. scikit-learn usa una estructura de árbol que divide el espacio en regiones y descarta de golpe las que están lejos, lo que da **del orden de n log n** en casos normales. Se midió con los datos reales: al duplicar el número de puntos, el tiempo se multiplicó por 2.0 a 2.3, y los 44,662 puntos tardaron 0.3 segundos.

---

### 6.6 `scripts/04_calcular_variables.py` · describir cada incendio

**Lee:** `puntos_agrupados.csv`, `incendios_candidatos.csv`, `localidades_jalisco.csv` y los dos .zip de CONABIO.
**Escribe:** `datos/procesados/incendios_variables.csv`.

Un incendio candidato, por sí solo, solo tiene centro, fechas y número de puntos. Para decidir si es real y qué tan grave, hacen falta más **características** (variables). Este script las calcula en grupos y las va pegando a la tabla.

#### Variables que salen de los puntos del satélite (`variables_del_satelite`)

| Variable | Cómo se calcula | Para qué sirve |
| --- | --- | --- |
| `n_pasadas` | Ver abajo (`contar_pasadas`) | Persistencia: un fuego real dura y se vuelve a ver |
| `duracion_horas` | Última detección menos la primera | Severidad |
| `frp_max` | La intensidad del punto más fuerte | Severidad |
| `frp_total` | Suma de las intensidades | Informativa |
| `confianza_media` | Promedio de la confianza | Informativa (resultó no ayudar) |
| `fraccion_nocturna` | Parte de los puntos detectados de noche | Informativa |
| `fraccion_puntos_fijos` | Parte de los puntos que FIRMS marcó como tipo 2 (fuente fija) | Detectar fuentes fijas |

**Cómo se cuentan las pasadas** (`contar_pasadas`): se ordenan los puntos de cada incendio y de cada satélite por hora. Empieza una pasada nueva cuando es el primer punto o cuando pasaron **más de 30 minutos** desde el anterior. Un satélite tarda unos 100 minutos en dar la vuelta, así que no puede ver el mismo lugar dos veces en media hora. En el ejemplo: los cuatro puntos de Suomi NPP a las 13:26 son una pasada y los dos de Aqua a las 15:35, otra. Total: 2.

#### Fuente fija (`meses_con_calor` y la marca `fuente_fija`)

Una **fuente fija** es un lugar caliente casi todo el año: industria, ladrilleras, un tiradero. No es un incendio. Se marca de dos maneras:

1. Si **al menos la mitad** de los puntos del incendio vienen marcados por FIRMS como tipo 2.
2. Se divide el estado en **cuadros de 1 km** (`cuadro_de`) y se cuenta en **cuántos meses distintos del año** hubo calor en cada cuadro. Si son **6 o más**, es fuente fija, porque los incendios se concentran en 4 meses (marzo a junio). Para un incendio grande que toca varios cuadros se toma la mediana, para que un solo cuadro no marque a todo el incendio.

Ejemplo real: el candidato 2025-0219, junto a Las Pintas, tuvo calor en **11 meses** del año en zona urbana. Se marca como fuente fija.

#### Localidad más cercana (`localidad_mas_cercana`)

Con `sjoin_nearest` se busca, para cada incendio, la localidad **de 100 habitantes o más** que le queda más cerca, y se guarda su nombre, su población y la distancia en km. ¿Por qué el mínimo de 100? Porque la mitad de las localidades de Jalisco tiene 14 habitantes o menos (ranchos): sin ese mínimo, casi todo incendio estaría “cerca de una localidad”.

#### Vegetación y área protegida (`vegetacion_del_lugar`, `area_protegida_del_lugar`)

- `leer_mapa` abre el .zip y lee **solo la parte que cae en la caja de Jalisco** (así no carga todo el país en memoria).
- Con un cruce espacial se ve en qué polígono de vegetación cae el **centro** del incendio.
- `es_forestal` vale 1 si el tipo de vegetación **no** empieza con un uso no forestal (agricultura, pastizal inducido o cultivado, asentamientos humanos, cuerpos de agua, sin vegetación…). La razón: **CONAFOR solo registra incendios en terreno forestal**. Una quema agrícola no es lo que buscamos.
- `en_area_protegida` vale 1 si el centro cae en un área natural protegida federal, y `area_protegida` guarda su nombre.

#### Región piloto (`esta_en_piloto`)

Marca con 1 los incendios cuyo centro cae en la caja de La Primavera y el Área Metropolitana de Guadalajara. Se usará después para el plan de ataque.

---

### 6.7 `scripts/04b_etiquetar.py` · comparar con CONAFOR

**Lee:** `incendios_variables.csv` y los polígonos de CONAFOR.
**Escribe:** `datos/procesados/incendios_etiquetados.csv`.

**Para qué sirve:** para saber, de cada candidato, si coincide con un incendio que CONAFOR registró y de qué tamaño fue. Esas son las **etiquetas**: con las de 2024 se ajustan las reglas y con las de 2025 se mide qué tan bien clasifican. **La clasificación nunca usa estas columnas para decidir.**

**Qué hace:**

1. `leer_registros`: lee los polígonos de CONAFOR, los repara y los pasa a metros.
2. `pares_cercanos`: dibuja un **círculo de 1 km** alrededor del centro de cada candidato y ve qué polígonos de CONAFOR toca. Así salen las parejas posibles. Luego mide la distancia exacta del centro al polígono (0 si está adentro).
3. `dias_de_separacion`: para cada pareja, cuenta cuántos días hay entre las fechas del candidato y las del registro (0 si se traslapan). Se queda con las de **2 días o menos**.
4. `etiquetar`: si un candidato coincide con varios registros, se queda con el más cercano. Agrega `conafor_id`, `conafor_superficie_ha`, `nivel_real` y `conafor_coincide` (1 o 0).
5. `nivel_por_superficie`: convierte las hectáreas en un nivel real:

| Nivel real | Superficie quemada |
| --- | --- |
| Bajo | Menos de 30 ha |
| Medio | De 30 a 100 ha |
| Alto | De 100 a 600 ha |
| Crítico | 600 ha o más |

Esos cortes son los cuartiles de los incendios de 2024 que sí vio el satélite: así cada nivel tiene una cuarta parte de los casos.

**¿Por qué 1 km y 2 días?** Se probó con 2024. Casi todas las coincidencias estaban dentro del polígono o a unos cientos de metros; más allá de 1 km las coincidencias se reparten parejo, como si fueran casualidad. Con los días pasó lo mismo a partir del tercero.

**Resultado:**

| | 2024 | 2025 |
| --- | --- | --- |
| Candidatos que coinciden con CONAFOR | 690 de 7,029 (9.8 %) | 542 de 7,089 (7.6 %) |
| Registros de CONAFOR que el satélite vio | 463 de 950 (49 %) | 418 de 919 (45 %) |

Dos lecturas importantes: **el satélite solo ve cerca de la mitad** de los incendios que CONAFOR registra (muchos son pequeños y duran menos que el tiempo entre pasadas), y **9 de cada 10 candidatos no coinciden** con ningún registro.

---

### 6.8 `scripts/05_clasificar.py` · decidir automáticamente

**Lee:** `incendios_etiquetados.csv`.
**Escribe:** `datos/procesados/incendios_clasificados.csv`.

Aquí la herramienta **decide sola**, incendio por incendio, con reglas escritas. Cada decisión deja sus **razones en palabras**.

#### Paso A: ¿incendio real o probable falsa alarma? (`paso_a_reglas`)

Las reglas se revisan **en orden**; la primera que se cumple decide:

| # | Regla | Decisión | `prob_real` |
| --- | --- | --- | --- |
| 1 | Es fuente fija | Falsa alarma | 0.00 |
| 2 | Terreno forestal **y** visto en 2 o más pasadas | **Real** | 0.36 |
| 3 | 15 o más puntos de calor (aunque no sea forestal) | **Real** | 0.48 |
| 4a | Forestal, pero visto en una sola pasada | Probable falsa alarma | 0.11 |
| 4b | No forestal | Probable falsa alarma | 0.03 |

**Qué es `prob_real`:** de los candidatos de 2024 que cumplieron esa misma regla, qué parte coincidió con CONAFOR. Por ejemplo, de 965 candidatos “forestales y persistentes” de 2024, 346 coincidieron: 0.36. Es la forma honesta de decir qué tan confiable es cada regla.

**Por qué estas reglas:** en 2024 se vio que lo que más separa un incendio real de uno falso es la **combinación de terreno forestal y persistencia**: un candidato no forestal visto una vez coincide con CONAFOR el 2.2 % de las veces; uno forestal visto 3 o más veces, el 52 %. La intensidad sola separa poco y la confianza del satélite no ayuda.

#### Paso B: ¿qué tan grave? (`puntaje_severidad`, `nivel_por_puntaje`)

Solo para los reales. Cada condición suma puntos:

| Condición | Puntos |
| --- | --- |
| 5, 15 o 40 puntos de calor o más | +1, +2 o +3 |
| Intensidad máxima de 30 o 100 MW o más | +1 o +2 |
| Duró 24 horas o más | +1 |
| Dentro de un área natural protegida | +1 |
| A 4 km o más de la localidad más cercana | +1 |

| Puntaje | Nivel |
| --- | --- |
| 0 | Bajo |
| 1 o 2 | Medio |
| 3 o 4 | Alto |
| 5 o más | Crítico |

¿Por qué “lejos de las localidades” suma? Porque en 2024 los incendios a más de 8 km de una población quemaron 837 ha (mediana) contra 38 ha los que estaban a menos de 2 km: lejos de la gente se detectan y se atienden más tarde.

#### Regla de seguridad (`aplicar_regla_seguridad`)

Si un incendio real está a **menos de 1 km** de una localidad de 100 habitantes o más, **sube al menos a nivel alto**, aunque sea pequeño, porque hay gente en riesgo. Nunca baja un nivel y nunca convierte una falsa alarma en incendio. Se eligió 1 km (y no 2) porque a 2 km está 1 de cada 5 incendios reales y la regla dejaría de ser excepcional; a menos de 1 km está el 5 %.

#### Cómo junta todo (`clasificar_incendio` y `clasificar`)

- `clasificar_incendio` recibe una fila y devuelve un diccionario: `es_real`, `prob_real`, `nivel`, `puntaje` y `razones` (unidas con “ | ”).
- `clasificar(incendios, metodo="reglas")` lo aplica a toda la tabla. El parámetro `metodo` existe para que, más adelante, otro método reciba los mismos datos y devuelva el mismo formato, y se puedan comparar.
- `comparar_con_conafor` imprime qué tan bien le fue en cada año.

#### Resultado

| | 2024 (ajuste) | 2025 (prueba) |
| --- | --- | --- |
| Clasificados como reales | 986 | 693 |
| Bajo / medio / alto / crítico | 130 / 483 / 264 / 109 | 98 / 328 / 168 / 99 |
| Paso A: precisión / sensibilidad | 0.36 / 0.52 | 0.33 / 0.43 |
| Paso B: nivel exacto / a un nivel o menos | 0.43 / 0.84 | 0.49 / 0.93 |

La sección 10 explica cómo leer estos números.

---

### 6.9 `scripts/07_exportar_web.py` · preparar los datos para el navegador

**Lee:** `incendios_clasificados.csv`.
**Escribe:** `web/datos/incendios_2024.json` y `incendios_2025.json`.

**Por qué hace falta:** la tabla clasificada tiene 35 columnas y está en CSV. El navegador trabaja con **JSON** y no necesita todo. Este script:

1. Lee la tabla con `keep_default_na=False`, para que el nivel vacío de una falsa alarma se lea como texto vacío y no como error.
2. Por cada incendio arma una ficha (`incendio_para_web`) con **15 datos**: identificador, inicio y fin, latitud y longitud, puntos, pasadas, intensidad, si es real, `prob_real`, nivel, la lista de razones, si está en la región piloto y si coincide con CONAFOR.
   - Las coordenadas se redondean a **4 decimales** (unos 11 m) para que el archivo pese menos.
   - Las falsas alarmas llevan `"nivel": null`.
   - Las razones, que en la tabla venían unidas con “ | ”, se separan en una lista.
3. Escribe **un archivo por año** (`exportar_anio`), sin espacios sobrantes: **7,029 incendios en 2.4 MB** para 2024 y **7,089 en 2.4 MB** para 2025. Cada archivo dice también el año, la fecha en que se generó y el método (“reglas”).

Con esto termina la parte de Python. Lo que sigue pasa en el navegador de quien visita el sitio.

---

## 7. Las pruebas

Las pruebas son scripts que usan casos **inventados a propósito, con resultado conocido**, para comprobar que el código hace lo que dice. Usan `assert`: si algo no sale como se espera, el script se detiene y dice qué falló. Si todo sale bien, termina con “Todas las pruebas pasaron.”

### 7.1 `pruebas/probar_agrupamiento.py`

Seis puntos hechos a mano que deben formar **tres incendios**:

| Caso | Puntos | Lo que comprueba |
| --- | --- | --- |
| Incendio A | Dos puntos a 300 m con 2 h de diferencia | Puntos cercanos se juntan |
| Incendio B | A 50 km de A, el mismo día; tres puntos a 400 m, cada uno 24 h después del anterior | Incendios lejanos no se mezclan, y un incendio de varios días sigue siendo uno |
| Incendio C | En el mismo lugar que A, un mes después | El mismo lugar en otra fecha es otro incendio (por eso importa el tiempo) |

Además revisa que los identificadores vayan en orden de inicio y que cada incendio tenga el número correcto de puntos (2, 3 y 1).

### 7.2 `pruebas/probar_clasificacion.py`

15 incendios inventados (`incendio_base` arma uno pequeño, forestal, visto una vez y lejos de todo, y cada caso le cambia algo):

- **Paso A, 6 casos:** una fuente fija es falsa alarma aunque sea grande; forestal con 2 pasadas es real; 15 puntos es real aunque no sea forestal; forestal visto una vez es falsa alarma; no forestal y pequeño es falsa alarma aunque se vea 2 veces; una falsa alarma no lleva nivel.
- **Paso B, 5 casos:** puntajes de 0, 1, 3 y 8 con sus niveles, y que justo debajo de cada corte (4 puntos, 29.9 MW, 23.9 h) no se suma.
- **Regla de seguridad, 4 casos:** a 0.5 km sube a alto y lo explica; a 1.0 km exacto ya no aplica; un crítico se queda crítico; una falsa alarma no se vuelve real.

---

## 8. El sitio web: cómo un archivo de datos se vuelve un mapa

### 8.1 Qué es un sitio “estático”

El sitio no tiene servidor que calcule nada. Son **archivos** (HTML, CSS, JavaScript y JSON) que GitHub Pages entrega tal cual, y **el navegador del visitante hace el resto**. Por eso todo lo pesado se precalcula en Python: el navegador solo filtra y dibuja.

### 8.2 Los archivos

| Archivo | Lenguaje | Qué hace |
| --- | --- | --- |
| `index.html` (raíz) | HTML | Redirige a `web/index.html`. Existe porque GitHub Pages busca un `index.html` en la raíz del repositorio. |
| `web/index.html` | HTML | La **estructura** de la página del mapa: encabezado, recuadro de ayuda, controles (año, día, botones), casillas de niveles (que también son la leyenda), el renglón de estado, el recuadro donde va el mapa y el aviso de que no sustituye a los sistemas oficiales. Al final carga Leaflet, `comun.js` y `mapa.js`. |
| `web/acerca.html` | HTML | Explica el problema, la herramienta, las fuentes, el equipo y cómo se usó la inteligencia artificial. |
| `web/css/estilos.css` | CSS | La **apariencia**: colores, letras, tamaños, acomodo, y que se vea bien en celular. |
| `web/js/comun.js` | JavaScript | Funciones que comparten todas las páginas: dibuja el menú (`dibujarMenu`), carga archivos JSON (`cargarJSON`), muestra avisos (`mostrarAviso`) y guarda los colores y nombres de cada nivel. |
| `web/js/mapa.js` | JavaScript | El **comportamiento** del mapa: lo crea, lee los incendios, decide cuáles mostrar y los dibuja. |
| `web/datos/incendios_AAAA.json` | JSON | Los datos que dejó el script 07. |

**Leaflet 1.9.4** es una librería gratuita de mapas en JavaScript. Se baja de internet (no se instala) y sabe dibujar el fondo del mapa, círculos, rectángulos y ventanas emergentes. El fondo del mapa (calles, relieve, nombres) viene de **OpenStreetMap**.

### 8.3 Lo que pasa, en orden, cuando alguien abre la página

```
1. El navegador pide web/index.html           → recibe la estructura de la página
2. Pide estilos.css y leaflet.css              → la página toma su apariencia
3. Pide leaflet.js, comun.js y mapa.js         → ya sabe dibujar mapas y qué hacer
4. mapa.js ejecuta iniciarPagina():
     dibujarMenu()        → llena el menú de arriba
     crearMapa()          → dibuja Jalisco con el fondo de OpenStreetMap y el rectángulo
                            punteado de la región piloto
     conectarControles()  → dice qué hace cada botón y cada casilla
     cargarAnio()         → pide datos/incendios_2025.json (2.4 MB)
5. Cuando llega el JSON:
     diaConMasIncendios() → busca el día en que empezaron más incendios reales
                            (en 2025, el 15 de mayo) para no abrir un mapa vacío
     irAlDia(...)         → pone ese día en el calendario
     pintarDia()          → dibuja (ver abajo)
```

### 8.4 Cómo se decide qué dibujar y de qué color (`pintarDia`)

1. **Filtrar** (`incendiosVisibles`): de los ~7,000 incendios del año, se queda con los que estaban **activos ese día** (empezaron ese día o antes y terminaron ese día o después) y cuyo nivel está **marcado** en las casillas. Las fechas vienen como texto `"2025-04-18T13:26"`, y como están escritas año-mes-día, se pueden comparar como texto.
2. **Elegir el color** (`colorDeIncendio` en `comun.js`): si el incendio es real, el color de su nivel; si no, gris.

   | Nivel | Color |
   | --- | --- |
   | Bajo | Verde `#4caf50` |
   | Medio | Amarillo `#f2c200` |
   | Alto | Naranja `#f57c00` |
   | Crítico | Rojo `#c62828` |
   | Probable falsa alarma | Gris `#9e9e9e` |

3. **Dibujar** (`pintarIncendio`): un círculo en `[lat, lon]` con `L.circleMarker`. Los reales tienen radio 8 y las falsas alarmas 5. Se dibujan primero las falsas alarmas y encima los reales, para que no los tapen.
4. **Ficha** (`crearFicha`): a cada círculo se le pega una ventana que aparece al hacer clic, con el título (“Incendio real · nivel medio” o “Probable falsa alarma”), fechas, puntos, pasadas, intensidad, **la lista de razones**, la confiabilidad de la regla (`prob_real`) y si coincide con CONAFOR.
5. **Mensaje de estado**: “18 de abril de 2025: 14 incendios reales y 39 probables falsas alarmas a la vista.”

Cada vez que el usuario cambia de año (`cargarAnio`), de día (`irAlDia`, que no deja salirse del año) o marca y desmarca niveles, se repite `pintarDia`.

### 8.5 Por qué con doble clic no se ven los incendios

Si se abre `web/index.html` con doble clic, se ve el mapa pero **no los círculos**. Los navegadores no dejan que una página abierta desde el disco lea otros archivos del disco (por seguridad). Por eso hace falta un servidor: GitHub Pages en internet, o uno local (sección 11).

---

## 9. Los números de la corrida completa

| Etapa | Cantidad |
| --- | --- |
| Renglones de FIRMS de todo México (2024 y 2025, VIIRS y MODIS) | 752,411 |
| Puntos de calor en Jalisco | **44,662** (23,281 en 2024 y 21,381 en 2025) |
| … de ellos marcados por FIRMS como fuente fija (tipo 2) | 910 |
| Incendios candidatos (DBSCAN) | **14,118** (7,029 y 7,089) |
| … con un solo punto | 6 de cada 10 |
| … marcados como fuente fija | 312 |
| Incendios registrados por CONAFOR | 1,869 (950 y 919) |
| Candidatos que coinciden con CONAFOR | 1,232 (690 y 542) |
| Clasificados como reales | **1,679** (986 y 693) |
| Reales en la región piloto | 95 (53 y 42) |
| Localidades de Jalisco | 10,332 (2,091 con 100 habitantes o más) |

---

## 10. Qué tan bien funciona y qué no resuelve todavía

### Cómo leer los resultados con honestidad

En 2025, el año que las reglas nunca vieron:

- **Precisión 0.33:** de cada tres incendios que la herramienta llama reales, **uno** coincide con un registro de CONAFOR.
- **Sensibilidad 0.43:** de los incendios que CONAFOR registró y el satélite vio, la herramienta **encuentra cuatro de cada diez**.
- **Nivel:** acierta el nivel exacto en la mitad de los casos (0.49), pero queda **a un nivel o menos en 93 de cada 100**, y casi nunca llama “bajo” a uno crítico (2 de 47), que es el error más peligroso. Adivinar siempre el nivel más común acertaría el 26 %.

Los números son bajos, y parte se explica por cómo son las etiquetas:

- **CONAFOR no registra todos los incendios.** Un fuego persistente en un bosque que nadie documentó cuenta como “error” aunque haya sido real. Por eso la precisión que se reporta es un **mínimo**.
- **El satélite no ve todos los incendios** que CONAFOR registra: solo la mitad.

### Limitaciones conocidas

1. Las áreas protegidas son **solo las federales**.
2. Las reglas se **ajustaron a mano**, probando variantes con 2024.
3. Faltan las **variables de clima** (viento, humedad, temperatura).
4. Si un candidato coincide con varios registros de CONAFOR, se queda con el más cercano; un incendio grande que CONAFOR partió en varios registros queda con la superficie de uno solo.
5. La vegetación y el área protegida se miran solo en el **centro** del incendio, no en toda su superficie.

---

## 11. Cómo correrlo uno mismo

### Lo que hace falta

- **Python 3.12** y las librerías de `requirements.txt`:

  ```bash
  pip install -r requirements.txt
  ```

- Conexión a internet la primera vez (para las descargas).

### Correr todo, en orden

Desde la carpeta del proyecto:

```bash
python scripts/config.py                     # revisa la configuración y crea las carpetas
python scripts/01_descargar_firms.py         # puntos de calor de Jalisco
python scripts/02_preparar_conafor.py        # incendios registrados por CONAFOR
python scripts/02b_fuentes_complementarias.py   # localidades, vegetación y áreas protegidas (la 1.ª vez tarda varios minutos)
python scripts/03_agrupar_incendios.py       # DBSCAN → 14,118 candidatos
python scripts/04_calcular_variables.py      # variables
python scripts/04b_etiquetar.py              # cruce con CONAFOR
python scripts/05_clasificar.py              # clasificación → 1,679 reales
python scripts/07_exportar_web.py            # archivos JSON para el sitio
```

Cada script imprime un resumen al terminar; conviene leerlo. Si falta el archivo de un paso anterior, el script avisa cuál correr primero.

### Correr las pruebas

```bash
python pruebas/probar_agrupamiento.py
python pruebas/probar_clasificacion.py
```

### Ver el mapa en la computadora

Desde la carpeta del proyecto, levantar un servidor local:

```bash
python -m http.server 8000
```

y abrir en el navegador <http://localhost:8000/web/>. Para detenerlo, Ctrl + C en la terminal.

---

## 12. Glosario

| Término | Significado |
| --- | --- |
| **Candidato** | Grupo de puntos de calor que DBSCAN juntó. Todavía no se sabe si es un incendio forestal real. |
| **Clasificar** | Decidir automáticamente si un candidato es real y qué nivel tiene. |
| **CONAFOR** | Comisión Nacional Forestal. Registra los incendios forestales que atiende. |
| **CRS / EPSG** | Sistema de coordenadas. EPSG:4326 = grados; EPSG:32613 = metros (UTM 13 norte). |
| **Cruce espacial** | Unir dos tablas según dónde está cada elemento (`sjoin`, `sjoin_nearest`). |
| **CSV** | Tabla en texto, con columnas separadas por comas. |
| **DBSCAN** | Algoritmo de agrupamiento: junta puntos conectados por vecinos a una distancia máxima (`eps`). |
| **Encadenamiento** | En DBSCAN, si A está cerca de B y B de C, los tres quedan juntos aunque A y C estén lejos. |
| **Estiaje** | Temporada seca (marzo a junio en Jalisco), cuando ocurren casi todos los incendios. |
| **Etiqueta** | La respuesta conocida (si coincide con CONAFOR y su nivel real). Sirve para ajustar y medir, no para decidir. |
| **FIRMS** | *Fire Information for Resource Management System*, el sistema de la NASA que publica los puntos de calor. |
| **Forestal** | Terreno con bosque, selva, matorral o pastizal natural. Lo agrícola y urbano no es forestal. |
| **FRP** | Intensidad del fuego en megawatts. |
| **Fuente fija** | Lugar caliente casi todo el año (industria, ladrilleras). No es incendio. |
| **GeoJSON** | Texto que guarda figuras geográficas con sus datos. |
| **JSON** | Formato de texto con listas y fichas; el que entiende JavaScript. |
| **Leaflet** | Librería de JavaScript para dibujar mapas en una página web. |
| **Pasada** | Cada vez que un satélite pasa sobre el lugar. |
| **Precisión** | De los que la herramienta llama reales, cuántos coinciden con CONAFOR. |
| **`prob_real`** | Parte de los candidatos de 2024 que cumplieron la misma regla y coincidieron con CONAFOR. |
| **Punto de calor** | Una detección de un satélite: un lugar más caliente que su alrededor a cierta hora. |
| **Región piloto** | Bosque La Primavera y Área Metropolitana de Guadalajara. Ahí se hará el plan de ataque. |
| **Regla de seguridad** | Un incendio real a menos de 1 km de una localidad sube al menos a nivel alto. |
| **Sensibilidad** | De los que coinciden con CONAFOR, cuántos encuentra la herramienta. |
| **UTC** | Tiempo universal. Jalisco va 6 horas atrás. |
| **VIIRS / MODIS** | Los dos sensores satelitales que se usan. Píxel de 375 m y de 1 km. |
| **WFS** | Protocolo estándar para pedir capas de mapas a un servidor. |
