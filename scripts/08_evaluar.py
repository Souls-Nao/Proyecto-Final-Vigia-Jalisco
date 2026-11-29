# 08_evaluar.py
# Evaluación final: mide con los mismos casos de prueba las tres estrategias de reparto de
# brigadas (la más cercana, voraz y húngaro) y resume qué tan bien clasifica el algoritmo base.
# Responde las preguntas E1, E2 y E3 del plan de evaluación (docs/04_plan_de_evaluacion.md);
# E4 (tiempo de cálculo) lo miden scripts/medir_agrupamiento.py y scripts/medir_tiempos.py.
# Lee:     web/datos/rutas_piloto.json y web/datos/escenarios_piloto.json   (script 06)
#          datos/procesados/incendios_clasificados.csv                      (script 05)
#          reportes/tiempos_agrupamiento.csv y reportes/tiempos_algoritmos.csv (mediciones)
# Escribe: reportes/evaluacion_estrategias.csv   (cada escenario con cada método)
#          reportes/evaluacion.md                (las tablas, para el reporte)
#          web/datos/resultados.json             (lo que muestra la página "Resultados")
# Uso:     python scripts/08_evaluar.py          (tarda unos segundos)

import json
import random
from datetime import date

import pandas as pd

import config
import plan_ataque

METODOS = ["cercana", "voraz", "hungaro"]
NOMBRES_METODO = {"cercana": "La más cercana", "voraz": "Voraz por nivel", "hungaro": "Húngaro"}


# ---------------------------------------------------------------------------
# 1. Casos de prueba
# ---------------------------------------------------------------------------

def leer_datos_piloto():
    """Lee las rutas y los escenarios que escribió el script 06."""
    for nombre in ["rutas_piloto.json", "escenarios_piloto.json"]:
        if not (config.CARPETA_WEB_DATOS / nombre).exists():
            raise SystemExit(f"No se encontró web/datos/{nombre}. Corre primero el script 06.")
    rutas = json.loads((config.CARPETA_WEB_DATOS / "rutas_piloto.json").read_text(encoding="utf-8"))
    escenarios = json.loads((config.CARPETA_WEB_DATOS / "escenarios_piloto.json").read_text(encoding="utf-8"))
    return rutas, escenarios


def casos_reales(escenarios):
    """Un caso por cada día real con varios incendios a la vez en la región piloto."""
    casos = []
    for escenario in escenarios["escenarios"]:
        incendios = [{"id": i, **escenarios["incendios"][i]} for i in escenario["incendios"]]
        casos.append({"caso": escenario["id"], "tipo": "real", "incendios": incendios})
    return casos


def casos_combinados(escenarios):
    """Escenarios más grandes: incendios reales de distintos días, elegidos al azar (con semilla fija)."""
    azar = random.Random(config.SEMILLA_EVALUACION)
    todos = sorted(escenarios["incendios"])
    casos = []
    for tamanio in config.TAMANIOS_ESCENARIOS_COMBINADOS:
        for numero in range(1, config.ESCENARIOS_POR_TAMANIO + 1):
            elegidos = azar.sample(todos, tamanio)
            incendios = [{"id": i, **escenarios["incendios"][i]} for i in elegidos]
            casos.append({"caso": f"C{tamanio}-{numero:02d}", "tipo": "combinado", "incendios": incendios})
    return casos


# ---------------------------------------------------------------------------
# 2. Correr las tres estrategias con cada caso
# ---------------------------------------------------------------------------

def llegadas_oportunas(plan, incendios):
    """Parte de los incendios altos y críticos cuya primera brigada llega en MINUTOS_LLEGADA_OPORTUNA o menos."""
    graves = [i["id"] for i in incendios if i["nivel"] in ("alto", "critico")]
    if not graves:
        return None
    primera = {}
    for a in plan["asignaciones"]:
        if a["tipo"] == "terrestre":
            primera[a["incendio"]] = min(a["minutos"], primera.get(a["incendio"], float("inf")))
    a_tiempo = sum(1 for i in graves if primera.get(i, float("inf")) <= config.MINUTOS_LLEGADA_OPORTUNA)
    return round(100 * a_tiempo / len(graves))


def costo_del_plan(plan, incendios):
    """El costo que el método húngaro busca hacer mínimo, calculado igual para los tres métodos.

    Cada brigada enviada cuesta sus minutos de llegada por el peso del nivel del incendio, y cada
    brigada pedida que no se pudo mandar cuesta MINUTOS_SIN_CUBRIR por ese mismo peso. Así un plan
    no "gana" por mandar menos brigadas.
    """
    nivel_de = {i["id"]: i["nivel"] for i in incendios}
    enviadas = sum(a["minutos"] * config.PESO_NIVEL[nivel_de[a["incendio"]]]
                   for a in plan["asignaciones"] if a["tipo"] == "terrestre")
    faltantes = sum(config.MINUTOS_SIN_CUBRIR * config.PESO_NIVEL[nivel_de[i]] * n
                    for i, n in plan["brigadas_faltantes"].items())
    return round(enviadas + faltantes, 1)


def evaluar_caso(caso, rutas, bases):
    """Corre los tres métodos con el mismo caso y devuelve un renglón de métricas por método."""
    renglones = []
    for metodo in METODOS:
        plan = plan_ataque.generar_plan(caso["incendios"], rutas["brigadas"], bases, rutas["tiempos"], metodo=metodo)
        metricas = plan_ataque.metricas_del_plan(plan, caso["incendios"])
        terrestres = [a for a in plan["asignaciones"] if a["tipo"] == "terrestre"]
        atendidos = {a["incendio"] for a in terrestres}
        renglones.append({
            "caso": caso["caso"], "tipo": caso["tipo"], "incendios": len(caso["incendios"]), "metodo": metodo,
            "costo_del_plan": costo_del_plan(plan, caso["incendios"]),
            **metricas,
            "minutos_promedio": round(sum(a["minutos"] for a in terrestres) / len(terrestres), 1) if terrestres else None,
            "incendios_atendidos_pct": round(100 * len(atendidos) / len(caso["incendios"])),
            "graves_a_tiempo_pct": llegadas_oportunas(plan, caso["incendios"]),
        })
    return renglones


def nombre_de_grupo(fila):
    """Nombre del grupo de casos: los días reales, o los combinados de cierto tamaño."""
    return "Días reales (2 a 6 incendios)" if fila["tipo"] == "real" else f"Combinados de {fila['incendios']} incendios"


def resumen_estrategias(tabla):
    """Promedia las métricas por grupo de casos y por método."""
    tabla = tabla.assign(grupo=tabla.apply(nombre_de_grupo, axis=1))
    columnas = ["costo_del_plan", "demanda_cubierta_pct", "incendios_atendidos_pct", "minutos_promedio",
                "primera_llegada_graves_min", "graves_a_tiempo_pct", "graves_sin_brigada"]
    resumen = tabla.groupby(["grupo", "metodo"], sort=False)[columnas].mean().round(1).reset_index()
    casos = tabla.groupby("grupo", sort=False)["caso"].nunique()
    resumen["casos"] = resumen["grupo"].map(casos)
    return resumen


def hungaro_contra(tabla, otro):
    """Cuenta en cuántos casos el húngaro tiene menor costo que otro método, en cuántos empata y en cuántos pierde."""
    costos = tabla.pivot(index="caso", columns="metodo", values="costo_del_plan")
    diferencia = costos["hungaro"] - costos[otro]
    return {"mejor": int((diferencia < -0.05).sum()), "empate": int((diferencia.abs() <= 0.05).sum()),
            "peor": int((diferencia > 0.05).sum())}


# ---------------------------------------------------------------------------
# 3. Algoritmo base: qué tan bien clasifica (E1 y E2)
# ---------------------------------------------------------------------------

def posicion(nivel):
    """Convierte un nivel en número: bajo 0, medio 1, alto 2, crítico 3."""
    return config.NIVELES.index(nivel)


def nivel_solo_por_puntos(n_puntos):
    """Referencia mínima del plan de evaluación (E2): el nivel según el número de puntos de calor."""
    cortes = config.PUNTOS_SEVERIDAD          # 5, 15 y 40 puntos
    return config.NIVELES[sum(1 for corte in cortes if n_puntos >= corte)]


def evaluar_clasificacion(clasificados):
    """Precisión y sensibilidad del paso A, y exactitud del paso B frente a dos referencias, por año."""
    reales_2024 = clasificados[(clasificados["anio"] == config.ANIO_ENTRENAMIENTO) & (clasificados["conafor_coincide"] == 1)]
    mas_comun = reales_2024["nivel_real"].mode()[0]          # la referencia "adivinar siempre lo más común"
    filas = []
    for anio in config.ANIOS:
        datos = clasificados[clasificados["anio"] == anio]
        aciertos = ((datos["es_real"] == 1) & (datos["conafor_coincide"] == 1)).sum()
        ambos = datos[(datos["es_real"] == 1) & (datos["conafor_coincide"] == 1)]
        real = ambos["nivel_real"].apply(posicion)
        reglas = ambos["nivel"].apply(posicion)
        puntos = ambos["n_puntos"].apply(nivel_solo_por_puntos).apply(posicion)
        criticos = ambos[ambos["nivel_real"] == "critico"]
        filas.append({
            "anio": anio,
            "uso": "ajuste" if anio == config.ANIO_ENTRENAMIENTO else "prueba",
            "clasificados_reales": int((datos["es_real"] == 1).sum()),
            "precision": round(aciertos / (datos["es_real"] == 1).sum(), 2),
            "sensibilidad": round(aciertos / (datos["conafor_coincide"] == 1).sum(), 2),
            "nivel_exacto_reglas": round((reglas == real).mean(), 2),
            "nivel_mas_menos_uno_reglas": round(((reglas - real).abs() <= 1).mean(), 2),
            "nivel_exacto_solo_puntos": round((puntos == real).mean(), 2),
            "nivel_mas_menos_uno_solo_puntos": round(((puntos - real).abs() <= 1).mean(), 2),
            "nivel_exacto_mas_comun": round((real == posicion(mas_comun)).mean(), 2),
            "criticos_como_bajos_reglas": f"{int((criticos['nivel'] == 'bajo').sum())} de {len(criticos)}",
            "criticos_como_bajos_solo_puntos":
                f"{int((criticos['n_puntos'].apply(nivel_solo_por_puntos) == 'bajo').sum())} de {len(criticos)}",
        })
    return pd.DataFrame(filas), mas_comun


# ---------------------------------------------------------------------------
# 4. Escribir los resultados
# ---------------------------------------------------------------------------

def tabla_markdown(tabla):
    """Convierte una tabla en texto Markdown, para el reporte."""
    encabezado = "| " + " | ".join(str(c) for c in tabla.columns) + " |"
    separador = "| " + " | ".join("---" for _ in tabla.columns) + " |"
    renglones = ["| " + " | ".join("—" if pd.isna(v) else str(v) for v in fila) + " |" for fila in tabla.values]
    return "\n".join([encabezado, separador] + renglones)


def texto_comparacion(comparacion):
    """Escribe en palabras cómo le fue al húngaro contra los otros dos métodos."""
    return "; ".join(f"contra {NOMBRES_METODO[otro].lower()}: mejor en {c['mejor']}, igual en {c['empate']} "
                     f"y peor en {c['peor']} casos" for otro, c in comparacion.items())


def escribir_reporte(resumen, comparacion, clasificacion, mas_comun):
    """Escribe reportes/evaluacion.md con las tablas de la evaluación."""
    texto = [
        "# Evaluación final (generada por scripts/08_evaluar.py)",
        f"Generada el {date.today().isoformat()}. No se edita a mano: se vuelve a correr el script.",
        "## E1 y E2 · Algoritmo base: qué tan bien clasifica",
        f"Referencia «el más común»: siempre decir «{mas_comun}» (el nivel real más común en 2024).",
        tabla_markdown(clasificacion),
        "## E3 · Reparto de brigadas: las tres estrategias con los mismos casos",
        "Promedio por grupo de casos. Costo del plan, minutos y primera llegada: menos es mejor. "
        "Porcentajes: más es mejor.",
        tabla_markdown(resumen.assign(metodo=resumen["metodo"].map(NOMBRES_METODO))),
        "Costo del plan del húngaro, caso por caso: " + texto_comparacion(comparacion) + ".",
    ]
    destino = config.CARPETA_REPORTES / "evaluacion.md"
    destino.write_text("\n\n".join(texto) + "\n", encoding="utf-8")
    return destino


def leer_mediciones():
    """Lee las mediciones de tiempo que ya existen (complejidad del algoritmo base y del reparto)."""
    medidas = {}
    for nombre in ["tiempos_agrupamiento", "tiempos_algoritmos"]:
        archivo = config.CARPETA_REPORTES / f"{nombre}.csv"
        medidas[nombre] = pd.read_csv(archivo).to_dict(orient="records") if archivo.exists() else []
    return medidas


def escribir_json(resumen, comparacion, clasificacion, mas_comun, tabla):
    """Escribe web/datos/resultados.json para la página de resultados."""
    contenido = {
        "generado": date.today().isoformat(),
        "minutos_llegada_oportuna": config.MINUTOS_LLEGADA_OPORTUNA,
        "minutos_sin_cubrir": config.MINUTOS_SIN_CUBRIR,
        "peso_nivel": config.PESO_NIVEL,
        "nombres_metodo": NOMBRES_METODO,
        "casos": {"reales": int((tabla["tipo"] == "real").sum() / len(METODOS)),
                  "combinados": int((tabla["tipo"] == "combinado").sum() / len(METODOS)),
                  "tamanios_combinados": config.TAMANIOS_ESCENARIOS_COMBINADOS,
                  "por_tamanio": config.ESCENARIOS_POR_TAMANIO},
        "estrategias": resumen.astype(object).where(resumen.notna(), None).to_dict(orient="records"),
        "hungaro_contra": comparacion,
        "clasificacion": clasificacion.to_dict(orient="records"),
        "nivel_mas_comun": mas_comun,
        **leer_mediciones(),
    }
    destino = config.CARPETA_WEB_DATOS / "resultados.json"
    destino.write_text(json.dumps(contenido, ensure_ascii=False, indent=1), encoding="utf-8")
    return destino


def main():
    if not config.ARCHIVO_CLASIFICADOS.exists():
        raise SystemExit(f"No se encontró {config.ARCHIVO_CLASIFICADOS}. Corre primero el script 05.")
    rutas, escenarios = leer_datos_piloto()
    bases = {base["id"]: base for base in rutas["bases"]}

    print("1. Reparto de brigadas: tres estrategias con los mismos casos")
    casos = casos_reales(escenarios) + casos_combinados(escenarios)
    tabla = pd.DataFrame([renglon for caso in casos for renglon in evaluar_caso(caso, rutas, bases)])
    tabla.to_csv(config.CARPETA_REPORTES / "evaluacion_estrategias.csv", index=False)
    resumen = resumen_estrategias(tabla)
    comparacion = {otro: hungaro_contra(tabla, otro) for otro in ["voraz", "cercana"]}
    print(resumen.to_string(index=False))
    print("  Costo del húngaro caso por caso:", texto_comparacion(comparacion))

    print("2. Algoritmo base: qué tan bien clasifica (2024 ajuste, 2025 prueba)")
    clasificacion, mas_comun = evaluar_clasificacion(pd.read_csv(config.ARCHIVO_CLASIFICADOS, keep_default_na=False))
    print(clasificacion.to_string(index=False))

    print("Listo:", escribir_reporte(resumen, comparacion, clasificacion, mas_comun))
    print("      ", escribir_json(resumen, comparacion, clasificacion, mas_comun, tabla))


if __name__ == "__main__":
    main()
