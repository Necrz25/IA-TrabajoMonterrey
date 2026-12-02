"""
Informe de pruebas exhaustivas sin necesidad de pytest.

    python tests/ejecutar_pruebas.py

Ejecuta A* y Dijkstra sobre todos los pares de nodos y de estaciones (por nombre),
comprueba que A* no lanza excepciones y que los costes coinciden, y guarda el
detalle en tests/resultados_pruebas.csv. Útil para el apartado de pruebas de la memoria.
"""
import csv
import sys
import time
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grafo_ref import (DATA, SRC, cargar_conexiones, cargar_estaciones,  # noqa: E402
                       dijkstra, nodos_por_nombre, obtener_heuristica)

sys.path.insert(0, str(SRC))
from A_estrella import a_star  # noqa: E402
from datos import cargar_grafo  # noqa: E402

TOL = 1e-6

def contar_expandidos_dijkstra(grafo, origenes, destinos):
    """A* con h = 0 es Dijkstra: sirve para comparar nodos expandidos."""
    _, _, exp = a_star(grafo, origenes, destinos, lambda a, b: 0.0)
    return len(exp)


def main() -> int:
    estaciones = cargar_estaciones()
    conexiones = cargar_conexiones()
    grafo = cargar_grafo(DATA / "conexiones_mtrr.csv") 
    h, origen_h = obtener_heuristica(estaciones, conexiones)

    faltan = sorted({n for c in conexiones for n in (c["origen"], c["destino"])} - set(estaciones))

    nodos = sorted(estaciones)
    grupos = nodos_por_nombre(estaciones)
    casos = [("nodo", o, d, {o}, {d}) for o, d in product(nodos, nodos)]
    casos += [("nombre", a, b, grupos[a], grupos[b]) for a, b in product(sorted(grupos), sorted(grupos))]

    filas, errores, discrepancias = [], [], []
    no_admisible = 0
    t0 = time.perf_counter()
    for tipo, o, d, os_, ds in casos:
        try:
            ruta, coste, exp = a_star(grafo, os_, ds, h)
        except Exception as e: 
            errores.append((tipo, o, d, repr(e)))
            filas.append([tipo, o, d, "", "", "", "", "", f"EXCEPCION {e!r}"])
            continue
        _, coste_d = dijkstra(grafo, os_, ds)
        dif = abs(coste - coste_d)
        ok = dif <= TOL
        if not ok:
            discrepancias.append((tipo, o, d, coste, coste_d))
        if tipo == "nodo" and h(o, d) > coste_d + TOL:
            no_admisible += 1
        filas.append([tipo, o, d, f"{coste:.4f}", f"{coste_d:.4f}", len(exp),
                      contar_expandidos_dijkstra(grafo, os_, ds), len(ruta) - 1,
                      "OK" if ok else "DISTINTO"])
    t = time.perf_counter() - t0

    salida = Path(__file__).resolve().parent / "resultados_pruebas.csv"
    with open(salida, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["tipo", "origen", "destino", "coste_astar_min", "coste_dijkstra_min",
                    "expandidos_astar", "expandidos_dijkstra", "tramos", "resultado"])
        w.writerows(filas)

    validas = [r for r in filas if r[5] != ""]
    exp_a = sum(r[5] for r in validas)
    exp_d = sum(r[6] for r in validas)
    ahorro = (100 * (1 - exp_a / exp_d)) if exp_d else 0.0

    correcto = not errores and not discrepancias and not faltan

    print(f"Estaciones : {len(estaciones)} | Conexiones: {len(conexiones)} | Heurística: {origen_h}")
    print(f"Pares probados: {len(casos)} ({len(nodos)**2} por nodo + {len(grupos)**2} por nombre) en {t:.2f} s")
    print(f"Excepciones: {len(errores)}")
    print(f"Pares donde h no es admisible: {no_admisible}")
    print(f"Nodos expandidos en total: A* {exp_a} vs Dijkstra {exp_d} ({ahorro:.1f}% menos con A*)")
    print(salida.name)
    print("TODAS LAS PRUEBAS SUPERADAS" if correcto else "HAY FALLOS")

    return 0 if correcto else 1


if __name__ == "__main__":
    sys.exit(main())