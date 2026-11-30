# probar_evaluacion.py
# Comprueba la evaluación final (scripts/08_evaluar.py):
#   1) el costo del plan, con el caso pequeño de pruebas/probar_plan.py calculado a mano, y
#   2) que el húngaro NUNCA tenga más costo que los otros dos métodos en los casos de prueba
#      (es el método óptimo para ese costo; si alguna vez pierde, hay un error).
# Lee:     web/datos/rutas_piloto.json y web/datos/escenarios_piloto.json (para la parte 2).
# Escribe: nada. Si todo está bien, termina con "Todas las pruebas pasaron."
# Uso:     python pruebas/probar_evaluacion.py

import importlib
import sys
from pathlib import Path

# Los scripts viven en la carpeta scripts/. Se agrega a la lista de lugares donde Python busca.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import plan_ataque
from probar_plan import BASES, BRIGADAS, INCENDIOS, TIEMPOS

# El nombre del script empieza con número, así que se importa de esta forma.
evaluar = importlib.import_module("08_evaluar")


def costo(metodo):
    """Costo del plan del caso pequeño con el método indicado."""
    plan = plan_ataque.generar_plan(INCENDIOS, BRIGADAS, BASES, TIEMPOS, metodo=metodo)
    return evaluar.costo_del_plan(plan, INCENDIOS)


def probar_costo_a_mano():
    """Pesos: medio 2, bajo 1. Cada brigada que falta cuesta 1000 minutos por su peso."""
    # Húngaro: 2×(11+11) + 2×(12+12) = 92, y a I3 (bajo) le falta 1 brigada: 92 + 1000×1 = 1092.
    assert costo("hungaro") == 1092, costo("hungaro")
    # Voraz: 2×(10+10) + 2×(40+40) = 200, y a I3 le falta 1: 200 + 1000 = 1200.
    assert costo("voraz") == 1200, costo("voraz")
    # Más cercana: 1×5 + 2×10 + 2×40 = 105, y a I1 e I2 (medios) les falta 1 a cada uno: 105 + 2×1000×2 = 4105.
    assert costo("cercana") == 4105, costo("cercana")
    print("Costo del plan calculado a mano: correcto")


def probar_hungaro_nunca_pierde():
    """En todos los casos de la evaluación, el húngaro tiene un costo menor o igual que los otros dos."""
    rutas, escenarios = evaluar.leer_datos_piloto()
    bases = {base["id"]: base for base in rutas["bases"]}
    casos = evaluar.casos_reales(escenarios) + evaluar.casos_combinados(escenarios)
    for caso in casos:
        costos = {r["metodo"]: r["costo_del_plan"] for r in evaluar.evaluar_caso(caso, rutas, bases)}
        assert costos["hungaro"] <= costos["voraz"] + 0.05, (caso["caso"], costos)
        assert costos["hungaro"] <= costos["cercana"] + 0.05, (caso["caso"], costos)
    print(f"El húngaro nunca pierde en los {len(casos)} casos: correcto")


if __name__ == "__main__":
    probar_costo_a_mano()
    probar_hungaro_nunca_pierde()
    print("Todas las pruebas pasaron.")
