# Checkpoint 1 · Proyecto algorítmico final 2026B

**Análisis de Algoritmos · Equipo Brigada Binaria · Proyecto: Vigía Jalisco**

Semana del 16 al 19 de noviembre de 2026.

| Enlace | Dirección |
| --- | --- |
| **Repositorio** | <https://github.com/Souls-Nao/Proyecto-Final-Vigia-Jalisco> |
| **Herramienta funcionando** | <https://souls-nao.github.io/Proyecto-Final-Vigia-Jalisco/web/index.html> |

Este documento cubre lo que pide el Checkpoint 1:

1. **Problema, equipo, FODA y backlog inicial** (secciones 1, 2, 4 y 5): qué problema resolvemos, por qué es relevante y cómo vamos a avanzar.
2. **Algoritmo base funcional** (sección 6): una primera solución que se puede ejecutar y la explicación de su complejidad aproximada.

Además explica cómo llegamos a la solución (sección 3), cómo la probamos (sección 7) y cómo ver la herramienta funcionando (sección 8).

---

## 1. El problema

### 1.1 La situación

Varios satélites de la NASA pasan sobre Jalisco todos los días y detectan lugares más calientes de lo normal. Cada detección es un **punto de calor**: un renglón de texto con latitud, longitud, fecha, hora e intensidad. El sistema que los publica se llama **FIRMS** y es gratuito.

Quien coordina el combate a incendios recibe esos puntos y tiene tres problemas:

1. **Un incendio produce muchos puntos.** El satélite ve el terreno en cuadros de 375 m o de 1 km. Un incendio que cubre varios cuadros da un punto por cuadro, y otra vez cada vez que el satélite vuelve a pasar. Ver 800 puntos no es ver 800 incendios.
2. **No todo punto de calor es un incendio forestal.** También aparecen quemas agrícolas, fábricas y ladrilleras.
3. **No todos los incendios son igual de graves.** Hay que saber cuáles atender primero.

La detección ya existe. Lo que falta es el paso entre **la alerta** (puntos sueltos) y **la decisión** (qué incendios hay, cuáles son reales y qué tan graves son).

### 1.2 El problema base

Vigía Jalisco resuelve ese paso en dos etapas. La primera ya funciona; la segunda es la que sigue (sección 5):

| Etapa | Pregunta | Estado |
| --- | --- | --- |
| **1. Identificar** | ¿Qué incendios hay, cuáles son reales y qué tan graves son? | **Funciona: es el algoritmo base de este checkpoint** |
| 2. Atender | Con esos incendios, ¿cuántas brigadas mandar a cada uno, desde qué base y en qué orden? | Lo que sigue |

**Definición de la etapa 1, que es el problema que resuelve el algoritmo base:**

> **Entrada:** un conjunto **P** de *n* puntos de calor. Cada punto tiene posición (*x*, *y* en metros), momento *t* y atributos del satélite (sensor, confianza, intensidad, día o noche, tipo de fuente). Además, mapas de contexto: localidades con su población, vegetación y áreas naturales protegidas.
>
> **Salida:**
>
> 1. Una **partición** de P en *m* incendios candidatos: dos puntos quedan en el mismo incendio si se puede ir de uno a otro por una cadena de puntos en la que cada paso mide **1,000 o menos** en distancia espacio-tiempo (1 hora cuenta como 20.8 m).
> 2. Para cada incendio, si es **real** o **probable falsa alarma**, su **nivel** (bajo, medio, alto o crítico) y las **razones** de esa decisión.
>
> **Cómo se mide si está bien:** comparando con los incendios que la Comisión Nacional Forestal (CONAFOR) registró ese año, con su polígono quemado y su superficie.

### 1.3 Por qué es relevante

| Dato | Valor | Fuente |
| --- | --- | --- |
| Incendios forestales registrados por CONAFOR en Jalisco | **1,869** en 2024 y 2025 (950 y 919) | CONAFOR, polígonos de incendios forestales |
| Superficie quemada | **201,309 ha** en los dos años (112,487 y 88,822) | CONAFOR |
| Puntos de calor en Jalisco | **44,662** en los dos años | NASA FIRMS |
| Concentración en el tiempo | **88 %** de los puntos cae de marzo a junio | NASA FIRMS |
| Incendios registrados en la región piloto (Bosque La Primavera y Área Metropolitana de Guadalajara) | **190 y 205** en 2024 y 2025 | CONAFOR |
| Incendios candidatos que no coinciden con ningún registro | **9 de cada 10** | Análisis propio (`reportes/analisis_datos.md`) |

Lo que dicen estos números:

- **El volumen es alto y se concentra en cuatro meses.** En temporada hay días con decenas de incendios activos a la vez; el 18 de abril de 2025 había 53 candidatos activos en el estado.
- **La mayoría de las alertas no son incendios forestales registrados.** Sin filtrar, la mayor parte de lo que llega es ruido para quien decide.
- **La región piloto está junto a la zona más poblada del estado.** Un incendio en La Primavera o en sus alrededores afecta a la ciudad.
- **Todo es público y gratuito.** FIRMS, CONAFOR, INEGI y CONABIO publican sus datos sin pedir clave, así que la herramienta se puede reproducir.

---

## 2. El equipo

| Integrante | Área en el proyecto | Lo que ha entregado |
| --- | --- | --- |
| **Castañeda Hernández Oswaldo Daniel** | Datos y agrupamiento | Configuración central, descarga de puntos de calor, fuentes complementarias, agrupamiento con DBSCAN y exportación al sitio |
| **Gutierrez Nava Johan Daniel** | Sitio web | Página principal, menú, página “Acerca de” y el mapa con selector de año y día, filtro por nivel y ficha de cada incendio |
| **Ruvalcaba Velazquez Omar Alejandro** | Variables y clasificación | Registros de CONAFOR, variables de cada incendio, etiquetas y clasificación por reglas, con sus pruebas |
| **Soria Hernández Cuauhtémoc** | Análisis y documentación | Planteamiento, análisis de datos, modelo de decisión, bitácora y los documentos del checkpoint |

**Cómo trabajamos:**

- Cada integrante sube su parte al repositorio todos los días, desde la página de GitHub. El historial de cambios muestra el avance día por día.
- El equipo decide, revisa y valida cada entrega, y cada integrante debe poder explicar lo que sube.
- Todo lo que se decide queda en `BITACORA.md` con su motivo.

---

## 3. Cómo llegamos a la solución

### 3.1 El recorrido

| Fecha | Qué hicimos | Qué decidimos y por qué |
| --- | --- | --- |
| Octubre | Planteamiento del problema y objetivos (Actividad 03) | Redactar el problema desde la situación de quien coordina, no desde los algoritmos |
| 12 nov | Replanteamiento del enfoque y revisión de las fuentes de datos | La herramienta **clasifica** los incendios y después propondrá **cómo atenderlos**. CONAFOR publica polígonos con fecha y superficie: con ellos se puede medir si la clasificación acierta |
| 12 nov | Configuración central, estructura y primer esqueleto del sitio | Todos los números van en un solo archivo (`config.py`), cada uno con su justificación |
| 13 nov | Descarga de 752,411 renglones de FIRMS de todo México y de los 1,869 registros de CONAFOR; primer análisis | Quedarse con Jalisco: 44,662 puntos. Medir en metros (UTM 13 norte) y guardar también la hora local |
| 14 nov | **Agrupamiento con DBSCAN:** de 44,662 puntos a 14,118 incendios candidatos. Variables de cada incendio | DBSCAN con el tiempo convertido en metros (sección 3.2) |
| 15 nov | Etiquetas con CONAFOR, **clasificación por reglas** y mapa con datos reales | Reglas ajustadas solo con 2024 y probadas con 2025 |

### 3.2 Por qué DBSCAN para agrupar

| Opción | Por qué no o por qué sí |
| --- | --- |
| Contar cada punto como un incendio | No: un incendio produce muchos puntos |
| Cuadrícula fija (todo lo que cae en el mismo cuadro es un incendio) | No: un incendio que cruza el borde de un cuadro se parte en dos |
| *k*-medias | No: hay que decirle de antemano cuántos grupos buscar, y eso es justo lo que no sabemos |
| **DBSCAN** | **Sí:** no necesita saber cuántos incendios hay, acepta formas irregulares (un fuego que avanza deja una cadena de puntos), puede tomar en cuenta el tiempo y, con `min_samples=1`, no descarta ningún punto |

El truco para tomar en cuenta el tiempo: DBSCAN mide una sola distancia, así que las horas se convierten en metros. Con 1,000 m y 48 horas como valores iniciales, cada hora vale 20.8 m. Sin el tiempo, dos incendios en el mismo cerro en meses distintos se contarían como uno.

### 3.3 Por qué reglas para clasificar

- **Se pueden explicar.** Cada decisión queda escrita en palabras (“terreno forestal y visto en 2 pasadas de satélite”), y el mapa la muestra.
- **Salen de los datos.** Se estudió con 2024 qué distingue a un incendio registrado: lo que más separa es la **combinación de terreno forestal y persistencia** (un candidato no forestal visto una vez coincide con CONAFOR el 2.2 % de las veces; uno forestal visto 3 o más veces, el 52 %). La intensidad sola separa poco y la confianza del satélite no ayuda.
- **Se prueban con datos que no vieron.** Se ajustaron solo con 2024 y se miden con 2025. Nunca se mezclan los años.

### 3.4 Obstáculos y cómo se resolvieron

| Obstáculo | Solución |
| --- | --- |
| El servidor de mapas de CONAFOR dejó de responder el 12 y 13 de noviembre | Vegetación y áreas protegidas se bajaron del geoportal de CONABIO, que publica las mismas capas oficiales. Las áreas protegidas quedaron solo federales |
| Algunos polígonos de CONAFOR venían mal dibujados | Se reparan al leerlos (`make_valid`) |
| CONAFOR escribe “N/A” cuando no hay área protegida, y pandas lo leía como dato vacío | Se cambia por “ninguna” |
| La primera regla para decidir si un incendio es real acertaba 1 de cada 5 | Se ajustó con 2024: precisión de 0.21 a 0.36 en 2024, y de 0.19 a 0.33 en 2025 |

---

## 4. FODA

| | Favorable | Desfavorable |
| --- | --- | --- |
| **Interno** | **Fortalezas**<br>• Datos reales de dos años, públicos y sin clave.<br>• Cadena de scripts que cualquiera puede volver a correr, con pruebas.<br>• Cada clasificación explica sus razones.<br>• Evaluación honesta: se ajusta con 2024 y se prueba con 2025.<br>• Sitio sin servidor: solo archivos, gratis de publicar. | **Debilidades**<br>• Precisión de 0.33 y sensibilidad de 0.43 en el año de prueba.<br>• Las etiquetas son incompletas: CONAFOR no registra todo y el satélite ve la mitad de lo que CONAFOR registra.<br>• Solo áreas protegidas federales y sin datos de clima.<br>• Las reglas se ajustaron a mano. |
| **Externo** | **Oportunidades**<br>• FIRMS publica casi en tiempo real.<br>• CONAFOR publica polígonos con superficie, lo que permite medir.<br>• No hay una herramienta pública que vaya de la alerta al plan de atención. | **Amenazas**<br>• Servidores externos que se caen (ya pasó con CONAFOR).<br>• Poco tiempo para el resto del proyecto.<br>• Que alguien tome la herramienta como alerta oficial.<br>• Cambios en el formato de las fuentes. |

**Cómo respondemos:**

- **A las debilidades:** se dicen con números y se explican (sección 7.3). La siguiente etapa no depende de mejorar la clasificación.
- **A los servidores caídos:** cada descarga se guarda en la computadora y no se vuelve a pedir; hay plan B para cada fuente.
- **Al mal uso:** el sitio dice en todas sus páginas que no sustituye a los sistemas oficiales y que ante un incendio se llame al 911. La herramienta **recomienda**; nunca envía alertas.

---

## 5. Backlog

Cada actividad tiene un criterio de aceptación: se da por terminada solo cuando se cumple.

### 5.1 Lo que llevamos

| # | Actividad | Criterio de aceptación | Responsable | Fecha |
| --- | --- | --- | --- | --- |
| B01 | Planteamiento del problema y objetivos | Problema redactado desde la situación de quien coordina; objetivos medibles | Cuauhtémoc | Oct. |
| B02 | Revisión de las fuentes de datos | Saber qué trae cada fuente y tener plan B para cada una | Equipo | 12 nov |
| B03 | Configuración central y estructura del proyecto | Todos los parámetros en `config.py`, cada uno con su fuente o justificación | Oswaldo | 12 nov |
| B04 | Esqueleto del sitio | Mapa de Jalisco con la región piloto, publicable sin servidor | Omar y Johan | 12 nov |
| B05 | Puntos de calor de Jalisco (script 01) | Puntos de 2024 y 2025 dentro del contorno oficial, con hora local y posición en metros | Oswaldo | 13 nov |
| B06 | Registros de CONAFOR (script 02) | Incendios de Jalisco con polígono, fechas y superficie, sin datos faltantes | Omar | 13 nov |
| B07 | Análisis de los datos | Qué trae cada fuente, conteos y observaciones para el diseño | Cuauhtémoc | 13 y 15 nov |
| B08 | Menú y página “Acerca de” | Menú compartido por todas las páginas; aviso de que no es un sistema oficial | Johan | 13 nov |
| B09 | Fuentes complementarias (script 02b) | Localidades con población, vegetación y áreas protegidas descargadas | Oswaldo | 14 y 15 nov |
| B10 | **Agrupamiento con DBSCAN (script 03)** | Puntos agrupados en incendios candidatos; prueba con un caso hecho a mano | Oswaldo | 14 nov |
| B11 | Variables de cada incendio (script 04) | Pasadas, duración, intensidad, fuente fija, localidad más cercana, vegetación y área protegida | Omar | 14 y 15 nov |
| B12 | Modelo de decisión | Cada variable con su cálculo y su justificación | Cuauhtémoc | 14 nov |
| B13 | Etiquetas con CONAFOR (script 04b) | Cada candidato sabe si coincide con un registro y su nivel real | Omar | 15 nov |
| B14 | **Clasificación por reglas (script 05)** | Real o falsa alarma, nivel y razones; 15 pruebas que pasan; medida con 2025 | Omar | 15 nov |
| B15 | Exportar al sitio (script 07) | Un archivo de datos por año que el mapa pueda leer | Oswaldo | 15 nov |
| B16 | Mapa con datos reales | Selector de año y día, filtro por nivel y ficha con las razones de cada incendio | Johan | 15 nov |
| B17 | Checkpoint 1 | Estos documentos, la medición de complejidad (`scripts/medir_agrupamiento.py`) y la presentación | Cuauhtémoc y Oswaldo | 18 nov |

### 5.2 Lo que buscamos y falta por hacer

**Siguiente: Checkpoint 2 (23 al 26 de noviembre).** La etapa 2: con los incendios reales, decidir cómo atenderlos en la región piloto, y comparar estrategias.

| # | Actividad | Criterio de aceptación | Responsable |
| --- | --- | --- | --- |
| P01 | Bases de brigadas y rutas en la región piloto | Tiempo de llegada de cada base a cada incendio por la red de caminos (algoritmo de Dijkstra) | Oswaldo |
| P02 | Plan de atención | Brigadas que pide cada nivel y orden de atención | Omar |
| P03 | Reparto de brigadas: estrategia de referencia (la más cercana) | Cada incendio recibe las brigadas libres más cercanas, sin mirar la gravedad | Omar |
| P04 | Reparto de brigadas: estrategia voraz por gravedad | Atiende primero a los más graves con las brigadas que llegan más rápido | Omar |
| P05 | Reparto de brigadas: estrategia óptima (algoritmo húngaro) | Menor tiempo total de llegada, ponderado por la gravedad | Omar |
| P06 | Escenarios de prueba y comparación preliminar | Días reales con varios incendios a la vez; tiempo de cálculo y calidad del plan de cada estrategia | Oswaldo y Cuauhtémoc |
| P07 | Página “Plan de ataque” en el sitio | Elegir un día y ver el reparto de cada estrategia | Johan |

**Después: entrega final (30 de noviembre al 4 de diciembre).**

| # | Actividad | Criterio de aceptación | Responsable |
| --- | --- | --- | --- |
| P08 | Mediciones finales con gráficas y tablas | Las estrategias medidas con los mismos casos de prueba | Oswaldo |
| P09 | Reporte breve | Problema, estrategias, metodología, resultados y conclusiones respaldadas por los datos | Cuauhtémoc |
| P10 | Página web pública | Publicada sin pedir inicio de sesión, con el contenido mínimo que pide el curso | Johan |
| P11 | Presentación final | De 7 a 10 minutos | Equipo |

**Deseables, si hay tiempo:** variables de clima, áreas protegidas estatales y una segunda forma de clasificar para compararla con las reglas.

**Si hay atraso, se recortan primero los deseables.** Nunca las tres estrategias de reparto, las mediciones ni la página pública.

---

## 6. Algoritmo base funcional

### 6.1 Qué hace

El algoritmo base resuelve la etapa 1 con dos piezas:

| Pieza | Script | Entrada | Salida |
| --- | --- | --- | --- |
| **Agrupar** con DBSCAN | `scripts/03_agrupar_incendios.py` | 44,662 puntos de calor | 14,118 incendios candidatos |
| **Clasificar** con reglas | `scripts/05_clasificar.py` | 14,118 candidatos con sus variables | 1,679 reales, cada uno con nivel y razones |

Entre las dos, el script 04 calcula las variables de cada candidato y el 04b lo compara con CONAFOR. El 04b solo sirve para medir: las reglas no miran esa columna.

### 6.2 Pseudocódigo

**Agrupar.** Con `min_samples=1`, DBSCAN forma un grupo con todos los puntos que se pueden alcanzar saltando de vecino en vecino:

```
AGRUPAR(P, eps = 1000, metros_por_hora = 1000 / 48):
    para cada punto p de P:
        q(p) ← (p.x, p.y, (p.t − t_inicial) × metros_por_hora)      # el tiempo, en metros
    construir un árbol que divide el espacio, con todos los q(p)
    para cada punto p que todavía no tiene grupo:
        abrir un grupo nuevo G y poner p en una cola
        mientras la cola no esté vacía:
            a ← sacar de la cola
            para cada b en VECINOS(a, eps) sin grupo:                # el árbol los encuentra
                poner b en G y en la cola
    devolver los grupos
```

**Clasificar.** Cada candidato se revisa una vez:

```
CLASIFICAR(c):
    Paso A, ¿es real?  (la primera regla que se cumple decide)
        si c es fuente fija                        → falsa alarma
        si c es forestal y tiene 2 o más pasadas   → real
        si c tiene 15 o más puntos de calor        → real
        en otro caso                               → probable falsa alarma
    Paso B, solo si es real: sumar puntos
        puntos de calor (5, 15, 40): +1, +2, +3
        intensidad (30, 100 MW): +1, +2
        24 horas o más: +1 · área protegida: +1 · a 4 km o más de una localidad: +1
        puntaje 0 → bajo · 1 o 2 → medio · 3 o 4 → alto · 5 o más → crítico
    Regla de seguridad: a menos de 1 km de una localidad, al menos alto
    devolver (es_real, nivel, razones)
```

### 6.3 Un ejemplo real: el incendio 2025-2978

El 18 de abril de 2025, en Tlajomulco de Zúñiga, el satélite Suomi NPP detectó 4 puntos a las 13:26 y el satélite Aqua 2 puntos a las 15:35.

1. **Agrupar.** Cinco de los seis puntos están a menos de 1,000 entre sí. El sexto (P5) está a 1.7 km del primero, pero a 970 de otro punto del grupo, así que entra por encadenamiento. Resultado: **un solo incendio**, `2025-2978`.
2. **Variables.** 6 puntos, 2 pasadas, 2.2 horas, 55.6 MW como máximo, bosque de encino (forestal), sin área protegida, a 1.70 km de la localidad más cercana.
3. **Paso A.** No es fuente fija; es forestal y tiene 2 pasadas → **real**.
4. **Paso B.** 6 puntos (+1) y 55.6 MW (+1) → puntaje 2 → **nivel medio**. La regla de seguridad no aplica (1.70 km).
5. **Comprobación.** CONAFOR registró ese incendio (25-14-1077, 81.97 ha), que por superficie es **nivel medio**. Acertó.

### 6.4 Complejidad aproximada

Sean *n* los puntos de calor, *m* los incendios candidatos (*m* ≤ *n*) y *E* el número de parejas de puntos a 1,000 o menos.

| Paso | Qué hace | Complejidad |
| --- | --- | --- |
| Convertir el tiempo en metros | Una cuenta por punto | O(*n*) |
| Construir el árbol | Divide el espacio en mitades una y otra vez | O(*n* log *n*) |
| Buscar los vecinos de cada punto | El árbol descarta de golpe las regiones lejanas | O(*n* log *n* + *E*) en promedio |
| Formar los grupos | Cada punto y cada pareja se visitan una vez | O(*n* + *E*) |
| **Agrupar (total)** | | **O(*n* log *n* + *E*)** |
| Clasificar | Unas 12 comparaciones fijas por candidato | **O(*m*)** |

**En la práctica, O(*n* log *n*):** con los datos completos hay en promedio 7.9 vecinos por punto, así que *E* = 177,173 parejas, mucho menos que las casi mil millones que tendría comparar todos contra todos (*n*² / 2).

**El peor caso es O(*n*²)**, en tiempo y en memoria: si todos los puntos estuvieran a menos de 1,000 entre sí, cada punto tendría *n* vecinos. Con incendios reales no pasa, porque los puntos se reparten en el espacio y en el tiempo.

**Comparación:** comparar cada punto con todos los demás, sin árbol, sería siempre O(*n*²): unos mil millones de comparaciones con los datos actuales.

### 6.5 Medición con los datos reales

`scripts/medir_agrupamiento.py` corre las dos piezas con muestras de los datos reales, del doble de tamaño cada vez, y toma el tiempo más bajo de tres repeticiones:

| Puntos (*n*) | DBSCAN (ms) | | Candidatos (*m*) | Reglas (ms) |
| --- | --- | --- | --- | --- |
| 2,791 | 12.1 | | 882 | 27.2 |
| 5,583 | 25.4 | | 1,765 | 54.7 |
| 11,166 | 57.0 | | 3,530 | 108.6 |
| 22,331 | 129.6 | | 7,059 | 214.9 |
| **44,662** | **299.8** | | **14,118** | **436.3** |

Resultados en `reportes/tiempos_agrupamiento.csv`. Los milisegundos cambian de una computadora a otra; **cuánto crece el tiempo al duplicar los datos**, no.

| | Al duplicar los datos, el tiempo se multiplica por | Crece como | Lo esperado |
| --- | --- | --- | --- |
| Reglas | 2.0 | *m*^1.02 | O(*m*): ×2 |
| DBSCAN | 2.3 | *n*^1.21 | O(*n* log *n*): ×2.1 · O(*n*²): ×4 |

**Cómo se lee:**

- **Las reglas crecen en línea recta**, como se esperaba.
- **DBSCAN queda un poco arriba de *n* log *n* y muy lejos de *n*²**, por cómo se armaron las muestras: todas cubren los mismos dos años y el mismo estado, así que una muestra del doble de tamaño tiene puntos el doble de juntos. Los vecinos por punto pasan de 0.5 a 7.9 y *E* crece más rápido que *n*. Si los datos crecieran con más años, la densidad no cambiaría y el crecimiento se acercaría a *n* log *n*.

### 6.6 Cómo ejecutarlo

Requisitos: Python 3.12 y las librerías de `requirements.txt` (`pip install -r requirements.txt`).

```bash
python scripts/03_agrupar_incendios.py    # agrupa: termina con "14118 incendios candidatos"
python scripts/05_clasificar.py           # clasifica: "clasificados como reales: 1679"
python scripts/medir_agrupamiento.py      # mide el tiempo de las dos piezas
```

Para regenerar todo desde cero, se corren en orden los scripts `01` a `05` y el `07`. La lista completa está en el `README.md`.

### 6.7 Supuestos y limitaciones

1. **Un incendio se cuenta como real si coincide con un registro de CONAFOR**, a 1 km y 2 días o menos. CONAFOR no registra todos los incendios, así que las métricas son un mínimo.
2. **Los valores de 1,000 m y 48 horas son valores iniciales** con justificación (el píxel de MODIS mide 1 km; 3 de cada 4 incendios registrados duran un día o menos).
3. **La vegetación y el área protegida se miran en el centro del incendio**, no en toda su superficie.
4. **Las áreas protegidas son solo las federales.**
5. **No hay datos de clima** todavía.
6. **La herramienta recomienda; no envía alertas** ni sustituye a los sistemas oficiales.

---

## 7. Pruebas

### 7.1 Pruebas con casos hechos a mano

| Prueba | Qué comprueba | Resultado |
| --- | --- | --- |
| `pruebas/probar_agrupamiento.py` | Seis puntos inventados que deben formar tres incendios: dos puntos cercanos se juntan; dos incendios lejanos el mismo día no se mezclan; un incendio de tres días sigue siendo uno; **el mismo lugar un mes después es otro incendio**; los identificadores van en orden y cada incendio tiene los puntos correctos (7 comprobaciones) | Pasa |
| `pruebas/probar_clasificacion.py` | 15 incendios inventados de resultado conocido: cada regla del paso A (6 casos), los puntajes y los cortes del paso B (5) y la regla de seguridad, que sube a alto, no aplica a 1 km exacto, nunca baja un nivel y no convierte una falsa alarma en incendio (4) | Pasa |

```bash
python pruebas/probar_agrupamiento.py     # termina con "Todas las pruebas pasaron."
python pruebas/probar_clasificacion.py
```

### 7.2 Comprobaciones con los datos reales

- Las 10,332 localidades descargadas suman 8.35 millones de habitantes, lo mismo que Jalisco.
- Ningún candidato tiene más pasadas que puntos, y no quedan valores vacíos donde no debe haberlos.
- El cruce con CONAFOR da las mismas cuentas que el análisis hecho aparte (690 coincidencias en 2024 y 542 en 2025).

### 7.3 Qué tan bien clasifica

Se ajustó con 2024 y se midió con 2025, el año que las reglas nunca vieron.

| | 2024 (ajuste) | 2025 (prueba) |
| --- | --- | --- |
| Clasificados como reales | 986 | 693 |
| Paso A · precisión: de los que llama reales, cuántos coinciden con CONAFOR | 0.36 | **0.33** |
| Paso A · sensibilidad: de los registrados que el satélite vio, cuántos encuentra | 0.52 | **0.43** |
| Paso B · mismo nivel que CONAFOR | 0.43 | **0.49** |
| Paso B · mismo nivel o uno de diferencia | 0.84 | **0.93** |
| Críticos clasificados como bajos | 1 de 104 | 2 de 47 |

**Cómo leerlo con honestidad:**

- **El nivel funciona bien:** 93 de cada 100 quedan a un nivel o menos del real, y casi nunca se comete el error más peligroso, llamar bajo a uno crítico. Adivinar siempre el nivel más común acertaría el 26 %.
- **Decidir si es real cuesta más.** Parte del problema está en las etiquetas: CONAFOR no registra todos los incendios, así que un fuego real sin registro cuenta como error; y el satélite solo ve la mitad de los incendios que CONAFOR registra. La precisión que se reporta es un mínimo.

---

## 8. La herramienta funcionando

**Enlace:** <https://souls-nao.github.io/Proyecto-Final-Vigia-Jalisco/>

Lo que se puede ver en el mapa:

1. Elegir el **año** (2024 o 2025) y el **día**: el mapa muestra los incendios activos ese día. Abre en el día con más incendios reales.
2. Los **colores** indican el nivel (verde bajo, amarillo medio, naranja alto, rojo crítico); los grises son probables falsas alarmas.
3. Las **casillas de niveles** ocultan o muestran cada nivel.
4. Al hacer **clic en un círculo** aparece su ficha: por qué se clasificó así, qué tan confiable es esa regla y si coincide con un registro de CONAFOR.

**Demostración sugerida (1 minuto):** elegir 2025 y el 18 de abril; el mapa dice “14 incendios reales y 39 probables falsas alarmas”. Acercarse al sur de Guadalajara, dentro del rectángulo punteado de la región piloto, y hacer clic en el círculo amarillo de Tlajomulco: es el incendio 2025-2978 de la sección 6.3.
