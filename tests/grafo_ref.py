from __future__ import annotations

import csv
import heapq
import math
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATA = RAIZ / "data"
SRC = RAIZ / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

RADIO_TIERRA_KM = 6371.0


def cargar_estaciones(ruta: Path = DATA / "estaciones_mtrr.csv") -> dict[str, dict]:
    estaciones = {}
    with open(ruta, encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            estaciones[fila["Id"]] = {
                "nombre": fila["nombre parada"],
                "linea": fila["linea perteneciente"],
                "lat": float(fila["lat"]),
                "lon": float(fila["lon"]),
            }
    return estaciones


def cargar_conexiones(ruta: Path = DATA / "conexiones_mtrr.csv") -> list[dict]:
    with open(ruta, encoding="utf-8") as f:
        return [
            {"origen": r["origen"], "destino": r["destino"], "tipo": r["tipo"],
             "km": float(r["km"]), "min": float(r["min"])}
            for r in csv.DictReader(f)
        ]


def construir_grafo(conexiones: list[dict]) -> dict[str, dict[str, float]]:
    """Grafo no dirigido: el metro circula en ambos sentidos."""
    grafo: dict[str, dict[str, float]] = {}
    for c in conexiones:
        grafo.setdefault(c["origen"], {})[c["destino"]] = c["min"]
        grafo.setdefault(c["destino"], {})[c["origen"]] = c["min"]
    return grafo


def haversine_km(a: dict, b: dict) -> float:
    p1, p2 = math.radians(a["lat"]), math.radians(b["lat"])
    dp = p2 - p1
    dl = math.radians(b["lon"] - a["lon"])
    x = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * RADIO_TIERRA_KM * math.asin(math.sqrt(x))


def min_por_km_minimo(conexiones: list[dict]) -> float:
    """Minutos por km de la línea más rápida (solo aristas de tipo metro)."""
    return min(c["min"] / c["km"] for c in conexiones if c["tipo"] == "metro" and c["km"] > 0)


def crear_heuristica_referencia(estaciones: dict, conexiones: list[dict]):
    factor = min_por_km_minimo(conexiones)

    def heuristica(origen: str, destino: str) -> float:
        return haversine_km(estaciones[origen], estaciones[destino]) * factor

    return heuristica


def obtener_heuristica(estaciones: dict, conexiones: list[dict]):
    """Usa la heurística de src/datos.py si existe; si no, la de referencia."""
    try:
        import datos  # type: ignore
        if callable(getattr(datos, "heuristica", None)):
            return datos.heuristica, "src/datos.py::heuristica"
    except Exception:
        pass
    return crear_heuristica_referencia(estaciones, conexiones), "referencia (haversine x min/km L1)"


def dijkstra(grafo: dict[str, dict[str, float]], origenes: set[str], destinos: set[str]):
    """Devuelve (ruta, coste). Coste inf y ruta [] si no hay camino."""
    dist = {o: 0.0 for o in origenes}
    padres: dict[str, str] = {}
    cola = [(0.0, o) for o in origenes]
    heapq.heapify(cola)
    visitados: set[str] = set()
    while cola:
        d, u = heapq.heappop(cola)
        if u in visitados:
            continue
        visitados.add(u)
        if u in destinos:
            ruta = [u]
            while ruta[-1] in padres:
                ruta.append(padres[ruta[-1]])
            return ruta[::-1], d
        for v, w in grafo.get(u, {}).items():
            nd = d + w
            if nd < dist.get(v, math.inf):
                dist[v] = nd
                padres[v] = u
                heapq.heappush(cola, (nd, v))
    return [], math.inf


def nodos_por_nombre(estaciones: dict) -> dict[str, set[str]]:
    grupos: dict[str, set[str]] = {}
    for id_, e in estaciones.items():
        grupos.setdefault(e["nombre"], set()).add(id_)
    return grupos
