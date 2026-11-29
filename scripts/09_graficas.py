# 09_graficas.py
# Dibuja las gráficas de la evaluación final, para la página "Resultados" y para el reporte.
# Lee:     web/datos/resultados.json            (script 08)
#          reportes/tiempos_agrupamiento.csv    (scripts/medir_agrupamiento.py)
#          reportes/tiempos_algoritmos.csv      (scripts/medir_tiempos.py)
#          web/datos/rutas_piloto.json y escenarios_piloto.json   (script 06, para el mapa de rutas)
# Escribe: web/img/*.png                        (cinco gráficas: cuatro de resultados y el mapa de rutas)
# Uso:     python scripts/09_graficas.py

import json
import math

import matplotlib
matplotlib.use("Agg")                    # dibuja en archivos, sin abrir ventanas
import matplotlib.pyplot as plt
import pandas as pd

import config
import plan_ataque

CARPETA_IMG = config.CARPETA_WEB_DATOS.parent / "img"
METODOS = ["cercana", "voraz", "hungaro"]
# Tres colores que se distinguen también con daltonismo (paleta validada con contraste y
# separación para los tres tipos de daltonismo). Cada método conserva su color en todas las gráficas.
COLOR = {"cercana": "#2a78d6", "voraz": "#eb6834", "hungaro": "#1baf7a"}
TINTA = "#0b0b0b"
TINTA_SUAVE = "#52514e"
FONDO = "#fcfcfb"

plt.rcParams.update({
    "font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 10,
    "axes.edgecolor": "#c9c7c0", "axes.labelcolor": TINTA_SUAVE, "axes.titlesize": 11,
    "axes.titleweight": "bold", "axes.titlecolor": TINTA, "xtick.color": TINTA_SUAVE,
    "ytick.color": TINTA_SUAVE, "figure.facecolor": FONDO, "axes.facecolor": FONDO,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
})


def guardar(figura, nombre):
    """Guarda una gráfica en web/img/ y la cierra."""
    CARPETA_IMG.mkdir(parents=True, exist_ok=True)
    figura.savefig(CARPETA_IMG / nombre, dpi=150, bbox_inches="tight")
    plt.close(figura)
    print("  ", CARPETA_IMG / nombre)


def barras_por_metodo(eje, tabla, columna, titulo, nombres):
    """Barras agrupadas: un grupo por tipo de caso y una barra por método, con su valor encima."""
    grupos = list(dict.fromkeys(tabla["grupo"]))
    ancho = 0.26
    for posicion, metodo in enumerate(METODOS):
        valores = [tabla[(tabla["grupo"] == g) & (tabla["metodo"] == metodo)][columna].iloc[0] for g in grupos]
        xs = [i + (posicion - 1) * (ancho + 0.02) for i in range(len(grupos))]
        eje.bar(xs, valores, ancho, color=COLOR[metodo], label=nombres[metodo], zorder=2)
        for x, v in zip(xs, valores):
            eje.text(x, v, f"{v:.0f}", ha="center", va="bottom", fontsize=7.5, color=TINTA_SUAVE)
    eje.set_xticks(range(len(grupos)))
    eje.set_xticklabels([g.replace(" incendios", "").replace("Días reales (2 a 6)", "Días reales\n(2 a 6)")
                         .replace("Combinados de ", "Combinados\nde ") for g in grupos], fontsize=8.5)
    eje.set_title(titulo, loc="left")
    eje.grid(axis="y", color="#e6e4dd", zorder=0)


def grafica_estrategias(resultados):
    """Cuatro métricas del reparto, con los tres métodos lado a lado."""
    tabla = pd.DataFrame(resultados["estrategias"]).fillna(0)
    nombres = resultados["nombres_metodo"]
    figura, ejes = plt.subplots(2, 2, figsize=(10, 6.4))
    barras_por_metodo(ejes[0][0], tabla, "demanda_cubierta_pct", "Brigadas pedidas que sí se mandan (%)", nombres)
    barras_por_metodo(ejes[0][1], tabla, "incendios_atendidos_pct", "Incendios con al menos una brigada (%)", nombres)
    barras_por_metodo(ejes[1][0], tabla, "primera_llegada_graves_min",
                      "Primera llegada a incendios altos y críticos (min, menos es mejor)", nombres)
    barras_por_metodo(ejes[1][1], tabla, "graves_a_tiempo_pct",
                      f"Altos y críticos con brigada en {resultados['minutos_llegada_oportuna']} min o menos (%)", nombres)
    ejes[0][0].legend(loc="upper right", fontsize=8.5)
    figura.tight_layout()
    guardar(figura, "estrategias_metricas.png")


def grafica_crecimiento(tabla, columna_n, series, titulo, etiqueta_n, nombre):
    """Tiempo de cálculo contra tamaño, en escala logarítmica, con una línea por serie."""
    figura, eje = plt.subplots(figsize=(7.2, 4.2))
    for serie, (filtro, color, etiqueta) in series.items():
        datos = tabla[filtro(tabla)].sort_values(columna_n)
        eje.plot(datos[columna_n], datos["milisegundos"], color=color, linewidth=2, marker="o",
                 markersize=6, label=etiqueta, zorder=3)
        ultimo = datos.iloc[-1]
        eje.annotate(f"{ultimo['milisegundos']:.1f} ms", (ultimo[columna_n], ultimo["milisegundos"]),
                     textcoords="offset points", xytext=(6, 0), va="center", fontsize=8.5, color=TINTA_SUAVE)
    eje.set_xscale("log")
    eje.set_yscale("log")
    # Números normales (0.1, 1, 10, 100) en lugar de potencias de 10, para leerlos fácil.
    numeros = matplotlib.ticker.FuncFormatter(lambda valor, _: f"{valor:g}")
    eje.xaxis.set_major_formatter(numeros)
    eje.yaxis.set_major_formatter(numeros)
    eje.set_xlabel(etiqueta_n)
    eje.set_ylabel("milisegundos (escala logarítmica)")
    eje.set_title(titulo, loc="left")
    eje.grid(color="#e6e4dd", which="major", zorder=0)
    eje.legend(fontsize=9)
    figura.tight_layout()
    guardar(figura, nombre)


def grafica_clasificacion(resultados):
    """Año de prueba (2025): las reglas contra la referencia que solo usa el número de puntos."""
    prueba = [f for f in resultados["clasificacion"] if f["uso"] == "prueba"][0]
    def sin_bajos(texto):
        bajos, total = [int(x) for x in texto.split(" de ")]
        return 100 * (1 - bajos / total)
    metricas = ["Mismo nivel que la\nComisión Nacional\nForestal", "Mismo nivel o\nuno de diferencia",
                "Críticos que NO\nse llaman bajos"]
    reglas = [100 * prueba["nivel_exacto_reglas"], 100 * prueba["nivel_mas_menos_uno_reglas"],
              sin_bajos(prueba["criticos_como_bajos_reglas"])]
    puntos = [100 * prueba["nivel_exacto_solo_puntos"], 100 * prueba["nivel_mas_menos_uno_solo_puntos"],
              sin_bajos(prueba["criticos_como_bajos_solo_puntos"])]
    figura, eje = plt.subplots(figsize=(7.2, 4.0))
    ancho = 0.36
    for desplazamiento, valores, color, etiqueta in [(-0.19, reglas, COLOR["cercana"], "Reglas (algoritmo base)"),
                                                     (0.19, puntos, COLOR["voraz"], "Solo número de puntos (referencia)")]:
        xs = [i + desplazamiento for i in range(3)]
        eje.bar(xs, valores, ancho, color=color, label=etiqueta, zorder=2)
        for x, v in zip(xs, valores):
            eje.text(x, v + 1, f"{v:.0f} %", ha="center", va="bottom", fontsize=8.5, color=TINTA_SUAVE)
    eje.axhline(100 * prueba["nivel_exacto_mas_comun"], color=TINTA_SUAVE, linestyle="--", linewidth=1,
                label=f"Adivinar siempre «{resultados['nivel_mas_comun']}»: "
                      f"{100 * prueba['nivel_exacto_mas_comun']:.0f} % con el mismo nivel")
    eje.set_xticks(range(3))
    eje.set_xticklabels(metricas)
    eje.set_ylim(0, 110)
    eje.set_ylabel("% de los incendios de 2025")
    eje.set_title("Nivel de severidad en el año de prueba (2025)", loc="left")
    eje.grid(axis="y", color="#e6e4dd", zorder=0)
    eje.legend(loc="upper left", fontsize=8.5)
    figura.tight_layout()
    guardar(figura, "clasificacion_niveles.png")


def grafica_rutas():
    """Mapa del primer escenario real: las rutas por camino (Dijkstra) de las brigadas que manda el húngaro."""
    rutas = json.loads((config.CARPETA_WEB_DATOS / "rutas_piloto.json").read_text(encoding="utf-8"))
    escenarios = json.loads((config.CARPETA_WEB_DATOS / "escenarios_piloto.json").read_text(encoding="utf-8"))
    escenario = escenarios["escenarios"][0]                  # el día con más incendios a la vez
    incendios = [{"id": i, **escenarios["incendios"][i]} for i in escenario["incendios"]]
    bases = {base["id"]: base for base in rutas["bases"]}
    plan = plan_ataque.generar_plan(incendios, rutas["brigadas"], bases, rutas["tiempos"], metodo="hungaro")
    # Cada pareja incendio–base que usa el plan se dibuja una vez, aunque vayan varias brigadas.
    parejas = sorted({(a["incendio"], a["base"]) for a in plan["asignaciones"]})

    figura, eje = plt.subplots(figsize=(8.6, 6.4))
    for numero, (incendio_id, base_id) in enumerate(parejas):
        trazo = rutas["rutas"][f"{incendio_id}|{base_id}"]
        eje.plot([p[1] for p in trazo], [p[0] for p in trazo], color=COLOR["cercana"], linewidth=2.2,
                 label="Ruta por camino (Dijkstra)" if numero == 0 else None, zorder=2)
    # La ruta llega al punto de acceso: el cruce de caminos más cercano al incendio. El último tramo
    # (sin camino para vehículos) se dibuja punteado.
    for numero, incendio in enumerate(incendios):
        acceso = rutas["accesos"][incendio["id"]]
        eje.plot([acceso["lon"], incendio["lon"]], [acceso["lat"], incendio["lat"]], color=TINTA_SUAVE,
                 linewidth=1.4, linestyle=":", zorder=3,
                 label="Del último cruce de caminos al incendio" if numero == 0 else None)
    for base in bases.values():
        eje.scatter(base["lon"], base["lat"], marker="s", s=90, color=TINTA, zorder=4,
                    label="Base de brigadas (hipotética)" if base["id"] == "B1" else None)
        eje.annotate(base["nombre"].replace("Base hipotética ", ""), (base["lon"], base["lat"]), textcoords="offset points",
                     xytext=(7, -12), fontsize=8.5, color=TINTA_SUAVE)
    color_nivel = {"bajo": "#4caf50", "medio": "#f2c200", "alto": "#f57c00", "critico": "#c62828"}
    nombre_nivel = {"bajo": "bajo", "medio": "medio", "alto": "alto", "critico": "crítico"}
    for nivel in config.NIVELES:
        del_nivel = [i for i in incendios if i["nivel"] == nivel]
        if del_nivel:
            eje.scatter([i["lon"] for i in del_nivel], [i["lat"] for i in del_nivel], s=150, color=color_nivel[nivel],
                        edgecolors=TINTA, linewidths=1.2, zorder=5, label=f"Incendio {nombre_nivel[nivel]}")
    # Un grado de longitud mide menos que uno de latitud: se corrige para que el mapa no se vea estirado.
    eje.set_aspect(1 / math.cos(math.radians(20.7)))
    eje.set_xticks([])
    eje.set_yticks([])
    for borde in eje.spines.values():
        borde.set_visible(True)
        borde.set_color("#c9c7c0")
    meses = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre",
             "octubre", "noviembre", "diciembre"]
    anio, mes, dia = escenario["fecha"].split("-")
    eje.set_title(f"Rutas del reparto con el método húngaro · {int(dia)} de {meses[int(mes) - 1]} de {anio} "
                  f"({len(incendios)} incendios)", loc="left")
    eje.legend(loc="lower left", fontsize=8.5)
    figura.tight_layout()
    guardar(figura, "mapa_rutas.png")


def main():
    archivo = config.CARPETA_WEB_DATOS / "resultados.json"
    if not archivo.exists():
        raise SystemExit("No se encontró web/datos/resultados.json. Corre primero el script 08.")
    resultados = json.loads(archivo.read_text(encoding="utf-8"))
    nombres = resultados["nombres_metodo"]
    print("Gráficas:")
    grafica_estrategias(resultados)
    grafica_clasificacion(resultados)
    grafica_rutas()

    reparto = pd.DataFrame(resultados["tiempos_algoritmos"])
    grafica_crecimiento(
        reparto, "incendios",
        {m: (lambda t, m=m: t["metodo"] == m, COLOR[m], nombres[m]) for m in METODOS},
        "Tiempo de cálculo del reparto de brigadas", "incendios a la vez (escala logarítmica)",
        "tiempo_reparto.png")

    base = pd.DataFrame(resultados["tiempos_agrupamiento"])
    grafica_crecimiento(
        base, "n",
        {"dbscan": (lambda t: t["algoritmo"] == "dbscan", COLOR["cercana"], "DBSCAN (n = puntos de calor)"),
         "reglas": (lambda t: t["algoritmo"] == "reglas", COLOR["voraz"], "Reglas (n = incendios candidatos)")},
        "Tiempo de cálculo del algoritmo base", "n (escala logarítmica)", "tiempo_algoritmo_base.png")
    print("Listo.")


if __name__ == "__main__":
    main()
