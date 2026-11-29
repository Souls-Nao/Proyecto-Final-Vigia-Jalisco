# Plan de evaluación (OP4) · versión 2

> Se congela en la fase de diseño (OP2) **antes** de implementar, para que la evaluación no se acomode a los resultados.
> Versión 2 (12 nov): se agregan la evaluación de la clasificación en dos pasos y la del plan de ataque con varias brigadas por incendio.

## Preguntas que la evaluación debe responder

| # | Pregunta | Se relaciona con |
| --- | --- | --- |
| E1 | ¿La herramienta distingue los incendios reales de las falsas alarmas? | “clasifique… según si son reales” |
| E2 | ¿El nivel de severidad que asigna corresponde a lo que pasó después? | “clasifique… su nivel de severidad” |
| E3 | ¿El plan de ataque reduce el tiempo de llegada de los recursos frente a las formas de referencia? | “reducir… el tiempo estimado de llegada” |
| E4 | ¿La herramienta responde lo bastante rápido? | “apoyo a la decisión” |
| E5 | ¿Una persona decide más rápido y mejor con la herramienta? | “reducir el tiempo de decisión” |

## E1. Real o falsa alarma (todo Jalisco)

- **Datos:** incendios candidatos de 2024 (entrenamiento) y de 2025 (prueba), con las etiquetas que salen de cruzarlos con los registros de CONAFOR.
- **Métricas:** precisión, sensibilidad y F1 de la clase “real”, y matriz de confusión.
- **Comparación:** reglas frente a bosque aleatorio.
- **Advertencia:** CONAFOR no registra todo (por ejemplo, quemas agrícolas autorizadas o incendios pequeños), así que parte de las “falsas alarmas” pueden ser incendios reales sin registro. Se reporta como limitación y se revisa a mano una muestra de 30 casos.

## E2. Nivel de severidad (todo Jalisco)

- **Datos:** incendios reales de 2025 con superficie afectada registrada.
- **Métricas:** exactitud, exactitud con tolerancia de ±1 nivel y matriz de confusión por nivel. Se presta atención especial a los **críticos clasificados como bajos**, que es el error más costoso.
- **Comparación:** puntaje por reglas frente a bosque aleatorio, y frente a una referencia mínima que solo usa el número de puntos de calor.

## E3. Plan de ataque (región piloto)

- **Escenarios:** días y horas de 2024–2025 con 2 o más incendios simultáneos en la región piloto, más escenarios sintéticos que combinan incendios reales de distintos días para llegar a 5, 10 y 20 incendios.
- **Estrategias:**
  1. *Referencia A:* la brigada más cercana en línea recta, una por incendio y por orden de detección.
  2. *Referencia B:* voraz por nivel, que atiende primero los niveles altos con las brigadas de menor tiempo real.
  3. *Propuesta:* húngaro con varias brigadas por incendio según la tabla de respuesta.
- **Métricas:** tiempo de llegada total ponderado por nivel, tiempo de llegada de la primera brigada a cada incendio alto o crítico, % de la demanda de recursos cubierta y % de incendios altos o críticos con primera brigada en 30 min o menos.

## E4. Tiempo de cómputo

- Medir cada etapa con 10 a 5,000 puntos de calor y con 5 a 50 incendios × 3 a 15 brigadas.
- **Criterio de aceptación:** plan completo en 10 s o menos para el escenario más grande de 2024–2025 en una laptop común.

## E5. Prueba de uso

- **Participantes:** idealmente uno o dos brigadistas o coordinadores; como mínimo, 6 a 10 personas con una explicación previa.
- **Diseño cruzado:** 4 escenarios; cada persona resuelve dos con la herramienta y dos sin ella.
- **Métricas:** tiempo hasta decidir y calidad del plan comparado con el de la herramienta y con el óptimo, más un cuestionario corto de utilidad y confianza.

## Entregables de evaluación

- `reportes/evaluacion.md` con tablas, y la página `web/resultados.html` con las mismas cifras.
- Script reproducible: `python scripts/08_evaluar.py` (escribe también `web/datos/resultados.json`).
- E4 (tiempo de respuesta) se mide en el navegador, porque ahí corre el plan de ataque.
- Supuestos y limitaciones explícitos: etiquetas con ruido, bases de brigadas y tabla de respuesta propuesta por el equipo.
