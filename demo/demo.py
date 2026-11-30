"""
Rutas de demostración ensayadas 

    python scripts/demo.py            # imprime las 2 rutas y guarda docs/demo_*.png
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(RAIZ / "tests"), str(RAIZ / "src")]

from grafo_ref import (cargar_conexiones, cargar_estaciones, construir_grafo, # noqa: E402  # type: ignore[import-not-found]
                       dijkstra, nodos_por_nombre, obtener_heuristica)
from A_estrella import a_star  # noqa: E402

DEMOS = [
    ("Talleres", "Hospital Metropolitano",
     "Línea 1 -> Línea 3 con transbordo en Félix U. Gómez"),
    ("Sendero", "Santa Lucia","Línea 2 -> Línea 3: "),
    ("Exposicion" , "Alameda" ,"Línea 1 -> Línea 2 "),
    ("Los Angeles", "Padre Mier", "Línea 3 -> Línea 2")
]
COLORES = {"LINEA 1": "#E6B800", "LINEA 2": "#2E8B57", "LINEA 3": "#E67E22"}


def describir(ruta, est, grafo):
    """Agrupa la ruta en tramos por línea para leerla en voz alta."""
    tramos, actual = [], [ruta[0]]
    for a, b in zip(ruta, ruta[1:]):
        if est[a]["linea"] != est[b]["linea"]:
            tramos.append(actual)
            actual = [b]
        else:
            actual.append(b)
    tramos.append(actual)
    lineas = []
    for t in tramos:
        mins = sum(grafo[a][b] for a, b in zip(t, t[1:]))
        lineas.append(f"  {est[t[0]]['linea'].title()}: {est[t[0]]['nombre']} -> {est[t[-1]]['nombre']}"
                      f" ({len(t) - 1} paradas, {mins:.1f} min)")
    return lineas, len(tramos) - 1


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
    for id_, e in est.items():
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


def main():
    est = cargar_estaciones()
    conexiones = cargar_conexiones()
    grafo = construir_grafo(conexiones)
    h, _ = obtener_heuristica(est, conexiones)
    grupos = nodos_por_nombre(est)
    png = "--sin-png" not in sys.argv
    (RAIZ / "docs").mkdir(exist_ok=True)

    for n, (o, d, idea) in enumerate(DEMOS, 1):
        ruta, coste, exp = a_star(grafo, grupos[o], grupos[d], h)
        _, coste_d = dijkstra(grafo, grupos[o], grupos[d])
        _, _, exp_d = a_star(grafo, grupos[o], grupos[d], lambda a, b: 0.0)
        tramos, transbordos = describir(ruta, est, grafo)
        print(f"\n=== DEMO {n}: {o} -> {d} ===\n{idea}")
        print("\n".join(tramos))
        print(f"  Tiempo total: {coste:.2f} min | Transbordos: {transbordos} (4 min c/u)")
        print(f"  Nodos expandidos: A* {len(exp)} vs Dijkstra {len(exp_d)} | "
              f"Coste Dijkstra: {coste_d:.2f} min -> {'COINCIDE' if abs(coste - coste_d) < 1e-6 else 'NO COINCIDE'}")
        if png:
            salida = RAIZ / "docs" / f"demo_{n}.png"
            dibujar(n, o, d, ruta, coste, est, conexiones, salida)
            print(f"  Captura de respaldo: {salida.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
