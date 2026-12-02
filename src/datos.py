import csv
from math import radians, sin, cos, asin, sqrt
from pathlib import Path



# Rutas absolutas (src/ -> raíz del repo -> data/) para que funcione sea cual sea el
# directorio desde el que se lance la app o los tests
DATA = Path(__file__).resolve().parent.parent / "data"


def cargar_grafo(ruta=DATA / "conexiones_mtrr.csv"):
    grafo = {}
    with open(ruta, encoding="utf-8-sig") as f:
        for fila in csv.DictReader(f):
            a, b = fila["origen"], fila["destino"]
            minutos = float(fila["min"])
            grafo.setdefault(a, {})[b] = minutos
            grafo.setdefault(b, {})[a] = minutos       
    return grafo




RADIO_TIERRA = 6371  # km
# Minutos por km de la línea más rápida (L1). Es el valor que fija el README
# Cualquier arista real es ≥ 1,596 min/km, es decir, asi tenemos un h admisible y consistente
MIN_POR_KM_MINIMO = 1.595



def cargar_coordenadas(ruta=DATA / "estaciones_mtrr.csv"):
    with open(ruta, encoding="utf-8-sig") as f:
        return {fila["Id"]: (float(fila["lat"]), float(fila["lon"]))
                for fila in csv.DictReader(f)}


COORDENADAS = cargar_coordenadas()


def haversine(lat1, lon1, lat2, lon2):
    #Distancia en km en línea recta sobre la superficie terrestre
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    a = (sin((lat2 - lat1) / 2) ** 2
         + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2)
    return 2 * RADIO_TIERRA * asin(sqrt(a))


def heuristica(origen: str, destino: str) -> float:
    #Minutos estimados: distancia recta * min/km de la línea más rápida (L1)
    km = haversine(*COORDENADAS[origen], *COORDENADAS[destino])
    return km * MIN_POR_KM_MINIMO