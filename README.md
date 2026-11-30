# IA-TrabajoMonterrey

Cálculo de la ruta óptima entre dos estaciones del **Metrorrey** (líneas 1, 2 y 3)
con el algoritmo **A\***. Práctica de Inteligencia Artificial — GCDIA, UPM, curso 2026-27.

## Estructura

```
IA-TrabajoMonterrey/
├── data/
│   ├── estaciones_mtrr.csv     # Id, nombre, línea, lat, lon (41 nodos)
│   └── conexiones_mtrr.csv     # origen, destino, tipo (metro/transbordo), km, min
├── src/
│   ├── datos.py                # carga de datos y heurística h(n)
│   └── A_estrella.py           # algoritmo A* (función a_star)
├── tests/
│   ├── grafo_ref.py            # carga de referencia, heurística y Dijkstra para comparar
│   ├── test_rutas.py           # pruebas exhaustivas (pytest)
│   └── ejecutar_pruebas.py     # mismo chequeo sin pytest + informe CSV
├── scripts/
│   └── demo.py                 # 2 rutas de demostración + capturas de respaldo
├── docs/                       # capturas demo_1.png, demo_2.png y textos de la memoria
├── requirements.txt
└── pytest.ini
```

## Modelo del problema

- **Nodos:** cada estación en cada línea. Las estaciones de transbordo (Cuauhtémoc L1/L2,
  General I. Zaragoza L2/L3, Félix U. Gómez L1/L3) aparecen una vez por línea.
- **Aristas:** tramos entre estaciones consecutivas (coste = minutos de viaje) y aristas de
  transbordo entre las dos versiones de una misma estación (coste = 4 min). El grafo es no dirigido.
- **g(n):** minutos acumulados desde el origen.
- **h(n):** distancia en línea recta (haversine) hasta el destino × minutos por km de la línea más
  rápida (L1, 1,596 min/km). Ninguna arista puede ser más rápida que eso, así que h es
  **admisible y consistente** y A\* devuelve siempre la ruta óptima.
- Si el usuario elige una estación de transbordo como origen o destino, se pasan **todas sus
  versiones** (`origenes` / `destinos` son conjuntos).

## Instalación

Requiere Python 3.10 o superior.

```bash
git clone <url-del-repositorio>
cd IA-TrabajoMonterrey
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Ejecución

Todos los comandos se lanzan desde la raíz del repositorio.

| Qué | Comando |
|---|---|
| Interfaz gráfica | `streamlit run src/app.py` *(ajustar al nombre real del fichero de la interfaz)* |
| Pruebas (pytest) | `python -m pytest -v` |
| Pruebas con informe | `python tests/ejecutar_pruebas.py` |
| Rutas de demostración | `python scripts/demo.py` |

Uso directo del algoritmo desde Python:

```python
import sys; sys.path[:0] = ["src", "tests"]
from grafo_ref import cargar_estaciones, cargar_conexiones, construir_grafo, crear_heuristica_referencia
from A_estrella import a_star

est, con = cargar_estaciones(), cargar_conexiones()
grafo = construir_grafo(con)
h = crear_heuristica_referencia(est, con)

ruta, minutos, expandidas = a_star(grafo, {"TALLERES_L1"}, {"HOSPITAL_METROPOLITANO_L3"}, h)
print(ruta, round(minutos, 2))   # ... 33.15
```

## Pruebas

`tests/test_rutas.py` (90 tests) comprueba:

1. **Datos:** toda conexión apunta a estaciones existentes, no hay estaciones aisladas,
   costes positivos, grafo conexo y transbordos entre la misma estación.
2. **Heurística:** admisible en los 1.681 pares de nodos y consistente en todas las aristas.
3. **A\* vs Dijkstra:** A\* no lanza excepciones y obtiene el mismo coste que Dijkstra en
   **todos los pares**: 1.681 pares de nodos y 1.444 pares de estaciones por nombre.
4. **Rutas válidas:** empiezan en un origen, acaban en un destino, usan aristas existentes y
   su coste es la suma de las aristas.
5. **Casos límite:** origen = destino (coste 0) y destino inalcanzable (coste ∞ sin errores).

Resultado actual: **90/90 tests superados**. Sobre los 3.125 pares, A\* expande un 40,5 % menos
nodos que Dijkstra con el mismo coste.

Si `src/datos.py` define una función `heuristica(origen, destino)`, las pruebas la usan
automáticamente; si no, usan la heurística de referencia de `tests/grafo_ref.py`.

## Rutas de demostración

| Demo | Ruta | Tiempo | Transbordos |
|---|---|---|---|
| 1 | Talleres → Hospital Metropolitano (L1 → L3 en Félix U. Gómez) | 33,15 min | 1 |
| 2 | Sendero → Santa Lucía (L2 → L3 en General I. Zaragoza) | 27,84 min | 1 |

En la demo 2, A\* evita la alternativa por el centro (Cuauhtémoc + Félix U. Gómez, 2 transbordos,
30,7 min). Capturas de respaldo en `docs/demo_1.png` y `docs/demo_2.png`.

## Registro de cambios en los datos

- `conexiones_mtrr.csv`: el transbordo de Félix U. Gómez apuntaba a `FELIX_U_GOMEZ_L2`,
  un nodo inexistente (la estación es de las líneas 1 y 3). Se corrigió a
  `FELIX_U_GOMEZ_L1,FELIX_U_GOMEZ_L3`. Con el error, A\* fallaba con `KeyError` en 80 de los
  90 tests y la L3 solo conectaba con el resto por Zaragoza.
