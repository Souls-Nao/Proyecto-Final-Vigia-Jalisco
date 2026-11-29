# medir_tiempos.py
# Mide cuánto tardan las tres estrategias de reparto de brigadas cuando el problema crece, para
# comprobar con datos la complejidad que se calcula en papel.
# Los escenarios de esta medición son INVENTADOS (al azar, con semilla fija para que se puedan
# repetir): los días reales tienen como mucho 6 incendios, muy pocos para ver cómo crece el tiempo.
# Lee:     nada.
# Escribe: reportes/tiempos_algoritmos.csv
# Uso:     python scripts/medir_tiempos.py      (tarda menos de un minuto)

import math
import random
import time

import pandas as pd

import config
import plan_ataque

# Tamaños que se prueban: número de incendios simultáneos. Hay el doble de brigadas que de incendios.
TAMANIOS = [5, 10, 20, 40, 80, 160, 320]
REPETICIONES = 5            # se corre varias veces y se toma el tiempo más bajo (el menos afectado por la computadora)
SEMILLA = 2026              # misma semilla, mismos escenarios cada vez que se corre
METODOS = ["cercana", "voraz", "hungaro"]


def escenario_al_azar(n_incendios, azar):
    """Inventa un escenario: incendios con nivel al azar, bases y tiempos de llegada al azar."""
    bases = {f"B{i}": {"lat": azar.uniform(20.4, 20.95), "lon": azar.uniform(-103.9, -103.15)} for i in range(6)}
    incendios = [{"id": f"I{i}", "nivel": azar.choice(config.NIVELES), "inicio": f"2025-04-15T{i % 24:02d}:00",
                  "lat": azar.uniform(20.4, 20.95), "lon": azar.uniform(-103.9, -103.15)} for i in range(n_incendios)]
    # Tiempos de 5 a 120 minutos: el rango de los tiempos reales de la región piloto (de 6 a 113).
    tiempos = {incendio["id"]: {base: round(azar.uniform(5, 120), 1) for base in bases} for incendio in incendios}
    nombres_base = list(bases)
    brigadas = [{"id": f"BR{i}", "base": nombres_base[i % len(nombres_base)], "tipo": "terrestre"}
                for i in range(2 * n_incendios)]
    return incendios, brigadas, bases, tiempos


def medir(metodo, incendios, brigadas, bases, tiempos):
    """Devuelve los milisegundos que tarda un método, el mejor de varias corridas."""
    mejor = math.inf
    for _ in range(REPETICIONES):
        inicio = time.perf_counter()
        plan_ataque.generar_plan(incendios, brigadas, bases, tiempos, metodo=metodo)
        mejor = min(mejor, time.perf_counter() - inicio)
    return mejor * 1000


def exponente(filas, metodo):
    """Estima el exponente k de la complejidad (tiempo ≈ c·nᵏ) con los dos tamaños más grandes."""
    # Si al duplicar n el tiempo se multiplica por 4, k = 2; si se multiplica por 8, k = 3.
    a, b = [f for f in filas if f["metodo"] == metodo][-2:]
    return math.log(b["milisegundos"] / a["milisegundos"]) / math.log(b["incendios"] / a["incendios"])


def main():
    azar = random.Random(SEMILLA)
    filas = []
    for n in TAMANIOS:
        incendios, brigadas, bases, tiempos = escenario_al_azar(n, azar)
        lugares = sum(plan_ataque.demanda_de(incendio)["brigadas"] for incendio in incendios)
        for metodo in METODOS:
            filas.append({"incendios": n, "brigadas": len(brigadas), "lugares_pedidos": lugares,
                          "metodo": metodo, "milisegundos": round(medir(metodo, incendios, brigadas, bases, tiempos), 3)})
        print(f"  {n} incendios listos")

    tabla = pd.DataFrame(filas)
    destino = config.CARPETA_REPORTES / "tiempos_algoritmos.csv"
    destino.parent.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(destino, index=False)

    print("\nMilisegundos por estrategia (el mejor de", REPETICIONES, "corridas):")
    print(tabla.pivot(index="incendios", columns="metodo", values="milisegundos")[METODOS].to_string())
    print("\nExponente estimado (tiempo ≈ c·nᵏ, con los dos tamaños más grandes):")
    for metodo in METODOS:
        print(f"  {metodo:<8} k ≈ {exponente(filas, metodo):.1f}")
    print("Listo: guardado en", destino)


if __name__ == "__main__":
    main()
