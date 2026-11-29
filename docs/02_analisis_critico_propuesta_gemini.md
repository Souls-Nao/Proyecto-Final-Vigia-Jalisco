# Análisis crítico de la propuesta técnica generada con Gemini

**Documentos revisados:** `docs/referencia/estructura_y_arquitectura_del_proyecto.md` y `docs/referencia/project_backlog.md` (copias sin modificar de los originales).
**Contra qué se revisan:** el planteamiento del problema y los objetivos de la Actividad 03 ([01_planteamiento_y_objetivos.md](01_planteamiento_y_objetivos.md)).
**Fecha:** 18 de octubre de 2026.

---

## 1. Veredicto en una línea

La propuesta es técnicamente ambiciosa y está bien presentada, pero **parte de la tecnología y no del problema**. Diseña un sistema de respuesta a emergencias en tiempo real para todo Jalisco cuando lo que nos comprometimos a demostrar es otra cosa: que una herramienta de apoyo a la decisión reduce el tiempo de llegada de las brigadas en una región piloto. Conviene rescatar algunas ideas (sección 2), pero **no debe usarse como plan de trabajo**.

Es el mismo error que nos señaló el profesor en la Actividad 03: hablar del proyecto desde la solución que imaginamos y no desde la situación que queremos cambiar.

---

## 2. Lo que sí está bien y conservamos

| Idea de la propuesta | Por qué vale la pena |
| --- | --- |
| Separar el sistema en módulos con una sola responsabilidad (ingesta, agrupamiento, rutas…) | Permite probar y comparar cada etapa por separado, que es justo lo que pide el Objetivo 4. |
| Contratos de datos explícitos (esquemas Pydantic) entre módulos | Evita errores de integración; los conservamos como *dataclasses*/Pydantic entre etapas. |
| Delimitar la región con una caja delimitadora (*bounding box*) | Reduce el volumen de datos y llamadas a la API. Solo cambia el tamaño: región piloto en lugar de todo el estado. |
| Proyectar a UTM para medir distancias en metros | Correcto. Para Jalisco: **EPSG:32613 (UTM zona 13N)**. |
| DBSCAN para agrupar puntos de calor | Buena elección (no exige fijar de antemano el número de incendios y descarta ruido), pero le falta la dimensión temporal (ver 4.3). |
| OSMnx + NetworkX para la red vial | Adecuado y gratuito. |
| Etiquetas y épicas para GitHub | Buena base de organización; la reorganizamos por objetivo particular. |

---

## 3. Problemas de fondo (alineación con el problema y los objetivos)

### 3.1 No responde al problema planteado
El problema es el paso **entre la alerta y el despliegue**: agrupar puntos de calor en incendios, priorizarlos y decidir qué brigada enviar. La propuesta:

- **No tiene un módulo de asignación de brigadas.** Calcula rutas, pero no decide *qué brigada va a qué incendio*. Esa es la decisión central de nuestro objetivo general (y donde entra el algoritmo húngaro frente al voraz).
- **No tiene priorización de incendios**, aunque el planteamiento dice que los coordinadores deben decidir “cuáles atender primero”.
- Dedica dos de sus seis épicas a cosas que **no están en el objetivo general**: la propagación física del fuego y las rutas 3D de drones.

### 3.2 No hay evaluación, así que el objetivo general no se podría demostrar
El backlog no contiene ninguna tarea para medir resultados: ni la comparación con los registros de CONAFOR, ni estrategias de referencia, ni mediciones de tiempo de cómputo, ni prueba de uso. Sin esto **no podemos afirmar que cumplimos el objetivo general** (prueba inversa del Objetivo 4).

### 3.3 Diseñada para tiempo real, cuando el proyecto ocurre fuera de temporada
El curso dura de octubre a diciembre y **la temporada de estiaje es de enero a junio**. Durante el desarrollo casi no habrá incendios activos en la región piloto. Una arquitectura centrada en el tiempo real (bus de eventos, “ultra baja latencia”) no se podrá probar en condiciones reales. Lo que sí necesitamos es un **modo de simulación** que reproduzca días de la temporada 2025, y la propuesta no lo contempla.

### 3.4 Falta la interfaz
El objetivo habla de una herramienta *web* que use un coordinador, pero la propuesta no tiene frontend, mapa ni manera de presentar la recomendación a una persona. Termina en un `main.py` con un bucle asíncrono.

### 3.5 Alcance irreal para el tiempo y el equipo
Redis + Celery + PostgreSQL/PostGIS + LangGraph + un LLM + simulación física del fuego + rutas 3D, para todo el estado, en unas 7 semanas efectivas. Solo la infraestructura consumiría la mitad del tiempo antes de producir un resultado medible.

---

## 4. Problemas técnicos concretos

| # | Hallazgo | Por qué importa | Qué proponemos |
| --- | --- | --- | --- |
| 4.1 | **Bus de eventos Pub/Sub de “ultra baja latencia”** (Redis/Celery). | FIRMS publica datos casi en tiempo real, pero con horas de retraso y unas cuantas pasadas de satélite al día. La latencia en milisegundos no es el cuello de botella. Además, **Celery es una cola de tareas, no un sistema Pub/Sub**: la tabla mezcla dos cosas distintas. | Un *pipeline* secuencial en Python ejecutado por un cron (GitHub Actions cada 3 h). Si algún día hiciera falta un bus de eventos, la separación en módulos permitiría añadirlo sin reescribir. |
| 4.2 | **Agente supervisor con LLM** que “resuelve conflictos” y “alerta a servicios de emergencia”. | Un LLM no es determinista ni verificable: no podemos demostrar que su decisión sea mejor que otra, que es justo lo que nos pide el Objetivo 4. Y **enviar alertas automáticas a servicios de emergencia reales** con una herramienta escolar es un riesgo serio. La herramienta debe *recomendar*, no actuar. | La asignación se resuelve con un algoritmo de optimización cuyo resultado se puede medir y reproducir. Un LLM queda, a lo mucho, como extensión opcional para *explicar en lenguaje natural* una recomendación ya calculada. Nunca para decidir ni para alertar. |
| 4.3 | **DBSCAN solo espacial.** | FIRMS repite detecciones del mismo incendio durante varios días, y dos incendios distintos en el mismo lugar pero en fechas diferentes se fusionarían. | Agrupamiento **espacio-temporal** (distancia en metros + ventana de horas). Los parámetros se calibran con datos (Objetivo 1) y se comparan con una alternativa por rejilla (Objetivo 2). |
| 4.4 | **“Descarta lecturas con baja confianza térmica.”** | La confianza de VIIRS es categórica (*low/nominal/high*) y la de MODIS numérica (0–100); la propuesta no lo distingue. Además, descartar las de baja confianza puede eliminar incendios pequeños y reales. | Conservar la confianza como **variable de la prioridad** y medir el efecto de filtrar o no filtrar contra los registros de CONAFOR. |
| 4.5 | **Buffer de 500 m alrededor del frente con costo infinito.** | Si todo lo que está a menos de 500 m del fuego queda bloqueado, **la brigada nunca puede llegar al incendio**: el destino se vuelve inalcanzable. | Calcular la ruta hasta un **punto de acceso** (el nodo vial más cercano al perímetro estimado) y reportar la distancia restante a pie. |
| 4.6 | **Parámetros fijos sin fuente:** 60 km/h pavimento, 15 km/h terracería, 500 m, 35 min de autonomía, etc. | Son supuestos presentados como datos. Nadie podría defenderlos ante el profesor ni ante un brigadista. | Cada parámetro va en `config` con **fuente o justificación** y se le hace un análisis de sensibilidad. Las velocidades se asignan por tipo de vía de OSM. |
| 4.7 | **Predicción de propagación a 30/60/120 min con “física del fuego”.** | Requiere mapas de combustible, modelo de elevación y viento en tiempo real, y **no hay perímetros observados para validarla**: sería un componente que no podemos verificar. | Fuera del núcleo. Queda como extensión opcional y sencilla (por ejemplo, un autómata celular solo como capa visual). |
| 4.8 | **Rutas 3D de drones a 120 m AGL.** | Además de no estar en el objetivo, hay una inconsistencia interna: el dron vuela a 43 km/h y la misión se aborta con viento de más de 35 km/h. Con un viento de 34 km/h en contra, el dron avanza a unos 9 km/h y el cálculo de autonomía no se sostiene. Y en una zona de incendio operan aeronaves tripuladas, así que el espacio aéreo está restringido. | Fuera del alcance. Si sobra tiempo, la extensión sería el **orden de visita** de un dron de reconocimiento (TSP) en 2D, como estudio algorítmico. |
| 4.9 | **Grafo vial de todo Jalisco precargado.** | Un grafo de todo el estado es enorme (del orden de cientos de miles de nodos): consume mucha memoria y tarda en descargarse, y no lo necesitamos para la región piloto. | Grafo solo de la región piloto (La Primavera y su entorno en el AMG), guardado en caché como archivo. |
| 4.10 | **Nombres de eventos inconsistentes:** `hotspot.detected` y `route.calculated` en la sección 1, pero `fire_cluster.detected` y `ground_route.calculated` en la sección 4. | Es señal de que el documento no se revisó de punta a punta; en código sería un error de integración. | Un solo esquema de datos documentado en `docs/03_arquitectura.md`. |
| 4.11 | **PostGIS + asyncpg + SQLAlchemy.** | El volumen de datos es pequeño (miles de puntos por temporada en la región). Montar y alojar una base de datos espacial añade costo y complejidad sin beneficio medible. | Archivos GeoJSON/Parquet versionados. PostGIS solo si un requisito real lo exige. |
| 4.12 | **No hay datos de bases de brigadas.** | Sin ubicaciones de brigadas no hay asignación posible, y la propuesta no dice de dónde saldrán. | Tarea explícita del Objetivo 1, con un plan alternativo: bases hipotéticas documentadas como supuesto. |

---

## 5. Problemas del backlog como herramienta de gestión

1. **No hay criterios de aceptación.** “Implementar consulta a API NASA FIRMS” no dice cuándo está terminado. Cada *issue* necesita un “se considera listo cuando…”.
2. **No hay fechas, estimaciones ni hitos.** No se puede saber si el equipo va atrasado.
3. **El backlog no está trazado a los objetivos.** No se sabe qué objetivo particular avanza cada tarea. Es la diferencia que marca el documento del profesor entre *objetivos* y *actividades/backlog*.
4. **Reparto de roles desequilibrado y con bloqueos.** El “Dev 2” carga con FIRMS y con la propagación física, las dos partes con más datos. El “Dev 4” (supervisor) depende de que todos los demás terminen, así que estaría bloqueado hasta el final. El resultado sería una integración tipo *big bang* en la última semana.
5. **No hay pruebas automatizadas ni integración continua.** Con código generado por IA esto es todavía más importante: las pruebas son la forma de saber que lo generado hace lo que dice.

---

## 6. Decisión: qué conservamos, qué cambiamos y qué descartamos

| Conservamos | Cambiamos | Descartamos (o pasa a extensión opcional) |
| --- | --- | --- |
| Módulos separados por responsabilidad | Bus de eventos → *pipeline* + cron | Supervisor LLM que decide o alerta |
| Contratos de datos tipados | DBSCAN espacial → espacio-temporal | Propagación física del fuego (opcional, visual) |
| Bounding box + UTM 13N | Todo Jalisco → región piloto La Primavera/AMG | Rutas 3D de drones (opcional: TSP 2D) |
| DBSCAN, OSMnx, NetworkX | Buffer bloqueante → punto de acceso | Redis, Celery, PostGIS, LangGraph |
| Etiquetas y épicas en GitHub | Parámetros fijos → configurables con fuente | |
| | **Se agrega:** priorización, asignación (húngaro y voraz), modo simulación, interfaz web con mapa, evaluación y pruebas | |

---

## 7. Lección sobre usar IA generativa para planear

La propuesta de Gemini muestra un patrón típico: si a un modelo se le pide “la arquitectura de un sistema de incendios”, produce la arquitectura **más impresionante**, no la **más adecuada** a nuestro problema, plazo y equipo. Para que la IA (en este proyecto, Claude Code) sea útil:

- Darle siempre como contexto el **planteamiento y los objetivos**, no solo el tema.
- Pedir que cada componente se justifique con un objetivo particular. Si no se puede, sobra.
- Revisar cada propuesta con las mismas preguntas de la Actividad 03: ¿responde al problema?, ¿es alcanzable?, ¿se puede demostrar?
- Que una persona del equipo **pueda explicar** cada decisión. La IA escribe, pero el equipo responde por el proyecto.
