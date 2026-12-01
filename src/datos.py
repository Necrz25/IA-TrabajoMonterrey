import csv
from math import radians, sin, cos, asin, sqrt


def cargar_grafo(ruta="data/conexiones_mtrr.csv"):
    grafo = {}
    with open(ruta, encoding="utf-8-sig") as f:
        for fila in csv.DictReader(f):
            a, b = fila["origen"], fila["destino"]
            minutos = float(fila["min"])
            grafo.setdefault(a, {})[b] = minutos
            grafo.setdefault(b, {})[a] = minutos  # vuelta
    return grafo


VELOCIDAD_MAX = 80  # km/h
RADIO_TIERRA = 6371  # km

def cargar_coordenadas(ruta="data/estaciones_mtrr.csv"):
    with open(ruta, encoding="utf-8-sig") as f:
        return {fila["Id"]: (float(fila["lat"]), float(fila["lon"]))
                for fila in csv.DictReader(f)}

COORDENADAS = cargar_coordenadas()

def haversine(lat1, lon1, lat2, lon2):
    """Distancia en km en línea recta sobre la superficie terrestre."""
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    a = (sin((lat2 - lat1) / 2) ** 2
         + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2)
    return 2 * RADIO_TIERRA * asin(sqrt(a))

def heuristica(origen: str, destino: str) -> float:
    """Minutos estimados en línea recta a la velocidad máxima."""
    km = haversine(*COORDENADAS[origen], *COORDENADAS[destino])
    return km / VELOCIDAD_MAX * 60

