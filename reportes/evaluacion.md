# Evaluación final (generada por scripts/08_evaluar.py)

Generada el 2026-11-28. No se edita a mano: se vuelve a correr el script.

## E1 y E2 · Algoritmo base: qué tan bien clasifica

Referencia «el más común»: siempre decir «medio» (el nivel real más común en 2024).

| anio | uso | clasificados_reales | precision | sensibilidad | nivel_exacto_reglas | nivel_mas_menos_uno_reglas | nivel_exacto_solo_puntos | nivel_mas_menos_uno_solo_puntos | nivel_exacto_mas_comun | criticos_como_bajos_reglas | criticos_como_bajos_solo_puntos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2024 | ajuste | 986 | 0.36 | 0.52 | 0.43 | 0.84 | 0.48 | 0.81 | 0.26 | 1 de 104 | 21 de 104 |
| 2025 | prueba | 693 | 0.33 | 0.43 | 0.48 | 0.93 | 0.54 | 0.9 | 0.27 | 2 de 47 | 7 de 47 |

## E3 · Reparto de brigadas: las tres estrategias con los mismos casos

Promedio por grupo de casos. Costo del plan, minutos y primera llegada: menos es mejor. Porcentajes: más es mejor.

| grupo | metodo | costo_del_plan | demanda_cubierta_pct | incendios_atendidos_pct | minutos_promedio | primera_llegada_graves_min | graves_a_tiempo_pct | graves_sin_brigada | casos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Días reales (2 a 6 incendios) | La más cercana | 25807.1 | 41.6 | 100.0 | 30.0 | 27.4 | 60.6 | 0.0 | 40 |
| Días reales (2 a 6 incendios) | Voraz por nivel | 1988.6 | 98.0 | 97.8 | 33.2 | 27.4 | 59.6 | 0.0 | 40 |
| Días reales (2 a 6 incendios) | Húngaro | 1967.0 | 98.0 | 97.8 | 32.5 | 26.9 | 60.6 | 0.0 | 40 |
| Combinados de 5 incendios | La más cercana | 31566.5 | 44.8 | 100.0 | 27.5 | 24.5 | 71.7 | 0.0 | 30 |
| Combinados de 5 incendios | Voraz por nivel | 3103.9 | 95.0 | 93.3 | 33.9 | 23.8 | 76.5 | 0.0 | 30 |
| Combinados de 5 incendios | Húngaro | 3074.4 | 95.0 | 93.3 | 32.5 | 23.0 | 77.6 | 0.0 | 30 |
| Combinados de 10 incendios | La más cercana | 67465.0 | 42.1 | 100.0 | 29.7 | 25.1 | 66.4 | 0.0 | 30 |
| Combinados de 10 incendios | Voraz por nivel | 34052.2 | 50.6 | 41.0 | 30.3 | 24.6 | 62.5 | 1.1 | 30 |
| Combinados de 10 incendios | Húngaro | 33908.0 | 50.6 | 43.0 | 27.8 | 21.8 | 69.0 | 0.9 | 30 |
| Combinados de 20 incendios | La más cercana | 134584.1 | 26.7 | 60.0 | 32.4 | 24.4 | 46.0 | 2.4 | 30 |
| Combinados de 20 incendios | Voraz por nivel | 92959.7 | 26.7 | 17.8 | 31.3 | 25.4 | 34.1 | 3.7 | 30 |
| Combinados de 20 incendios | Húngaro | 92766.8 | 26.7 | 19.0 | 28.5 | 22.1 | 43.9 | 3.5 | 30 |

Costo del plan del húngaro, caso por caso: contra voraz por nivel: mejor en 95, igual en 35 y peor en 0 casos; contra la más cercana: mejor en 130, igual en 0 y peor en 0 casos.
