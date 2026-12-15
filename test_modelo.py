"""Tests de prim-vs-kruskal: mismo costo mínimo y árbol válido.

Se corren con ``python3 -m pytest test_modelo.py`` o directamente con
``python3 test_modelo.py`` (sin pytest) desde esta carpeta.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from modelo import medir

_MEDICION = None


def medicion():
    """Devuelve la medición compartida, calculándola una sola vez."""
    global _MEDICION
    if _MEDICION is None:
        _MEDICION = medir()
    return _MEDICION


def test_mismo_costo_total():
    """Prim y Kruskal dan el mismo costo total de cable (salvo redondeo)."""
    m = medicion()
    p, k = m["prim"]["costo_m"], m["kruskal"]["costo_m"]
    assert abs(p - k) < 0.01, f"Prim {p} m vs Kruskal {k} m"


def test_arbol_conecta_toda_la_zona():
    """Cada árbol tiene n-1 tramos, sin ciclos, y conecta todas las esquinas."""
    m = medicion()
    n = len(m["nodos"])
    for clave in ("prim", "kruskal"):
        aceptadas = m[clave]["aceptadas"]
        assert len(aceptadas) == n - 1
        padre = {nodo: nodo for nodo in m["nodos"]}

        def raiz(nodo):
            """Raíz del conjunto de un nodo (union-find del test)."""
            while padre[nodo] != nodo:
                padre[nodo] = padre[padre[nodo]]
                nodo = padre[nodo]
            return nodo

        for a, b, _ in aceptadas:
            ra, rb = raiz(a), raiz(b)
            assert ra != rb, f"ciclo en {clave}"
            padre[ra] = rb
        assert len({raiz(nodo) for nodo in m["nodos"]}) == 1


def test_tramos_son_calles_reales():
    """Cada tramo aceptado existe como calle de la zona con esa longitud."""
    m = medicion()
    reales = {}
    for a, b, longitud, _ in m["aristas"]:
        reales.setdefault(frozenset((a, b)), set()).add(round(longitud, 2))
    for clave in ("prim", "kruskal"):
        for a, b, longitud in m[clave]["aceptadas"]:
            assert round(longitud, 2) in reales.get(frozenset((a, b)), set())


if __name__ == "__main__":
    for nombre, funcion in sorted(globals().items()):
        if nombre.startswith("test_"):
            funcion()
            print(f"OK {nombre}")
    print("todos los tests en verde")
