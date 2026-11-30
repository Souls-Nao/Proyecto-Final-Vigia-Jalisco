# Vigía Jalisco

**Herramienta web de apoyo a la decisión que clasifica los incendios forestales de Jalisco y propone un plan de ataque a las instituciones de protección.**
Seminario de Integración de Desarrollo · Análisis de Algoritmos 2026B · Equipo **Brigada Binaria**

- Castañeda Hernández Oswaldo Daniel
- Gutierrez Nava Johan Daniel
- Ruvalcaba Velazquez Omar Alejandro
- Soria Hernández Cuauhtémoc

---

## El problema (resumen)

Cuando hay varios incendios activos al mismo tiempo, los coordinadores reciben alertas satelitales en forma de **puntos de calor sueltos**: un incendio genera muchos puntos y hay falsas alarmas. Con eso deben decidir rápido cuáles son incendios reales, qué tan graves son, cuántos recursos necesita cada uno y en qué orden atenderlos. La detección ya existe (el Sistema de Información de Incendios para la Gestión de Recursos (FIRMS) de la Administración Nacional de Aeronáutica y el Espacio (NASA), la Comisión Nacional para el Conocimiento y Uso de la Biodiversidad (CONABIO) y el Laboratorio Nacional de Observación de la Tierra (LANOT)); lo que no está resuelto es el paso entre la alerta y el plan de ataque.

## Qué hace la herramienta

1. **Clasifica** cada incendio en todo Jalisco con datos del Sistema de Información de Incendios para la Gestión de Recursos (FIRMS) y fuentes públicas (localidades, vegetación, áreas protegidas, clima):
   - ¿Es un incendio **real** o una falsa alarma?
   - ¿Qué **nivel de severidad** tiene: bajo, medio, alto o crítico?
2. **Propone un plan de ataque** en la región piloto (Bosque La Primavera y Área Metropolitana de Guadalajara): recursos según el nivel, orden de atención, qué brigadas enviar y por qué ruta.

## Objetivo general (versión 2, 12 nov 2026)

Desarrollar una herramienta web de apoyo a la decisión que, a partir de los puntos de calor del Sistema de Información de Incendios para la Gestión de Recursos (FIRMS) de la Administración Nacional de Aeronáutica y el Espacio (NASA) y de información geográfica y meteorológica de fuentes públicas, clasifique los incendios de Jalisco según si son reales y su nivel de severidad, y proponga a las instituciones de protección un plan de ataque (recursos por nivel, orden de atención, asignación de brigadas y ruta de acceso) en la región piloto del Bosque La Primavera y el Área Metropolitana de Guadalajara, para reducir el tiempo de decisión y el tiempo estimado de llegada de los recursos cuando ocurren varios incendios simultáneos durante la temporada de estiaje.

| | Objetivo particular | Fase |
| --- | --- | --- |
| OP1 | Analizar los datos (FIRMS, Comisión Nacional Forestal, fuentes complementarias, red vial, bases) | F1 |
| OP2 | Diseñar los modelos de clasificación y de plan de ataque, con su evaluación | F2–F3 |
| OP3 | Implementar la aplicación web (clasificación estatal, plan en región piloto, simulación) | F2–F3 |
| OP4 | Evaluar contra los registros de la Comisión Nacional Forestal (CONAFOR) y las estrategias de referencia | F4 |


## Estado y entregas

**Herramienta funcionando:** <https://souls-nao.github.io/Proyecto-Final-Vigia-Jalisco/web/index.html>

| Entrega (Análisis de Algoritmos 2026B) | Dónde está |
| --- | --- |
| Checkpoint 1: problema, equipo, FODA, backlog y algoritmo base con su complejidad | [entregables/checkpoint-1/](entregables/checkpoint-1/) |
| Entrega final: reporte breve | [entregables/final/reporte_final.pdf](entregables/final/reporte_final.pdf) |
| Entrega final: presentación | [entregables/final/presentacion_final.pdf](entregables/final/presentacion_final.pdf) |
| Entrega final: página de resultados (metodología, gráficas, comparación, evidencias) | <https://souls-nao.github.io/Proyecto-Final-Vigia-Jalisco/web/resultados.html> |
| Cómo funciona cada archivo | [docs/guia_de_funcionamiento.md](docs/guia_de_funcionamiento.md) |
| Avance día por día y decisiones | [BITACORA.md](BITACORA.md) y el [historial de cambios](https://github.com/Souls-Nao/Proyecto-Final-Vigia-Jalisco/commits/main) |

## Cómo correrlo

Requisitos: Python 3.12 y las librerías de `requirements.txt` (`pip install -r requirements.txt`). Los datos procesados ya están en `datos/procesados/` y `web/datos/`, así que estos comandos funcionan sin descargar nada.

| Comando | Qué hace |
| --- | --- |
| `python scripts/03_agrupar_incendios.py` | Algoritmo base, parte 1: agrupa los puntos de calor en incendios con DBSCAN |
| `python scripts/05_clasificar.py` | Algoritmo base, parte 2: clasifica cada incendio con reglas |
| `python scripts/plan_ataque.py` | Reparte brigadas en un día real con las tres estrategias (la más cercana, voraz y húngaro) |
| `python scripts/08_evaluar.py` | Evaluación final: las tres estrategias con 130 casos y la clasificación contra los registros de la Comisión Nacional Forestal |
| `python scripts/09_graficas.py` | Dibuja las gráficas de la evaluación (`web/img/`) |
| `python scripts/medir_agrupamiento.py` y `python scripts/medir_tiempos.py` | Tiempo de cálculo al crecer los datos |
| `python pruebas/probar_agrupamiento.py`, `probar_clasificacion.py`, `probar_plan.py` y `probar_evaluacion.py` | Pruebas con casos hechos a mano |

Para regenerar todo desde cero se corren en orden los scripts `01` a `07` (el `06` tarda varios minutos la primera vez).

## Estructura del repositorio

```
Proyecto-Final-Vigia-Jalisco/
├── index.html       Redirige al sitio (GitHub Pages)
├── docs/            Planteamiento, análisis, arquitectura, evaluación
├── entregables/     Documentos entregados al profesor
├── scripts/         Scripts de Python numerados (01 a 09) y config.py
├── pruebas/         Pruebas sencillas con assert
├── datos/           crudos/ (no se sube) · referencia/ · procesados/
├── reportes/        Análisis de datos y evaluación
├── web/             Sitio: páginas, estilos, JavaScript y datos JSON
├── README.md · BITACORA.md
```

## Aviso

Proyecto académico. **No sustituye a los sistemas oficiales** de la Comisión Nacional Forestal (CONAFOR), la Secretaría de Medio Ambiente y Desarrollo Territorial del Gobierno de Jalisco (SEMADET) ni la Unidad Estatal de Protección Civil y Bomberos de Jalisco, y no emite alertas. Ante un incendio, llama al **911**.
