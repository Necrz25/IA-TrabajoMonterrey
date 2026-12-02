"""
Pruebas exhaustivas del proyecto
1. Integridad de datos (CSV coherentes, grafo conexo).
2. Heurística admisible y consistente en TODOS los pares.
3. A* no falla en ningún par y su coste coincide con Dijkstra:
   - todos los pares de nodos (estación-línea), 41 x 41
   - todos los pares de estaciones por nombre (varios orígenes/destinos), 38 x 38
4. Las rutas devueltas son válidas (aristas existentes, coste = suma de aristas).
5. Casos límite: origen = destino, destino inalcanzable.
"""
import math
from itertools import product

import pytest

from grafo_ref import (DATA, cargar_conexiones, cargar_estaciones,
                       dijkstra, min_por_km_minimo, nodos_por_nombre,
                       obtener_heuristica)
from A_estrella import a_star
from datos import MIN_POR_KM_MINIMO, cargar_grafo

TOL = 1e-9

ESTACIONES = cargar_estaciones()
CONEXIONES = cargar_conexiones()
GRAFO = cargar_grafo(DATA / "conexiones_mtrr.csv")
HEURISTICA, ORIGEN_H = obtener_heuristica(ESTACIONES, CONEXIONES)
NODOS = sorted(ESTACIONES)
GRUPOS = nodos_por_nombre(ESTACIONES)


# ---------------------------------------------------------------- Datos
def test_conexiones_apuntan_a_estaciones_existentes():
    faltan = sorted({n for c in CONEXIONES for n in (c["origen"], c["destino"])} - set(ESTACIONES))
    assert not faltan, f"Nodos en conexiones_mtrr.csv que no están en estaciones_mtrr.csv: {faltan}"


def test_todas_las_estaciones_tienen_conexion():
    aisladas = sorted(set(ESTACIONES) - set(GRAFO))
    assert not aisladas, f"Estaciones sin ninguna conexión: {aisladas}"


def test_costes_positivos():
    malos = [c for c in CONEXIONES if not c["min"] > 0]
    assert not malos, f"Aristas con coste <= 0: {malos}"


def test_grafo_conexo():
    inicio = NODOS[0]
    vistos, pila = {inicio}, [inicio]
    while pila:
        for v in GRAFO.get(pila.pop(), {}):
            if v not in vistos:
                vistos.add(v)
                pila.append(v)
    assert vistos >= set(ESTACIONES), f"No alcanzables desde {inicio}: {sorted(set(ESTACIONES) - vistos)}"


def test_transbordos_entre_misma_estacion():
    for c in CONEXIONES:
        if c["tipo"] == "transbordo":
            o, d = ESTACIONES.get(c["origen"]), ESTACIONES.get(c["destino"])
            assert o and d, f"Transbordo con nodo inexistente: {c['origen']} - {c['destino']}"
            assert o["nombre"] == d["nombre"] and o["linea"] != d["linea"]



def test_heuristica_admisible_todos_los_pares():
    """h(n, d) <= coste real mínimo de n a d."""
    fallos = []
    for n, d in product(NODOS, NODOS):
        _, real = dijkstra(GRAFO, {n}, {d})
        if HEURISTICA(n, d) > real + TOL:
            fallos.append((n, d, HEURISTICA(n, d), real))
    assert not fallos, f"[{ORIGEN_H}] no admisible en {len(fallos)} pares, p.ej. {fallos[:3]}"


def test_heuristica_consistente_todas_las_aristas():
    fallos = []
    for n, vecinos in GRAFO.items():
        for m, c in vecinos.items():
            for d in NODOS:
                if HEURISTICA(n, d) > c + HEURISTICA(m, d) + TOL:
                    fallos.append((n, m, d))
    assert not fallos, f"[{ORIGEN_H}] no consistente en {len(fallos)} casos, p.ej. {fallos[:3]}"


def test_constante_de_la_app_no_supera_el_minimo_real():
    """MIN_POR_KM_MINIMO (datos.py) <= min/km más bajo de los CSV; si no, h no sería admisible."""
    real = min_por_km_minimo(CONEXIONES)
    assert MIN_POR_KM_MINIMO <= real + TOL, \
        f"MIN_POR_KM_MINIMO={MIN_POR_KM_MINIMO} > mínimo real {real:.6f}"


def test_heuristica_cero_en_el_destino():
    assert all(abs(HEURISTICA(n, n)) < TOL for n in NODOS)



def comprobar_ruta(ruta, coste, origenes, destinos):
    assert ruta, "A* no devuelve ruta"
    assert ruta[0] in origenes, f"La ruta empieza en {ruta[0]}, no en {origenes}"
    assert ruta[-1] in destinos, f"La ruta acaba en {ruta[-1]}, no en {destinos}"
    suma = 0.0
    for a, b in zip(ruta, ruta[1:]):
        assert b in GRAFO[a], f"Arista inexistente en la ruta: {a} -> {b}"
        suma += GRAFO[a][b]
    assert math.isclose(suma, coste, abs_tol=1e-6), f"Coste {coste} != suma de aristas {suma}"


@pytest.mark.parametrize("origen", NODOS)
def test_astar_igual_que_dijkstra_todos_los_nodos(origen):
    for destino in NODOS:
        ruta, coste, expandidas = a_star(GRAFO, {origen}, {destino}, HEURISTICA)
        _, coste_d = dijkstra(GRAFO, {origen}, {destino})
        assert math.isclose(coste, coste_d, abs_tol=1e-6), \
            f"{origen} -> {destino}: A* {coste:.4f} min, Dijkstra {coste_d:.4f} min"
        comprobar_ruta(ruta, coste, {origen}, {destino})
        assert expandidas and expandidas[-1]["estacion"] == ruta[-1]


@pytest.mark.parametrize("nombre_origen", sorted(GRUPOS))
def test_astar_igual_que_dijkstra_por_nombre(nombre_origen):
    """Como en la interfaz: el usuario elige 'Cuauhtémoc' y vale cualquier andén."""
    origenes = GRUPOS[nombre_origen]
    for nombre_destino, destinos in GRUPOS.items():
        ruta, coste, _ = a_star(GRAFO, origenes, destinos, HEURISTICA)
        _, coste_d = dijkstra(GRAFO, origenes, destinos)
        assert math.isclose(coste, coste_d, abs_tol=1e-6), \
            f"{nombre_origen} -> {nombre_destino}: A* {coste:.4f}, Dijkstra {coste_d:.4f}"
        comprobar_ruta(ruta, coste, origenes, destinos)


def test_expandidas_bien_formadas():
    _, _, expandidas = a_star(GRAFO, {"TALLERES_L1"}, {"EXPOSICION_L1"}, HEURISTICA)
    for i, e in enumerate(expandidas):
        assert set(e) >= {"estacion", "g", "h", "f", "orden"}
        assert e["orden"] == i
        assert math.isclose(e["f"], e["g"] + e["h"], abs_tol=1e-9)
    fs = [e["f"] for e in expandidas]
    assert all(b >= a - 1e-9 for a, b in zip(fs, fs[1:])), \
        "Con h consistente, f de los nodos expandidos no decrece"

# ----------------------------------------------------------------  Casos límite
def test_origen_igual_a_destino():
    ruta, coste, _ = a_star(GRAFO, {"MITRAS_L1"}, {"MITRAS_L1"}, HEURISTICA)
    assert ruta == ["MITRAS_L1"] and coste == 0


def test_destino_inalcanzable_no_rompe():
    grafo = {"A": {"B": 1.0}, "B": {"A": 1.0}, "C": {}}
    ruta, coste, _ = a_star(grafo, {"A"}, {"C"}, lambda a, b: 0.0)
    assert ruta == [] and coste == math.inf