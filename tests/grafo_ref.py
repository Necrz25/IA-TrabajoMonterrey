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
    grafo: dict[str, dict[str, float]] = {}
    for c in conexiones:
        grafo.setdefault(c["origen"], {})[c["destino"]] = c["min"]
        grafo.setdefault(c["destino"], {})[c["origen"]] = c["min"]
    return grafo


def min_por_km_minimo(conexiones: list[dict]) -> float:
    return min(c["min"] / c["km"] for c in conexiones if c["tipo"] == "metro" and c["km"] > 0)


def obtener_heuristica(estaciones: dict, conexiones: list[dict]):
    from datos import heuristica
    return heuristica, 


def dijkstra(grafo: dict[str, dict[str, float]], origenes: set[str], destinos: set[str]):
    """Devuelve (ruta, coste)"""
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