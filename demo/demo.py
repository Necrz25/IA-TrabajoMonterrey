"""
Demostración de datos.py (grafo y heurística) + A_estrella.py sobre las pruebas.

    python demo/demo.py              # demo en consola + guarda docs/demo_*.png
    python demo/demo.py --sin-png    # solo consola

Grafo y heurística salen de src/datos.py y el algoritmo de src/A_estrella.py.
Dijkstra (tests/grafo_ref.py) solo se usa como referencia independiente.
La interfaz (app.py) no interviene: se comprueba aparte.
"""
import math
import sys
from itertools import product
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RAIZ / "tests"), str(RAIZ / "src")]

from grafo_ref import (DATA, cargar_conexiones, cargar_estaciones, dijkstra,  # noqa: E402  # type: ignore[import-not-found]
                       min_por_km_minimo, nodos_por_nombre)
from A_estrella import a_star  # noqa: E402
from datos import MIN_POR_KM_MINIMO, cargar_grafo, heuristica  # noqa: E402

DEMOS = [
    ("Talleres", "Hospital Metropolitano",
     "Línea 1 -> Línea 3 con transbordo en Félix U. Gómez"),
    ("Sendero", "Santa Lucia", "Línea 2 -> Línea 3"),
    ("Exposicion", "Alameda", "Línea 1 -> Línea 2"),
    ("Los Angeles", "Padre Mier", "Línea 3 -> Línea 2"),
]
COLORES = {"LINEA 1": "#E6B800", "LINEA 2": "#2E8B57", "LINEA 3": "#E67E22"}
TOL = 1e-6


def agrupar_tramos(ruta, est):
    """Agrupa la ruta en tramos: uno nuevo cada vez que cambia la línea."""
    tramos = []
    for n in ruta:
        if tramos and tramos[-1]["linea"] == est[n]["linea"]:
            tramos[-1]["nodos"].append(n)
        else:
            tramos.append({"linea": est[n]["linea"], "nodos": [n]})
    return tramos


def describir(tramos, est, grafo):
    lineas = []
    for t in tramos:
        nodos = t["nodos"]
        mins = sum(grafo[a][b] for a, b in zip(nodos, nodos[1:]))
        lineas.append(f"  {t['linea'].title()}: {est[nodos[0]]['nombre']} -> {est[nodos[-1]]['nombre']}"
                      f" ({len(nodos) - 1} paradas, {mins:.1f} min)")
    return lineas


def dibujar(n, origen, destino, ruta, coste, est, conexiones, salida):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(9, 8), dpi=150)
    for c in conexiones:
        a, b = est[c["origen"]], est[c["destino"]]
        color = "#999" if c["tipo"] == "transbordo" else COLORES[a["linea"]]
        ax.plot([a["lon"], b["lon"]], [a["lat"], b["lat"]], color=color, lw=3, alpha=0.35, zorder=1)
    ax.plot([est[x]["lon"] for x in ruta], [est[x]["lat"] for x in ruta],
            color="#C0392B", lw=5, zorder=2, label=f"Ruta A* ({coste:.1f} min)")
    vistos = set()
    for e in est.values():
        if e["nombre"] in vistos:
            continue
        vistos.add(e["nombre"])
        en_ruta = any(est[x]["nombre"] == e["nombre"] for x in ruta)
        ax.scatter(e["lon"], e["lat"], s=40 if en_ruta else 18, zorder=3,
                   color="#C0392B" if en_ruta else "#555")
        ax.annotate(e["nombre"], (e["lon"], e["lat"]), xytext=(4, 3), textcoords="offset points",
                    fontsize=7 if en_ruta else 6, color="#222" if en_ruta else "#777",
                    weight="bold" if en_ruta else "normal")
    for linea, col in COLORES.items():
        ax.plot([], [], color=col, lw=3, alpha=0.6, label=linea.title())
    ax.set_title(f"Demo {n}: {origen} -> {destino}", fontsize=13)
    ax.set_xlabel("Longitud"); ax.set_ylabel("Latitud")
    ax.set_aspect(1 / 0.9); ax.legend(loc="lower left", fontsize=8); ax.grid(alpha=0.2)
    fig.tight_layout(); fig.savefig(salida); plt.close(fig)


def demo_rutas(est, conexiones, grafo, grupos, png):
    print("=" * 70)
    print("PARTE 1: rutas de ejemplo calculadas con A* (datos.py + A_estrella.py)")
    print("=" * 70)
    (RAIZ / "docs").mkdir(exist_ok=True)
    for n, (o, d, idea) in enumerate(DEMOS, 1):
        ruta, coste, exp = a_star(grafo, grupos[o], grupos[d], heuristica)
        _, coste_d = dijkstra(grafo, grupos[o], grupos[d])
        _, _, exp_d = a_star(grafo, grupos[o], grupos[d], lambda a, b: 0.0)
        tramos = agrupar_tramos(ruta, est)
        print(f"\n--- DEMO {n}: {o} -> {d} ---\n{idea}")
        print("\n".join(describir(tramos, est, grafo)))
        print(f"  Tiempo estimado: {coste:.1f} min | Transbordos: {len(tramos) - 1}")
        print(f"  Nodos expandidos: A* {len(exp)} vs Dijkstra {len(exp_d)} | "
              f"Dijkstra {coste_d:.2f} min -> {'COINCIDE' if abs(coste - coste_d) < TOL else 'NO COINCIDE'}")
        if png:
            salida = RAIZ / "docs" / f"demo_{n}.png"
            dibujar(n, o, d, ruta, coste, est, conexiones, salida)
            print(f"  Captura: {salida.relative_to(RAIZ)}")


def demo_traza(grafo, grupos):
    print("\n" + "=" * 70)
    print("PARTE 2: traza de A* (lista 'expandidas' que devuelve A_estrella.py)")
    print("=" * 70)
    o, d = DEMOS[0][0], DEMOS[0][1]
    _, _, exp = a_star(grafo, grupos[o], grupos[d], heuristica)
    print(f"{o} -> {d}   (f = g + h; con h consistente, f no decrece)")
    print(f"{'orden':>5} {'estacion':<26}{'g':>8}{'h':>8}{'f':>8}")
    for e in exp[:12]:
        print(f"{e['orden']:>5} {e['estacion']:<26}{e['g']:>8.2f}{e['h']:>8.2f}{e['f']:>8.2f}")
    if len(exp) > 12:
        print(f"  ... ({len(exp) - 12} más hasta llegar al destino)")


def demo_pruebas(est, conexiones, grafo, grupos):
    print("\n" + "=" * 70)
    print("PARTE 3: resumen de las pruebas con la heurística de datos.py")
    print("=" * 70)
    nodos = sorted(est)

    real = min_por_km_minimo(conexiones)
    print(f"Constante de la app MIN_POR_KM_MINIMO = {MIN_POR_KM_MINIMO} | mínimo real en CSV = {real:.4f} "
          f"-> {'OK' if MIN_POR_KM_MINIMO <= real + 1e-9 else 'FALLO (h no admisible)'}")

    # admisibilidad (todos los pares de nodos) y A* == Dijkstra
    no_adm = distintos = 0
    exp_a = exp_d = 0
    for o, d in product(nodos, nodos):
        ruta, coste, exp = a_star(grafo, {o}, {d}, heuristica)
        _, coste_d = dijkstra(grafo, {o}, {d})
        if heuristica(o, d) > coste_d + 1e-9:
            no_adm += 1
        if not math.isclose(coste, coste_d, abs_tol=TOL):
            distintos += 1
        exp_a += len(exp)
        exp_d += len(a_star(grafo, {o}, {d}, lambda a, b: 0.0)[2])
    print(f"Pares por nodo: {len(nodos) ** 2} | h no admisible: {no_adm} | A* != Dijkstra: {distintos}")

    # consistencia en todas las aristas y destinos
    no_cons = sum(1 for n, vec in grafo.items() for m, c in vec.items() for d in nodos
                  if heuristica(n, d) > c + heuristica(m, d) + 1e-9)
    print(f"Consistencia (aristas x destinos): {len(grafo)} nodos con vecinos | violaciones: {no_cons}")

    # por nombre (como hace la interfaz: vale cualquier andén)
    nombres = sorted(grupos)
    dist_n = sum(1 for a, b in product(nombres, nombres)
                 if not math.isclose(a_star(grafo, grupos[a], grupos[b], heuristica)[1],
                                     dijkstra(grafo, grupos[a], grupos[b])[1], abs_tol=TOL))
    print(f"Pares por nombre: {len(nombres) ** 2} | A* != Dijkstra: {dist_n}")

    ahorro = 100 * (1 - exp_a / exp_d) if exp_d else 0.0
    print(f"Nodos expandidos (pares por nodo): A* {exp_a} vs Dijkstra {exp_d} ({ahorro:.1f}% menos con A*)")

    # casos límite
    r, c, _ = a_star(grafo, {nodos[0]}, {nodos[0]}, heuristica)
    print(f"Origen = destino: ruta {r}, coste {c}")
    r, c, _ = a_star({"A": {"B": 1.0}, "B": {"A": 1.0}, "C": {}}, {"A"}, {"C"}, lambda a, b: 0.0)
    print(f"Destino inalcanzable: ruta {r}, coste {c}")

    ok = not (no_adm or distintos or no_cons or dist_n)
    print("\n" + ("TODO CORRECTO" if ok else "HAY FALLOS"))


def main():
    est = cargar_estaciones()
    conexiones = cargar_conexiones()
    grafo = cargar_grafo(DATA / "conexiones_mtrr.csv")   # el mismo grafo que carga app.py
    grupos = nodos_por_nombre(est)
    png = "--sin-png" not in sys.argv
    if png:
        try:
            import matplotlib  # noqa: F401
        except ModuleNotFoundError:
            print("Aviso: matplotlib no está instalado, no se guardan las imágenes.\n"
                  "       Instálalo con: pip install matplotlib\n")
            png = False
    demo_rutas(est, conexiones, grafo, grupos, png=png)
    demo_traza(grafo, grupos)
    demo_pruebas(est, conexiones, grafo, grupos)


if __name__ == "__main__":
    main()