# plan_ataque.py
# El mismo reparto de brigadas que hace web/js/plan.js, pero en Python. Sirve para tres cosas:
# correr el algoritmo con un día real desde la terminal, comprobar con pruebas que el reparto es
# correcto y medir tiempos (scripts/medir_tiempos.py). Si se cambia una regla aquí, hay que
# cambiarla en plan.js.
# Lee:     web/datos/rutas_piloto.json y web/datos/escenarios_piloto.json (solo al correrlo solo).
# Escribe: nada; muestra el plan en pantalla.
# Uso:     python scripts/plan_ataque.py            (el día con más incendios, escenario E01)
#          python scripts/plan_ataque.py E05        (otro escenario)
#
# Métodos: "voraz" (algoritmo base), "cercana" (referencia) y "hungaro" (propuesta óptima).
# Aquí el húngaro lo resuelve la librería SciPy; en plan.js está escrito paso a paso. Deben dar
# el mismo tiempo total: eso es lo que comprueba pruebas/probar_plan.py.

import json
import math
import sys

from scipy.optimize import linear_sum_assignment

import config


def demanda_de(incendio):
    """Devuelve lo que pide un incendio según la tabla de respuesta."""
    return config.TABLA_RESPUESTA[incendio["nivel"]]


def minutos_desde(tiempos, incendio_id, base_id):
    """Minutos que tarda una base en llegar por camino a un incendio. Si no hay camino, infinito."""
    return tiempos.get(incendio_id, {}).get(base_id, math.inf)


def llegada_mas_rapida(tiempos, incendio_id):
    """Minutos de la base que llega más rápido a un incendio."""
    return min(tiempos.get(incendio_id, {}).values(), default=math.inf)


def distancia_en_linea_recta(lat1, lon1, lat2, lon2):
    """Distancia en línea recta entre dos lugares, en kilómetros (fórmula del haversine)."""
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (math.sin(d_lat / 2) ** 2
         + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lon / 2) ** 2)
    return 6371 * 2 * math.asin(math.sqrt(a))     # 6371 km es el radio de la Tierra


def orden_de_atencion(incendios, tiempos):
    """Ordena los incendios: primero el nivel más grave; a igual nivel, el que se alcanza más rápido."""
    return sorted(incendios, key=lambda incendio: (-config.NIVELES.index(incendio["nivel"]),
                                                   llegada_mas_rapida(tiempos, incendio["id"])))


def tomar_la_mas_rapida(libres, tiempos, incendio_id):
    """Saca de la lista de libres la brigada que llega más rápido a un incendio; None si ninguna llega."""
    alcanzan = [b for b in libres if minutos_desde(tiempos, incendio_id, b["base"]) < math.inf]
    if not alcanzan:
        return None
    mejor = min(alcanzan, key=lambda b: minutos_desde(tiempos, incendio_id, b["base"]))
    libres.remove(mejor)
    return mejor


def nueva_asignacion(brigada, incendio, tiempos):
    """Arma el renglón de una asignación: qué brigada va a qué incendio y cuánto tarda."""
    return {"brigada": brigada["id"], "base": brigada["base"], "tipo": brigada["tipo"],
            "incendio": incendio["id"], "minutos": minutos_desde(tiempos, incendio["id"], brigada["base"])}


def repartir_voraz(en_orden, libres, tiempos, asignaciones):
    """Método voraz: en el orden de atención, cada incendio toma las brigadas libres más rápidas."""
    faltantes = {}
    for incendio in en_orden:
        pedidas = demanda_de(incendio)["brigadas"]
        dadas = 0
        while dadas < pedidas:
            brigada = tomar_la_mas_rapida(libres, tiempos, incendio["id"])
            if brigada is None:
                break
            asignaciones.append(nueva_asignacion(brigada, incendio, tiempos))
            dadas += 1
        faltantes[incendio["id"]] = pedidas - dadas
    return faltantes


def repartir_mas_cercana(incendios, libres, bases, tiempos, asignaciones):
    """Referencia: UNA brigada por incendio, por orden de detección, la más cercana en línea recta."""
    faltantes = {}
    for incendio in sorted(incendios, key=lambda i: i["inicio"]):
        pedidas = demanda_de(incendio)["brigadas"]
        if not libres:
            faltantes[incendio["id"]] = pedidas
            continue
        brigada = min(libres, key=lambda b: distancia_en_linea_recta(
            bases[b["base"]]["lat"], bases[b["base"]]["lon"], incendio["lat"], incendio["lon"]))
        libres.remove(brigada)
        asignaciones.append(nueva_asignacion(brigada, incendio, tiempos))
        faltantes[incendio["id"]] = pedidas - 1
    return faltantes


def costo_de(brigada, incendio, tiempos):
    """Costo de mandar una brigada a un lugar: minutos de llegada por el peso del nivel."""
    # Si la brigada es ficticia (None) o no puede llegar, cuesta como dejar el lugar sin cubrir.
    minutos = math.inf if brigada is None else minutos_desde(tiempos, incendio["id"], brigada["base"])
    if minutos == math.inf:
        minutos = config.MINUTOS_SIN_CUBRIR
    return minutos * config.PESO_NIVEL[incendio["nivel"]]


def repartir_hungaro(incendios, libres, tiempos, asignaciones):
    """Método húngaro con columnas repetidas: busca el reparto de menor tiempo total ponderado."""
    # Un incendio que pide 3 brigadas aparece 3 veces en la lista de lugares por cubrir.
    lugares = [incendio for incendio in incendios for _ in range(demanda_de(incendio)["brigadas"])]
    # La tabla debe ser cuadrada: se completa con brigadas ficticias (None) o con lugares ficticios.
    n = max(len(libres), len(lugares))
    filas = libres + [None] * (n - len(libres))
    costos = [[costo_de(brigada, lugares[c], tiempos) if c < len(lugares) else 0 for c in range(n)]
              for brigada in filas]
    _, columna_de = linear_sum_assignment(costos)
    faltantes = {incendio["id"]: demanda_de(incendio)["brigadas"] for incendio in incendios}
    for brigada, columna in zip(libres, columna_de):
        # Solo cuenta si le tocó un lugar real y sí puede llegar.
        if columna < len(lugares) and minutos_desde(tiempos, lugares[columna]["id"], brigada["base"]) < math.inf:
            asignaciones.append(nueva_asignacion(brigada, lugares[columna], tiempos))
            faltantes[lugares[columna]["id"]] -= 1
    return faltantes


def repartir_motobombas(en_orden, libres, tiempos, asignaciones):
    """Da a cada incendio que la pide la unidad con motobomba libre que llega más rápido."""
    sin_motobomba = []
    for incendio in en_orden:
        if not demanda_de(incendio)["motobomba"]:
            continue
        unidad = tomar_la_mas_rapida(libres, tiempos, incendio["id"])
        if unidad is None:
            sin_motobomba.append(incendio["id"])
        else:
            asignaciones.append(nueva_asignacion(unidad, incendio, tiempos))
    return sin_motobomba


def generar_plan(incendios, brigadas, bases, tiempos, metodo="voraz"):
    """Genera el plan de ataque con el método indicado. Devuelve un diccionario con el resultado."""
    terrestres = [b for b in brigadas if b["tipo"] == "terrestre"]
    motobombas = [b for b in brigadas if b["tipo"] == "motobomba"]
    en_orden = orden_de_atencion(incendios, tiempos)
    asignaciones = []
    if metodo == "hungaro":
        faltantes = repartir_hungaro(en_orden, terrestres, tiempos, asignaciones)
    elif metodo == "voraz":
        faltantes = repartir_voraz(en_orden, terrestres, tiempos, asignaciones)
    elif metodo == "cercana":
        faltantes = repartir_mas_cercana(incendios, terrestres, bases, tiempos, asignaciones)
    else:
        raise SystemExit(f'El método "{metodo}" no existe. Usa "hungaro", "voraz" o "cercana".')
    sin_motobomba = repartir_motobombas(en_orden, motobombas, tiempos, asignaciones)
    return {
        "metodo": metodo,
        "orden": [incendio["id"] for incendio in en_orden],
        "asignaciones": asignaciones,
        "brigadas_faltantes": faltantes,
        "sin_motobomba": sin_motobomba,
        # La herramienta solo RECOMIENDA pedir apoyo aéreo; no lo asigna ni lo solicita.
        "recomendar_apoyo_aereo": [i["id"] for i in en_orden if demanda_de(i)["apoyo_aereo"]],
    }


def metricas_del_plan(plan, incendios):
    """Mide un plan, para comparar los tres métodos con los mismos incendios y brigadas."""
    nivel_de = {incendio["id"]: incendio["nivel"] for incendio in incendios}
    pedidas = sum(demanda_de(incendio)["brigadas"] for incendio in incendios)
    terrestres = [a for a in plan["asignaciones"] if a["tipo"] == "terrestre"]
    # 1. Tiempo total ponderado: minutos de cada brigada por el peso del nivel de su incendio.
    ponderado = sum(a["minutos"] * config.PESO_NIVEL[nivel_de[a["incendio"]]] for a in terrestres)
    # 2. Primera llegada a los incendios graves (altos y críticos).
    primera_llegada = {}
    for a in terrestres:
        primera_llegada[a["incendio"]] = min(a["minutos"], primera_llegada.get(a["incendio"], math.inf))
    graves = [i["id"] for i in incendios if i["nivel"] in ("alto", "critico")]
    atendidos = [primera_llegada[i] for i in graves if i in primera_llegada]
    return {
        "tiempo_ponderado": round(ponderado, 1),
        "brigadas_pedidas": pedidas,
        "brigadas_asignadas": len(terrestres),
        # 3. Parte de la demanda de brigadas que sí se cubrió.
        "demanda_cubierta_pct": 100 if pedidas == 0 else round(100 * len(terrestres) / pedidas),
        "primera_llegada_graves_min": round(sum(atendidos) / len(atendidos), 1) if atendidos else None,
        "graves_sin_brigada": len(graves) - len(atendidos),
    }


# ---------------------------------------------------------------------------
# Correr el algoritmo con un día real, desde la terminal
# ---------------------------------------------------------------------------

def leer_escenario(escenario_id):
    """Lee un escenario real y devuelve (nombre, incendios, brigadas, bases, tiempos)."""
    rutas_archivo = config.CARPETA_WEB_DATOS / "rutas_piloto.json"
    escenarios_archivo = config.CARPETA_WEB_DATOS / "escenarios_piloto.json"
    for archivo in [rutas_archivo, escenarios_archivo]:
        if not archivo.exists():
            raise SystemExit(f"No se encontró {archivo}. Corre primero el script 06.")
    rutas = json.loads(rutas_archivo.read_text(encoding="utf-8"))
    escenarios = json.loads(escenarios_archivo.read_text(encoding="utf-8"))
    elegidos = [e for e in escenarios["escenarios"] if e["id"] == escenario_id]
    if not elegidos:
        raise SystemExit(f'No existe el escenario "{escenario_id}". Van de E01 a E{len(escenarios["escenarios"]):02d}.')
    escenario = elegidos[0]
    incendios = [{"id": i, **escenarios["incendios"][i]} for i in escenario["incendios"]]
    bases = {base["id"]: base for base in rutas["bases"]}
    return escenario["nombre"], incendios, rutas["brigadas"], bases, rutas["tiempos"]


def mostrar_plan(plan, incendios):
    """Imprime el plan como tabla: cada incendio con lo que pidió, lo que recibió y quién va."""
    nivel_de = {incendio["id"]: incendio["nivel"] for incendio in incendios}
    for posicion, incendio_id in enumerate(plan["orden"], start=1):
        van = [a for a in plan["asignaciones"] if a["incendio"] == incendio_id]
        detalle = ", ".join(f"{a['brigada']} ({a['minutos']} min)" for a in sorted(van, key=lambda a: a["minutos"]))
        print(f"  {posicion}. {incendio_id} · {nivel_de[incendio_id]:<7} · faltan "
              f"{plan['brigadas_faltantes'][incendio_id]} · {detalle or 'sin brigada'}")


def main():
    escenario_id = sys.argv[1] if len(sys.argv) > 1 else "E01"
    nombre, incendios, brigadas, bases, tiempos = leer_escenario(escenario_id)
    print(f"Escenario {escenario_id}: {nombre}, con {len(brigadas)} brigadas disponibles")

    print("\nAlgoritmo base (voraz por nivel), en orden de atención:")
    base = generar_plan(incendios, brigadas, bases, tiempos, metodo="voraz")
    mostrar_plan(base, incendios)

    print("\nComparación de las tres estrategias con los mismos datos:")
    print(f"  {'método':<9} {'tiempo ponderado':>17} {'demanda cubierta':>17} {'llegada a graves':>17}")
    for metodo in ["cercana", "voraz", "hungaro"]:
        m = metricas_del_plan(generar_plan(incendios, brigadas, bases, tiempos, metodo=metodo), incendios)
        llegada = "—" if m["primera_llegada_graves_min"] is None else f"{m['primera_llegada_graves_min']} min"
        print(f"  {metodo:<9} {m['tiempo_ponderado']:>17} {str(m['demanda_cubierta_pct']) + ' %':>17} {llegada:>17}")


if __name__ == "__main__":
    main()
