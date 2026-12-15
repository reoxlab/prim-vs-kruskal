#!/usr/bin/env python3
"""Prim contra Kruskal en el centro de Morelia (Reox Lab).

Árbol de expansión mínima sobre las calles reales del centro de Morelia
(radio de 1 300 m desde la Catedral, grafo vial de OpenStreetMap de la
serie Algoritmos en Morelia): conectar todas las esquinas de la zona con
el cable total más corto. Prim crece como mancha desde la Catedral;
Kruskal une los tramos más baratos sueltos por todo el mapa. Ambos deben
dar el mismo costo total; las cifras son ese total en km, los tramos del
árbol y cuántos tramos revisa cada uno.

Al ejecutarse imprime las cifras medidas y las guarda en cifras.json.
"""

import heapq
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from grafo import cargar_grafo, nodo_mas_cercano, subgrafo_radio

CATEDRAL = (19.7026, -101.1949)
RADIO_ZONA_M = 1300


def prim(nodos, aristas, inicio):
    """Árbol de expansión mínima de Prim, creciendo desde un nodo.

    Parámetros: nodos y aristas de la zona (no dirigidas) y nodo inicial.
    Devuelve: dict con aristas aceptadas en orden [(a, b, longitud_m)],
    costo total en metros y tramos revisados (aristas examinadas desde
    los nodos ya conectados).
    """
    ady = {n: [] for n in nodos}
    for a, b, longitud, _ in aristas:
        ady[a].append((b, longitud))
        ady[b].append((a, longitud))
    en_arbol = {inicio}
    aceptadas = []
    costo = 0.0
    revisados = 0
    revisados_por_tramo = []
    cola = []
    for vecino, longitud in ady[inicio]:
        revisados += 1
        heapq.heappush(cola, (longitud, inicio, vecino))
    while cola and len(aceptadas) < len(nodos) - 1:
        longitud, a, b = heapq.heappop(cola)
        if b in en_arbol:
            continue
        en_arbol.add(b)
        aceptadas.append((a, b, longitud))
        costo += longitud
        revisados_por_tramo.append(revisados)
        for vecino, lon_vecino in ady[b]:
            revisados += 1
            if vecino not in en_arbol:
                heapq.heappush(cola, (lon_vecino, b, vecino))
    return {"aceptadas": aceptadas, "costo_m": costo,
            "revisados": revisados,
            "revisados_por_tramo": revisados_por_tramo}


def kruskal(nodos, aristas):
    """Árbol de expansión mínima de Kruskal, de tramo barato en tramo barato.

    Parámetros: nodos y aristas de la zona (no dirigidas).
    Devuelve: el mismo dict que ``prim``; «revisados» cuenta los tramos
    examinados en orden de longitud hasta completar el árbol.
    """
    padre = {n: n for n in nodos}

    def raiz(nodo):
        """Raíz del conjunto de un nodo, con compresión de camino."""
        while padre[nodo] != nodo:
            padre[nodo] = padre[padre[nodo]]
            nodo = padre[nodo]
        return nodo

    aceptadas = []
    costo = 0.0
    revisados = 0
    revisados_por_tramo = []
    for a, b, longitud, _ in sorted(aristas, key=lambda e: e[2]):
        if len(aceptadas) >= len(nodos) - 1:
            break
        revisados += 1
        ra, rb = raiz(a), raiz(b)
        if ra != rb:
            padre[ra] = rb
            aceptadas.append((a, b, longitud))
            costo += longitud
            revisados_por_tramo.append(revisados)
    return {"aceptadas": aceptadas, "costo_m": costo,
            "revisados": revisados,
            "revisados_por_tramo": revisados_por_tramo}


def medir():
    """Recorta la zona centro y corre Prim y Kruskal midiendo tiempos.

    Devuelve: dict con la zona (nodos/aristas), nodo inicial, resultados
    de cada algoritmo y tiempos en ms.
    """
    nodos, aristas = cargar_grafo()
    nodos_zona, aristas_zona = subgrafo_radio(
        nodos, aristas, CATEDRAL[0], CATEDRAL[1], RADIO_ZONA_M)
    inicio, _ = nodo_mas_cercano(nodos_zona, *CATEDRAL)
    t0 = time.perf_counter()
    res_prim = prim(nodos_zona, aristas_zona, inicio)
    ms_prim = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter()
    res_kruskal = kruskal(nodos_zona, aristas_zona)
    ms_kruskal = (time.perf_counter() - t0) * 1000
    return {
        "nodos": nodos_zona, "aristas": aristas_zona, "inicio": inicio,
        "prim": res_prim, "kruskal": res_kruskal,
        "ms_prim": ms_prim, "ms_kruskal": ms_kruskal,
    }


def cifras(medicion):
    """Extrae las cifras publicables de una medición.

    Parámetros: el dict de ``medir``.
    Devuelve: dict JSON-serializable con costo km de ambos, tramos del
    árbol, tramos revisados y tamaño de la zona.
    """
    p, k = medicion["prim"], medicion["kruskal"]
    return {
        "zona": f"centro de Morelia, radio {RADIO_ZONA_M} m desde la Catedral",
        "nodos_zona": len(medicion["nodos"]),
        "aristas_zona": len(medicion["aristas"]),
        "costo_km_prim": p["costo_m"] / 1000.0,
        "costo_km_kruskal": k["costo_m"] / 1000.0,
        "tramos_arbol": len(p["aceptadas"]),
        "revisados_prim": p["revisados"],
        "revisados_kruskal": k["revisados"],
        "ms_prim": medicion["ms_prim"],
        "ms_kruskal": medicion["ms_kruskal"],
    }


def main():
    """Mide, guarda cifras.json junto a este archivo e imprime el resumen."""
    datos = cifras(medir())
    ruta = Path(__file__).resolve().parent / "cifras.json"
    ruta.write_text(json.dumps(datos, indent=2, ensure_ascii=False))
    print(f"zona: {datos['nodos_zona']} esquinas, "
          f"{datos['aristas_zona']} tramos de calle")
    print(f"cable total Prim:    {datos['costo_km_prim']:.3f} km")
    print(f"cable total Kruskal: {datos['costo_km_kruskal']:.3f} km")
    print(f"tramos del árbol: {datos['tramos_arbol']}")
    print(f"tramos revisados: Prim {datos['revisados_prim']} vs "
          f"Kruskal {datos['revisados_kruskal']}")
    print(f"tiempo: {datos['ms_prim']:.1f} ms vs "
          f"{datos['ms_kruskal']:.1f} ms")


if __name__ == "__main__":
    main()
