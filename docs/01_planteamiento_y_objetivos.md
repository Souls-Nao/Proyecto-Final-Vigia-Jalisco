# Planteamiento del problema y objetivos

> **Versión 2 · 12 de noviembre de 2026.** Ajuste de enfoque decidido por el equipo: la herramienta **clasifica** los incendios (si son reales y qué tan graves) con información de fuentes externas y, con esa clasificación, **propone un plan de ataque** a las instituciones de protección.
> La versión 1 (la entregada en la Actividad 03 el 18 de octubre) se conserva al final de este documento. El proceso completo de la Actividad 03 está en [`entregables/actividad-03/`](../entregables/actividad-03/).
> **Regla del proyecto:** si este documento cambia, se registra en [`BITACORA.md`](../BITACORA.md) qué cambió y por qué.

## Qué cambió respecto a la versión 1 y por qué

| Tema | Versión 1 (18 oct) | Versión 2 (12 nov) | Por qué |
| --- | --- | --- | --- |
| Qué hace con los puntos de calor | Identifica incendios probables y los prioriza | Los **clasifica** en dos pasos: incendio real o falsa alarma, y nivel de severidad | “Priorizar” era vago. Una clasificación explícita se puede validar contra los registros de CONAFOR. |
| Qué recomienda | Qué brigada enviar a cada incendio y por qué ruta | Un **plan de ataque**: recursos según el nivel, orden de atención, asignación de brigadas y ruta al punto de acceso | Un incendio grave necesita más de una brigada; la versión 1 asignaba una por incendio (limitación detectada en la revisión crítica). |
| Fuentes de información | Solo NASA FIRMS | FIRMS más fuentes públicas complementarias: localidades, vegetación, áreas protegidas y clima | La severidad no se puede estimar solo con el punto de calor. |
| Cobertura | Todo en la región piloto | **Mixta**: la clasificación cubre todo Jalisco; el plan de ataque con rutas, la región piloto | En la región piloto hay pocos incendios para validar la clasificación; en el estado hay cientos por temporada. |

El problema que atendemos no cambió: sigue siendo el paso entre la alerta satelital y la decisión de despliegue. Cambió la forma en que la herramienta responde a ese problema.

## Planteamiento del problema

Jalisco enfrenta cada año, entre enero y junio, una temporada de incendios forestales. En 2025 fue el estado con más incendios del país, con 912 de los 9,996 registrados a nivel nacional, y acumuló 88,536 hectáreas afectadas (CONAFOR, cifras preliminares). Una de las zonas más expuestas es el Bosque La Primavera, en el borde del Área Metropolitana de Guadalajara (AMG), donde en 2025 se registraron 49 incendios y 1,936 hectáreas dañadas. Su combate lo coordinan CONAFOR, la SEMADET, Protección Civil y brigadas municipales y voluntarias, que cuentan con un número limitado de brigadas y equipo para cubrir un territorio amplio.

El daño que causa un incendio depende en gran medida de qué tan rápido y con cuántos recursos se le ataca. Para decidirlo, los coordinadores reciben alertas satelitales en forma de puntos de calor. Pero un mismo incendio genera varios puntos, también aparecen falsas alarmas (como quemas agrícolas) y la información se actualiza varias veces al día. Cuando hay varios incendios activos al mismo tiempo, deben determinar en poco tiempo cuáles alertas son incendios reales, qué tan graves son por su tamaño y su cercanía a poblaciones o áreas protegidas, cuántos recursos necesita cada uno y en qué orden atenderlos. Una decisión tardía o con recursos insuficientes se traduce en más hectáreas quemadas, contingencias por humo en el AMG, mayor riesgo para brigadistas y comunidades, y pérdida de biodiversidad y de servicios ambientales.

Actualmente la detección está bien atendida: el Sistema de Alerta Temprana de CONABIO, el Sistema de Predicción de Peligro de CONAFOR, FIRMS de la NASA y el algoritmo del LANOT con el satélite GOES-16 entregan puntos de calor casi en tiempo real. Sin embargo, esa información llega como puntos sueltos: no indica cuántos incendios distintos hay, si son reales, qué tan graves son ni qué recursos conviene enviar a cada uno. Ese paso entre la alerta y el plan de ataque depende principalmente de la experiencia del personal y de herramientas generales como mapas, radio y teléfono. Esto funciona con pocos incendios, pero se vuelve lento y difícil cuando los incendios se multiplican. Falta información organizada que conecte la detección con la decisión de despliegue y que permita saber si un plan es mejor que otro.

Atender este problema es relevante porque los incendios forestales son cada vez más frecuentes e intensos, y bosques como La Primavera, considerado el pulmón del AMG, brindan servicios ambientales a millones de personas. La experiencia reciente muestra que la rapidez de la respuesta marca la diferencia: en 2026 Jalisco redujo 62.9 % la superficie afectada respecto a 2025, y las autoridades lo atribuyen en parte a una respuesta más rápida y a una mejor coordinación de brigadas. Apoyar a los coordinadores justo en los momentos de mayor saturación, cuando hay varios incendios simultáneos, puede contribuir a reducir aún más el tiempo de respuesta y, con ello, el daño.

> **Pendiente:** añadir referencias formales (APA) con enlace para cada cifra: CONAFOR 2025, Bosque La Primavera 2025 y la reducción de 2026.

## Objetivo general (versión 2)

Desarrollar una herramienta web de apoyo a la decisión que, a partir de los puntos de calor de NASA FIRMS y de información geográfica y meteorológica de fuentes públicas, clasifique los incendios de Jalisco según si son reales y su nivel de severidad, y proponga a las instituciones de protección un plan de ataque (recursos por nivel, orden de atención, asignación de brigadas y ruta de acceso) en la región piloto del Bosque La Primavera y el Área Metropolitana de Guadalajara, para reducir el tiempo de decisión y el tiempo estimado de llegada de los recursos cuando ocurren varios incendios simultáneos durante la temporada de estiaje.

## Objetivos particulares (versión 2)

| # | Objetivo | Nivel Bloom | Fase |
| --- | --- | --- | --- |
| **OP1** | Analizar los puntos de calor de NASA FIRMS y los registros de incendios de CONAFOR de las temporadas 2024 y 2025 en Jalisco, junto con fuentes complementarias (localidades, vegetación, áreas protegidas y clima), la red de caminos y las bases de brigadas de la región piloto, para identificar las variables que distinguen un incendio real de una falsa alarma y las que se relacionan con su severidad. | Analizar | F1 |
| **OP2** | Diseñar el modelo de clasificación (incendio real o falsa alarma, y nivel de severidad) y el modelo de plan de ataque (tabla de respuesta por nivel, orden de atención, asignación de brigadas según el tiempo de llegada y ruta al punto de acceso), junto con las métricas y las estrategias de referencia con las que se evaluarán. | Crear (diseñar) | F2 |
| **OP3** | Implementar una aplicación web con mapa que integre la obtención de datos, la clasificación de incendios en todo Jalisco y el plan de ataque en la región piloto, y que funcione tanto con datos actuales como en modo de simulación con días históricos. | Aplicar | F3 |
| **OP4** | Evaluar la herramienta con escenarios reales de las temporadas 2024 y 2025, comparando la clasificación con los registros de CONAFOR y el plan de ataque con estrategias de referencia, en términos de exactitud de la clasificación, tiempo estimado de llegada de los recursos y tiempo necesario para tomar la decisión. | Evaluar | F4 |

**Prueba de coherencia (resumen):** sin OP1 la clasificación usaría variables elegidas a ciegas; sin OP2 no habría reglas de clasificación ni de plan; sin OP3 no existe la herramienta; sin OP4 no se puede afirmar que clasifica bien ni que reduce los tiempos.

## Niveles de severidad y tabla de respuesta

La clasificación termina en uno de cuatro niveles. Cada nivel tiene una respuesta recomendada. **Los umbrales y los recursos de esta tabla son una propuesta inicial**: se calibran en OP1 con datos y se validan, si es posible, con un brigadista o especialista en manejo del fuego.

| Nivel | Qué lo caracteriza (preliminar) | Respuesta recomendada (preliminar) |
| --- | --- | --- |
| **Bajo** | Pocos puntos, baja intensidad, lejos de poblaciones y áreas protegidas | Monitoreo; 1 brigada terrestre si hay disponible |
| **Medio** | Incendio confirmado de tamaño moderado o persistente | 1 a 2 brigadas terrestres |
| **Alto** | Varios puntos de alta intensidad, cerca de localidades o dentro de un área protegida | 3 a 4 brigadas y una unidad con motobomba |
| **Crítico** | Tamaño grande o crecimiento rápido con condiciones de viento y humedad desfavorables, o amenaza directa a población | Todas las brigadas que se puedan liberar, unidad con motobomba y **recomendación** de solicitar apoyo aéreo y activar coordinación interinstitucional |

## Fuera de alcance (decidido de forma explícita)

- Detectar incendios. Ya lo hacen FIRMS, CONABIO y LANOT; nosotros usamos sus datos.
- Sustituir sistemas oficiales o enviar alertas a servicios de emergencia. La herramienta **recomienda**, no actúa.
- Clasificar por tipo de incendio (superficial, de copa o subterráneo): desde el satélite no se puede distinguir con confianza.
- Simular la física de la propagación del fuego.
- Asignar medios aéreos: la herramienta solo recomienda solicitarlos.
- Calcular rutas fuera de la región piloto.
- Planear vuelos de drones.

Extensiones opcionales (solo si el núcleo está terminado y evaluado): explicación en lenguaje natural del plan propuesto, capa visual simple de propagación y orden de visita de un dron de reconocimiento.

---

## Versión 1 (entregada en la Actividad 03, 18 de octubre de 2026)

Se conserva para mostrar la evolución del proyecto.

**Objetivo general v1:** Desarrollar una herramienta web de apoyo a la decisión que, a partir de los puntos de calor satelitales de NASA FIRMS, identifique los incendios probables en la región del Bosque La Primavera y su entorno en el Área Metropolitana de Guadalajara, los priorice y proponga qué brigada enviar a cada uno y por qué ruta, para reducir el tiempo de decisión y el tiempo estimado de llegada de las brigadas cuando ocurren varios incendios simultáneos durante la temporada de estiaje.

| # | Objetivo particular v1 |
| --- | --- |
| OP1 | Analizar los puntos de calor de NASA FIRMS y los registros de incendios de CONAFOR de la temporada 2025 en la región piloto, junto con la red de caminos y la ubicación de las bases de brigadas, para establecer los criterios de agrupamiento, prioridad y tiempos de traslado que utilizará la herramienta. |
| OP2 | Diseñar el modelo de decisión de la herramienta (las reglas para agrupar puntos de calor en incendios probables, el índice de prioridad y el criterio de asignación de brigadas según el tiempo estimado de llegada), junto con las métricas y las estrategias de referencia con las que se evaluará. |
| OP3 | Implementar una aplicación web con mapa que integre la obtención de puntos de calor, el agrupamiento, la priorización, el cálculo de rutas y la asignación de brigadas, y que funcione tanto con datos actuales de FIRMS como en modo de simulación con días históricos. |
| OP4 | Evaluar la herramienta con escenarios reales de la temporada 2025, comparando sus resultados con los registros de incendios de CONAFOR y con estrategias de referencia de asignación, en términos de exactitud del agrupamiento, tiempo estimado de llegada de las brigadas y tiempo necesario para tomar la decisión. |
