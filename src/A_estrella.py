import heapq
def a_star(grafo:dict[str, dict[str, float]], origenes:set[str], destinos:set[str], heuristica) -> tuple[list[str], float, list[dict]]:
    """
    A* con cola de prioridad. Esta implementación solo encuentra la ruta óptima si h es consistente
    grafo: dict {nodo: {vecino: coste_en_minutos}}. Los costes ya incluyen el tiempo de transbordo en las aristas que conectan las dos versiones de una estación de transbordo.
    origenes: conjunto de nodos desde los que se puede salir, todos con g=0 
    destinos: conjunto de nodos en los que se puede terminar
    heuristica: función h(origen, destino) que devuelve los minutos estimados de origen a destino.
    Devuelve: (ruta, coste_total_minutos, expandidas),expandidas = [{estacion, g, h, f, orden}]
    """
    def h(nodo:str) -> float:
        return min(heuristica(nodo, destino) for destino in destinos)
    abiertos:list[tuple[float, str]] = []
    cerrados:set[str] = set()
    g:dict[str, float] = {origen: 0 for origen in origenes}
    padres:dict[str, str] = {}
    expandidas:list[dict] = []
    encontrado:bool=False
    contador:int=0
    f:dict[str, float] = {}
    for origen in origenes:
        f[origen]=g[origen] + h(origen)
        heapq.heappush(abiertos,(f[origen],origen))
    nodo_final:str=''
    while abiertos and not encontrado:
        f_actual, actual=heapq.heappop(abiertos)
        if actual not in cerrados:
            cerrados.add(actual)
            expandidas.append({'estacion':actual, 'f':f_actual  , 'g':g[actual], 'h':h(actual),'orden':contador})
            contador=contador+1
            if actual in destinos:
                encontrado=True
                nodo_final=actual
            else:
                for vecino,coste in grafo[actual].items():
                    nuevo_g=g[actual] + coste
                    if nuevo_g < g.get(vecino,float('inf')):
                        padres[vecino]=actual
                        g[vecino]=nuevo_g
                        f[vecino]=nuevo_g+h(vecino)
                        heapq.heappush(abiertos,(f[vecino],vecino))    

    ruta=[]
    if encontrado:
        nodo=nodo_final
        ruta.append(nodo)
        while nodo in padres:
            nodo=padres[nodo]
            ruta.append(nodo)
        ruta.reverse()
        coste_total=g[nodo_final]     
    else:
        coste_total=float('inf')           

    return ruta, coste_total, expandidas