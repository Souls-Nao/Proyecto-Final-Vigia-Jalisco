# Vigía Jalisco · Reporte final

**Análisis de Algoritmos 2026B · Proyecto algorítmico final · Equipo Brigada Binaria**

Castañeda Hernández Oswaldo Daniel · Gutierrez Nava Johan Daniel · Ruvalcaba Velazquez Omar Alejandro · Soria Hernández Cuauhtémoc

| Enlace | Dirección |
| --- | --- |
| Repositorio | <https://github.com/Souls-Nao/Proyecto-Final-Vigia-Jalisco> |
| Página pública (despliegue y resultados) | <https://souls-nao.github.io/Proyecto-Final-Vigia-Jalisco/web/resultados.html> |

---

## 1. El problema

Los satélites de la Administración Nacional de Aeronáutica y el Espacio (NASA) de Estados Unidos publican en el Sistema de Información de Incendios para la Gestión de Recursos (FIRMS) los lugares más calientes de lo normal como **puntos de calor**. Quien coordina el combate a incendios en Jalisco recibe puntos sueltos:

- un incendio produce muchos puntos;
- no todo lo caliente es un incendio forestal;
- no todos los incendios son igual de graves.

En 2024 y 2025 hubo **44,662 puntos de calor** en Jalisco, y la Comisión Nacional Forestal (CONAFOR) registró **1,869 incendios forestales** con **201,309 ha** quemadas, el 88 % de los puntos entre marzo y junio.

Vigía Jalisco resuelve el paso de la alerta a la decisión en **dos etapas**:

| Etapa | Pregunta | Dónde |
| --- | --- | --- |
| 1. Identificar | ¿Qué incendios hay, cuáles son reales y qué tan graves son? | Todo Jalisco |
| 2. Atender | ¿Cuántas brigadas mandar a cada incendio y desde qué base? | Región piloto: Bosque La Primavera y Área Metropolitana de Guadalajara |

La etapa 2 es un **problema de asignación**: hay *b* brigadas en 6 bases y *m* incendios; cada incendio pide de 1 a 4 brigadas según su nivel, y llegar tarde a un incendio grave cuesta más que llegar tarde a uno leve.

## 2. Estrategias implementadas

| Etapa | Algoritmo | Qué resuelve | Complejidad |
| --- | --- | --- | --- |
| 1 | **DBSCAN** (`min_samples = 1`, ε = 1,000 m, 1 hora = 20.8 m) | Agrupa los puntos cercanos en espacio y tiempo en incendios candidatos | O(*n* log *n* + *E*); peor caso O(*n*²) |
| 1 | **Reglas** en dos pasos | ¿Es real? y ¿qué nivel tiene?, con las razones escritas | O(*m*) |
| 2 | **Dijkstra** desde cada base | Minutos por camino de cada base a cada incendio | O((*V* + *A*) log *V*) por base |
| 2 | **La más cercana** (referencia) | Una brigada por incendio, en orden de detección, la más cercana en línea recta | O(*m*·*b*) |
| 2 | **Voraz por nivel** | Primero los más graves; cada uno toma las brigadas libres que llegan más rápido | O(*m* log *m* + *L*·*b*) |
| 2 | **Húngaro** | El reparto de menor costo total (sección 3) | O(*k*³), *k* = máx(*b*, *L*) |

*n* = puntos de calor; *E* = parejas a 1,000 o menos; *m* = incendios; *b* = brigadas; *L* = brigadas pedidas; *V*, *A* = cruces y tramos de la red de caminos.

**Las rutas: algoritmo de Dijkstra.** La red de caminos del proyecto colaborativo OpenStreetMap se trata como un grafo: cada cruce es un nodo y cada tramo, una arista que pesa los segundos que toma recorrerlo. Desde cada una de las 6 bases, Dijkstra avanza siempre al cruce pendiente más cercano y, en una sola corrida, da el camino más rápido a todos los incendios (`scripts/06_rutas_region_piloto.py`). Esos minutos son la entrada de las tres estrategias, y el trazo es el que dibuja el mapa del plan de ataque.

![Rutas del reparto con el método húngaro, 2 de mayo de 2024](../../web/img/mapa_rutas.png)

La línea punteada va del último cruce de caminos al incendio, donde ya no hay camino para vehículos. En algunos incendios del norte ese tramo es de 4 a 7 km, así que el tiempo real sería mayor.

**Por qué estas tres estrategias de reparto:**
- **La más cercana** es lo que se haría sin herramienta.
- **La voraz** es la forma natural de "atender primero lo más grave".
- **El húngaro** es el método exacto para un problema de asignación. Un incendio que pide 3 brigadas aparece 3 veces como "lugar por cubrir", y la tabla se completa con lugares o brigadas ficticias para que sea cuadrada.

**Qué técnicas no se usaron y por qué:**
- La **búsqueda exhaustiva o con retroceso** da el mismo óptimo que el húngaro, pero su tiempo crece de forma exponencial.
- La **programación dinámica** no encaja, porque el reparto no se divide en etapas independientes.

El húngaro ya da el óptimo en tiempo polinomial. Las tres estrategias reciben los mismos datos y devuelven el mismo formato (parámetro `metodo`, en `scripts/plan_ataque.py` y `web/js/plan.js`).

## 3. Metodología experimental

**Casos de prueba:**

| Qué se mide | Casos |
| --- | --- |
| Clasificación | Reglas ajustadas **solo con 2024** y medidas con **2025**. La respuesta correcta son los incendios registrados por la Comisión Nacional Forestal a 1 km y 2 días o menos |
| Reparto, días reales | **40 días** de 2024 y 2025 con 2 a 6 incendios reales activos a la vez en la región piloto |
| Reparto, escenarios combinados | **90 escenarios** (30 de 5, 30 de 10 y 30 de 20 incendios) que juntan incendios reales de distintos días, con sus tiempos reales de llegada; azar con semilla fija |
| Tiempo de cálculo | Muestras de los datos reales del doble de tamaño cada vez (algoritmo base), y escenarios de 5 a 320 incendios (reparto); el mejor de varias corridas |

Las brigadas son **15**: 12 terrestres y 3 con motobomba, en 6 bases **hipotéticas**.

**Métricas del reparto:**
- **Costo del plan.** Es lo que minimiza el húngaro, calculado igual para los tres métodos: Σ minutos de llegada × peso del nivel, más 1,000 min × peso por cada brigada pedida que no se manda. Los pesos son bajo 1, medio 2, alto 4 y crítico 8.
- **Demanda cubierta:** parte de las brigadas pedidas que sí se mandan.
- **Incendios atendidos:** parte de los incendios con al menos una brigada.
- **Primera llegada a graves:** minutos de la primera brigada a los incendios altos y críticos.
- **Graves a tiempo:** parte de los altos y críticos con brigada en 30 min o menos.

**Métricas de la clasificación:**
- **Precisión y sensibilidad** de "real".
- **Nivel:** exacto y con ±1 nivel de tolerancia, y cuántos críticos se llaman bajos.
- **Dos referencias para comparar:** adivinar siempre el nivel más común, y el nivel según **solo** el número de puntos de calor.

Todo se reproduce con `python scripts/08_evaluar.py` y `python scripts/09_graficas.py`.

## 4. Resultados

### 4.1 Algoritmo base (etapa 1)

| | 2024 (ajuste) | 2025 (prueba) |
| --- | --- | --- |
| Clasificados como reales | 986 | 693 |
| Precisión / sensibilidad | 0.36 / 0.52 | **0.33 / 0.43** |
| Mismo nivel: reglas / solo puntos / siempre «medio» | 0.43 / 0.48 / 0.26 | **0.48 / 0.54 / 0.27** |
| ±1 nivel: reglas / solo puntos | 0.84 / 0.81 | **0.93 / 0.90** |
| Críticos llamados bajos: reglas / solo puntos | 1 de 104 / 21 de 104 | **2 de 47 / 7 de 47** |

![Nivel de severidad en 2025](../../web/img/clasificacion_niveles.png)

**Tiempo:** DBSCAN agrupa los 44,662 puntos en **0.30 s**, y las reglas clasifican los 14,118 candidatos en **0.44 s**. Al duplicar los datos:
- las reglas tardan **×2.0**: lineal, como O(*m*);
- DBSCAN tarda **×2.3** (crece como *n*^1.21): un poco más que *n* log *n*, porque las muestras más grandes tienen los puntos más juntos, y muy lejos de *n*² (×4).

![Tiempo del algoritmo base](../../web/img/tiempo_algoritmo_base.png)

### 4.2 Reparto de brigadas (etapa 2)

Promedio de cada grupo de casos:

| Casos | Método | Costo del plan | Demanda cubierta | Incendios atendidos | Primera llegada a graves (min) | Graves a tiempo |
| --- | --- | --- | --- | --- | --- | --- |
| 40 días reales | La más cercana | 25,807 | 42 % | 100 % | 27.4 | 61 % |
| | Voraz | 1,989 | 98 % | 98 % | 27.4 | 60 % |
| | **Húngaro** | **1,967** | **98 %** | 98 % | **26.9** | **61 %** |
| 30 de 5 incendios | La más cercana | 31,567 | 45 % | 100 % | 24.5 | 72 % |
| | Voraz | 3,104 | 95 % | 93 % | 23.8 | 77 % |
| | **Húngaro** | **3,074** | **95 %** | 93 % | **23.0** | **78 %** |
| 30 de 10 incendios | La más cercana | 67,465 | 42 % | 100 % | 25.1 | 66 % |
| | Voraz | 34,052 | 51 % | 41 % | 24.6 | 63 % |
| | **Húngaro** | **33,908** | **51 %** | 43 % | **21.8** | **69 %** |
| 30 de 20 incendios | La más cercana | 134,584 | 27 % | 60 % | 24.4 | 46 % |
| | Voraz | 92,960 | 27 % | 18 % | 25.4 | 34 % |
| | **Húngaro** | **92,767** | **27 %** | 19 % | **22.1** | 44 % |

**Caso por caso (130 casos):** el húngaro tiene **menor costo que el voraz en 95**, el mismo en 35 y **mayor en ninguno**; contra la más cercana es mejor en los 130. La prueba `pruebas/probar_evaluacion.py` lo comprueba cada vez que se corre.

![Métricas de las tres estrategias](../../web/img/estrategias_metricas.png)

**Tiempo de cálculo** (escenarios de 5 a 320 incendios, con el doble de brigadas):

| Incendios | La más cercana | Voraz | Húngaro |
| --- | --- | --- | --- |
| 5 | 0.05 ms | 0.06 ms | 0.09 ms |
| 40 | 2.2 ms | 1.2 ms | 4.0 ms |
| 320 | 139 ms | 69 ms | 409 ms |
| Al duplicar, se multiplica por | ×4.0 (*n*^2.0) | ×3.9 (*n*^2.0) | ×5.0 (*n*^2.3) |

![Tiempo del reparto](../../web/img/tiempo_reparto.png)

## 5. Comparación y conclusiones

1. **El húngaro conviene para repartir brigadas.**
   - Nunca tiene más costo que las otras dos estrategias y mejora al voraz en 95 de 130 casos.
   - Llega antes a los incendios graves en todos los grupos.
   - Es el más lento (crece como *n*^2.3), pero con 320 incendios a la vez tarda 0.4 s, y un día real tiene a lo más 6.
2. **El voraz es una buena aproximación.** Manda las mismas brigadas que el húngaro, su costo queda cuando mucho 1.1 % arriba y empata en los días sencillos. Es el más rápido y el más fácil de explicar.
3. **La más cercana no conviene.**
   - Manda una brigada por incendio aunque haya más libres, así que cubre menos de la mitad de lo pedido.
   - Solo sale mejor en "incendios con al menos una brigada", justo porque reparte de a una sin mirar la gravedad.
4. **Con escasez, el límite son los recursos.** Con 10 o 20 incendios y 12 brigadas terrestres:
   - ninguna estrategia cubre más de la mitad de lo pedido;
   - el húngaro y el voraz **concentran** las brigadas en los graves y dejan sin ninguna a muchos incendios bajos y medios.

   Si la prioridad fuera que ningún incendio quede solo, habría que cambiar el **costo**, por ejemplo castigando más la primera brigada que falta, no el algoritmo.
5. **El algoritmo base funciona, es rápido y tiene límites claros.**
   - Las reglas aciertan el nivel a uno o menos de distancia en el **93 %** de 2025 y casi nunca llaman bajo a un crítico (2 de 47).
   - Contar solo puntos acierta más el nivel exacto (54 % contra 48 %), pero llama bajos a 7 de 47 críticos, que es el error más costoso.
   - Decidir si un incendio es real es lo más difícil (precisión 0.33), en parte porque la Comisión Nacional Forestal no registra todos los incendios.

**Qué conviene:**
- **DBSCAN y las reglas** para identificar y explicar.
- **El húngaro** para repartir, con el voraz como alternativa rápida.
- **La más cercana** solo como referencia.

**Limitaciones:**
- Las bases y la tabla de respuesta son supuestos del equipo.
- Los tiempos son de un vehículo sin tráfico.
- No hay datos de clima.
- Solo se usan áreas protegidas federales.
- La prueba con personas del plan de evaluación (E5) no se hizo.

## 6. Evidencias del desarrollo

- **Historial de cambios:** <https://github.com/Souls-Nao/Proyecto-Final-Vigia-Jalisco/commits/main>. Cada integrante sube su parte el día que la termina.
- **Decisiones con su motivo:** `BITACORA.md`.
- **Checkpoint 1:** `entregables/checkpoint-1/checkpoint_1.md`, con el algoritmo base y su complejidad medida.
- **Pruebas automáticas:**
  - `probar_agrupamiento.py`: DBSCAN;
  - `probar_clasificacion.py`: 15 casos de las reglas;
  - `probar_plan.py`: el reparto calculado a mano, igual en Python y en el navegador;
  - `probar_evaluacion.py`: el costo del plan y que el húngaro nunca pierda.
- **La herramienta funcionando:** mapa de incendios, plan de ataque, prueba de la clasificación y resultados, en la página pública.

> Proyecto académico. La herramienta **recomienda**: no envía alertas ni sustituye a los sistemas oficiales de la Comisión Nacional Forestal (CONAFOR), la Secretaría de Medio Ambiente y Desarrollo Territorial del Gobierno de Jalisco (SEMADET) o la Unidad Estatal de Protección Civil y Bomberos de Jalisco.
